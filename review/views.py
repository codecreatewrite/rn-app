from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from curriculum.models import StudyResource, TopicDiscussionPost
from questions.models import Question
from .models import QuestionReviewDecision

REVIEWER_GROUP_NAME = "Content Reviewers"


def can_review_content(user):
    """Allow site admins and explicitly assigned reviewers, not all staff by default."""
    return user.is_authenticated and (
        user.is_superuser or user.groups.filter(name=REVIEWER_GROUP_NAME).exists()
    )


def reviewer_only(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not can_review_content(request.user):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped


@reviewer_only
def review_dashboard(request):
    questions = Question.objects.filter(status=Question.Status.REVIEW).select_related(
        "topic", "topic__subject", "submitted_by"
    )
    resources = StudyResource.objects.filter(status=StudyResource.Status.REVIEW).select_related(
        "topic", "topic__subject", "submitted_by", "provenance"
    )
    discussions = TopicDiscussionPost.objects.filter(status=TopicDiscussionPost.Status.REVIEW).select_related("topic", "submitted_by", "parent")
    return render(request, "review/dashboard.html", {
        "questions": questions,
        "resources": resources,
        "question_count": questions.count(),
        "resource_count": resources.count(),
        "discussions": discussions,
        "discussion_count": discussions.count(),
    })


@reviewer_only
@require_POST
def review_submission(request, item_type, item_id, decision):
    if decision not in {"approve", "reject"} or item_type not in {"question", "resource", "discussion"}:
        messages.error(request, "That review action is not valid.")
        return redirect("review:dashboard")
    if item_type == "discussion":
        item = get_object_or_404(TopicDiscussionPost, pk=item_id, status=TopicDiscussionPost.Status.REVIEW)
        item.status = TopicDiscussionPost.Status.PUBLISHED if decision == "approve" else TopicDiscussionPost.Status.REJECTED
        item.reviewed_by = request.user
        item.reviewed_at = timezone.now()
        item.save(update_fields=["status", "reviewed_by", "reviewed_at"])
        messages.success(request, f"Discussion submission {'approved and published' if decision == 'approve' else 'rejected'}.")
        return redirect("review:dashboard")
    elif item_type == "question":
        item = get_object_or_404(Question, pk=item_id, status=Question.Status.REVIEW)
        item.status = Question.Status.PUBLISHED if decision == "approve" else Question.Status.REJECTED
    else:
        item = get_object_or_404(StudyResource, pk=item_id, status=StudyResource.Status.REVIEW)
        if decision == "approve":
            provenance = getattr(item, "provenance", None)
            if provenance is None or not provenance.can_be_published():
                messages.error(request, "Cannot publish: source/rights details are missing, unclear, or marked restricted. Return to the submitter or reject this item.")
                return redirect("review:dashboard")
            provenance.rights_checked = True
            provenance.reviewed_by = request.user
            provenance.reviewed_at = timezone.now()
            provenance.save(update_fields=["rights_checked", "reviewed_by", "reviewed_at"])
            item.status = StudyResource.Status.PUBLISHED
        else:
            item.status = StudyResource.Status.REJECTED
    item.save(update_fields=["status", "updated_at"])
    if item_type == "question":
        QuestionReviewDecision.objects.create(
            question=item,
            reviewer=request.user,
            decision=(
                QuestionReviewDecision.Decision.APPROVED
                if decision == "approve"
                else QuestionReviewDecision.Decision.REJECTED
            ),
        )
    messages.success(request, f"Submission {'approved and published' if decision == 'approve' else 'rejected'}.")
    return redirect("review:dashboard")
