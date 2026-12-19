from functools import wraps

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from curriculum.models import StudyResource, TopicDiscussionPost
from questions.models import Question
from .models import ContentReviewDecision

REVIEWER_GROUP_NAME = "Content Reviewers"


def can_review_content(user):
    """Allow site admins and explicitly assigned reviewers, not all staff by default."""
    return user.is_authenticated and (user.is_superuser or user.groups.filter(name=REVIEWER_GROUP_NAME).exists())


def reviewer_only(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if request.user.is_authenticated and not request.user.is_active:
            logout(request)
            return redirect('login')
        if not can_review_content(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped


@reviewer_only
def review_dashboard(request):
    questions = Question.objects.filter(status=Question.Status.REVIEW).select_related("topic", "topic__subject", "submitted_by")
    resources = StudyResource.objects.filter(status=StudyResource.Status.REVIEW).select_related("topic", "topic__subject", "submitted_by", "provenance")
    discussions = TopicDiscussionPost.objects.filter(status=TopicDiscussionPost.Status.REVIEW).select_related("topic", "submitted_by", "parent")
    return render(request, "review/dashboard.html", {
        "questions": questions, "resources": resources, "question_count": questions.count(),
        "resource_count": resources.count(), "discussions": discussions, "discussion_count": discussions.count(),
    })


@reviewer_only
@require_POST
def review_submission(request, item_type, item_id, decision):
    if decision not in {"approve", "reject", "correction"} or item_type not in {"question", "resource", "discussion"}:
        messages.error(request, "That review action is not valid.")
        return redirect("review:dashboard")
    review_note = request.POST.get("review_note", "").strip()[:500]
    if decision == "correction" and not review_note:
        messages.error(request, "Add a clear correction note so the contributor knows what to revise.")
        return redirect("review:dashboard")
    now = timezone.now()
    if item_type == "discussion":
        item = get_object_or_404(TopicDiscussionPost, pk=item_id, status=TopicDiscussionPost.Status.REVIEW)
        item.status = {"approve": TopicDiscussionPost.Status.PUBLISHED, "reject": TopicDiscussionPost.Status.REJECTED, "correction": TopicDiscussionPost.Status.CORRECTION}[decision]
        item.reviewed_by, item.reviewed_at, item.review_note = request.user, now, review_note
        item.save(update_fields=["status", "reviewed_by", "reviewed_at", "review_note"])
    elif item_type == "question":
        item = get_object_or_404(Question, pk=item_id, status=Question.Status.REVIEW)
        item.status = {"approve": Question.Status.PUBLISHED, "reject": Question.Status.REJECTED, "correction": Question.Status.CORRECTION}[decision]
        item.review_note, item.reviewed_by, item.reviewed_at = review_note, request.user, now
        item.save(update_fields=["status", "review_note", "reviewed_by", "reviewed_at", "updated_at"])
    else:
        item = get_object_or_404(StudyResource, pk=item_id, status=StudyResource.Status.REVIEW)
        if decision == "approve":
            provenance = getattr(item, "provenance", None)
            if provenance is None or not provenance.can_be_published():
                messages.error(request, "Cannot publish: source/rights details are missing, unclear, or marked restricted. Return to the submitter or reject this item.")
                return redirect("review:dashboard")
            provenance.rights_checked, provenance.reviewed_by, provenance.reviewed_at = True, request.user, now
            provenance.save(update_fields=["rights_checked", "reviewed_by", "reviewed_at"])
            item.status = StudyResource.Status.PUBLISHED
        elif decision == "reject":
            item.status = StudyResource.Status.REJECTED
        else:
            item.status = StudyResource.Status.CORRECTION
        item.review_note, item.reviewed_by, item.reviewed_at = review_note, request.user, now
        item.save(update_fields=["status", "review_note", "reviewed_by", "reviewed_at", "updated_at"])
    ContentReviewDecision.objects.create(content_object=item, reviewer=request.user, decision={
        "approve": ContentReviewDecision.Decision.APPROVED,
        "reject": ContentReviewDecision.Decision.REJECTED,
        "correction": ContentReviewDecision.Decision.NEEDS_CORRECTION,
    }[decision], review_note=review_note)
    messages.success(request, {
        "approve": "Submission approved and published.", "reject": "Submission rejected.",
        "correction": "Correction requested. The item remains unpublished and the contributor can see your note.",
    }[decision])
    return redirect("review:dashboard")
