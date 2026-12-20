from functools import wraps

from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from curriculum.models import StudyResource, TopicDiscussionPost, Topic
from questions.models import Question
from questions.quality_models import QuestionQualityFeedback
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
    correction_questions = Question.objects.filter(status=Question.Status.CORRECTION).select_related("topic", "topic__subject", "submitted_by")
    resources = StudyResource.objects.filter(status=StudyResource.Status.REVIEW).select_related("topic", "topic__subject", "submitted_by", "provenance")
    topics = Topic.objects.filter(review_status=Topic.ReviewStatus.REVIEW, is_published=False).select_related("subject", "subject__track", "created_by").prefetch_related("tracks")
    correction_topics = Topic.objects.filter(review_status=Topic.ReviewStatus.CORRECTION, is_published=False).select_related("subject", "subject__track", "created_by").prefetch_related("tracks")
    for topic in topics:
        topic.review_objectives = [line.strip() for line in topic.learning_objectives.splitlines() if line.strip()]
    discussions = TopicDiscussionPost.objects.filter(status=TopicDiscussionPost.Status.REVIEW).select_related("topic", "submitted_by", "parent")
    quality_feedback = QuestionQualityFeedback.objects.filter(
        review_status__in=[QuestionQualityFeedback.ReviewStatus.OPEN, QuestionQualityFeedback.ReviewStatus.INVESTIGATING]
    ).select_related("question", "question__topic", "question__topic__subject", "learner")
    return render(request, "review/dashboard.html", {
        "questions": questions, "correction_questions": correction_questions, "topics": topics, "correction_topics": correction_topics, "topic_count": topics.count(), "correction_topic_count": correction_topics.count(), "resources": resources, "question_count": questions.count(),
        "resource_count": resources.count(), "discussions": discussions, "discussion_count": discussions.count(),
        "quality_feedback": quality_feedback, "quality_feedback_count": quality_feedback.count(),
    })


@reviewer_only
@require_POST
def review_quality_feedback(request, feedback_id, decision):
    if decision not in {"investigate", "resolve", "action"}:
        messages.error(request, "That feedback review action is not valid.")
        return redirect("review:dashboard")
    note = request.POST.get("reviewer_note", "").strip()[:1000]
    if decision in {"resolve", "action"} and not note:
        messages.error(request, "Add a review note explaining the investigation or editorial action.")
        return redirect("review:dashboard")
    with transaction.atomic():
        feedback = get_object_or_404(QuestionQualityFeedback.objects.select_for_update(), pk=feedback_id)
        now = timezone.now()
        if decision == "investigate":
            feedback.review_status = QuestionQualityFeedback.ReviewStatus.INVESTIGATING
            feedback.reviewer_note = note or "Investigation started."
            feedback.reviewed_by, feedback.reviewed_at = request.user, now
            feedback.save(update_fields=["review_status", "reviewer_note", "reviewed_by", "reviewed_at", "updated_at"])
        elif decision == "resolve":
            feedback.review_status = QuestionQualityFeedback.ReviewStatus.RESOLVED
            feedback.reviewer_note, feedback.reviewed_by, feedback.reviewed_at = note, request.user, now
            feedback.save(update_fields=["review_status", "reviewer_note", "reviewed_by", "reviewed_at", "updated_at"])
        else:
            question = Question.objects.select_for_update().get(pk=feedback.question_id)
            if question.status == Question.Status.PUBLISHED:
                question.status = Question.Status.CORRECTION
                question.review_note = "Temporarily unpublished for editorial re-review following learner quality feedback."
                question.reviewed_by, question.reviewed_at = request.user, now
                question.save(update_fields=["status", "review_note", "reviewed_by", "reviewed_at", "updated_at"])
                ContentReviewDecision.objects.create(
                    content_object=question, reviewer=request.user,
                    decision=ContentReviewDecision.Decision.NEEDS_CORRECTION,
                    review_note=f"Question taken out of learner practice for re-review after quality report #{feedback.pk}: {note}",
                )
            feedback.review_status = QuestionQualityFeedback.ReviewStatus.ACTIONED
            feedback.reviewer_note, feedback.reviewed_by, feedback.reviewed_at = note, request.user, now
            feedback.save(update_fields=["review_status", "reviewer_note", "reviewed_by", "reviewed_at", "updated_at"])
    messages.success(request, {
        "investigate": "Feedback marked under investigation.",
        "resolve": "Feedback review recorded; the question remains unchanged.",
        "action": "Editorial action recorded. The question was moved out of learner practice for re-review; historic attempts remain unchanged.",
    }[decision])
    return redirect("review:dashboard")


@reviewer_only
@require_POST
def review_submission(request, item_type, item_id, decision):
    if decision not in {"approve", "reject", "correction"} or item_type not in {"question", "resource", "discussion", "topic"}:
        messages.error(request, "That review action is not valid.")
        return redirect("review:dashboard")
    review_note = request.POST.get("review_note", "").strip()[:500]
    if decision == "correction" and not review_note:
        messages.error(request, "Add a clear correction note so the contributor knows what to revise.")
        return redirect("review:dashboard")
    now = timezone.now()
    # Compare-and-set the pending status inside one transaction. This is safe
    # on PostgreSQL and remains reliable on SQLite, where row-level locks are
    # not enforced: duplicate/stale reviewer posts can only win one transition.
    with transaction.atomic():
        provenance_to_mark = None
        if item_type == "topic":
            model = Topic
            pending_item = get_object_or_404(model, pk=item_id, review_status=Topic.ReviewStatus.REVIEW, is_published=False)
            if pending_item.created_by_id == request.user.pk:
                messages.error(request, "Reviewers cannot make a decision on their own topic. Ask another reviewer to handle it.")
                return redirect("review:dashboard")
            if decision == "approve" and (
                not pending_item.has_reviewable_source
                or not pending_item.learning_objectives.strip()
            ):
                messages.error(request, "Cannot publish: record a source title or URL and at least one learning objective before approval.")
                return redirect("review:dashboard")
            status_map = {
                "approve": Topic.ReviewStatus.PUBLISHED,
                "reject": Topic.ReviewStatus.REJECTED,
                "correction": Topic.ReviewStatus.CORRECTION,
            }
            updated = model.objects.filter(
                pk=item_id, review_status=Topic.ReviewStatus.REVIEW, is_published=False,
            ).update(
                review_status=status_map[decision],
                is_published=(decision == "approve"),
                reviewed_by=request.user,
                reviewed_at=now,
                review_note=review_note,
                updated_at=now,
            )
        elif item_type == "discussion":
            model = TopicDiscussionPost
            pending_item = get_object_or_404(model, pk=item_id, status=TopicDiscussionPost.Status.REVIEW)
            if pending_item.submitted_by_id == request.user.pk:
                messages.error(request, "Reviewers cannot make a decision on their own submission. Ask another reviewer to handle it.")
                return redirect("review:dashboard")
            status_map = {
                "approve": TopicDiscussionPost.Status.PUBLISHED,
                "reject": TopicDiscussionPost.Status.REJECTED,
                "correction": TopicDiscussionPost.Status.CORRECTION,
            }
            updated = model.objects.filter(
                pk=item_id, status=TopicDiscussionPost.Status.REVIEW,
            ).update(
                status=status_map[decision], reviewed_by=request.user,
                reviewed_at=now, review_note=review_note,
            )
        elif item_type == "question":
            model = Question
            pending_item = get_object_or_404(model, pk=item_id, status=Question.Status.REVIEW)
            if pending_item.submitted_by_id == request.user.pk:
                messages.error(request, "Reviewers cannot make a decision on their own submission. Ask another reviewer to handle it.")
                return redirect("review:dashboard")
            status_map = {
                "approve": Question.Status.PUBLISHED,
                "reject": Question.Status.REJECTED,
                "correction": Question.Status.CORRECTION,
            }
            updated = model.objects.filter(
                pk=item_id, status=Question.Status.REVIEW,
            ).update(
                status=status_map[decision], review_note=review_note,
                reviewed_by=request.user, reviewed_at=now, updated_at=now,
            )
        else:
            model = StudyResource
            item = get_object_or_404(
                model.objects.select_related("provenance"),
                pk=item_id, status=StudyResource.Status.REVIEW,
            )
            if item.submitted_by_id == request.user.pk:
                messages.error(request, "Reviewers cannot make a decision on their own submission. Ask another reviewer to handle it.")
                return redirect("review:dashboard")
            if decision == "approve":
                provenance = getattr(item, "provenance", None)
                if provenance is None or not provenance.can_be_published():
                    messages.error(request, "Cannot publish: source/rights details are missing, unclear, or marked restricted. Return to the submitter or reject this item.")
                    return redirect("review:dashboard")
                provenance_to_mark = provenance
            status_map = {
                "approve": StudyResource.Status.PUBLISHED,
                "reject": StudyResource.Status.REJECTED,
                "correction": StudyResource.Status.CORRECTION,
            }
            updated = model.objects.filter(
                pk=item_id, status=StudyResource.Status.REVIEW,
            ).update(
                status=status_map[decision], review_note=review_note,
                reviewed_by=request.user, reviewed_at=now, updated_at=now,
            )
        if not updated:
            # Return 404 for stale forms: a pending item has already received
            # a decision, and must not be silently changed or audited again.
            if item_type == "topic":
                get_object_or_404(model, pk=item_id, review_status=Topic.ReviewStatus.REVIEW, is_published=False)
            else:
                get_object_or_404(model, pk=item_id, status=model.Status.REVIEW)
            messages.error(request, "This submission is no longer awaiting review.")
            return redirect("review:dashboard")
        item = model.objects.get(pk=item_id)
        if provenance_to_mark is not None:
            provenance_to_mark.rights_checked, provenance_to_mark.reviewed_by, provenance_to_mark.reviewed_at = True, request.user, now
            provenance_to_mark.save(update_fields=["rights_checked", "reviewed_by", "reviewed_at"])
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



@reviewer_only
@require_POST
def queue_question_for_re_review(request, question_id):
    """Move a paused question back into the standard review queue after editorial checking."""
    with transaction.atomic():
        question = get_object_or_404(Question.objects.select_for_update(), pk=question_id, status=Question.Status.CORRECTION)
        question.status = Question.Status.REVIEW
        question.review_note = "Returned to the reviewer queue after learner quality feedback re-review."
        question.reviewed_by, question.reviewed_at = request.user, timezone.now()
        question.save(update_fields=["status", "review_note", "reviewed_by", "reviewed_at", "updated_at"])
        ContentReviewDecision.objects.create(
            content_object=question, reviewer=request.user,
            decision=ContentReviewDecision.Decision.NEEDS_CORRECTION,
            review_note="Question returned to standard review queue for final publication decision after quality-feedback re-review.",
        )
    messages.success(request, "Question returned to the standard review queue. It remains unpublished until a reviewer approves it.")
    return redirect("review:dashboard")
