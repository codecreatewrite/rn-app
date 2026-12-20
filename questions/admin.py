from django.contrib import admin, messages
from django.db import transaction
from django.utils import timezone

from accounts.admin_permissions import SuperuserOnlyAdminMixin
from review.models import ContentReviewDecision
from .models import Question


@admin.register(Question)
class QuestionAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("id", "topic", "submitted_by", "status", "reviewed_by", "reviewed_at", "updated_at")
    list_filter = ("status", "topic__tracks", "topic__subject__track")
    search_fields = ("prompt", "explanation", "source_title", "submitted_by__username")
    list_select_related = ("topic", "topic__subject", "submitted_by", "reviewed_by")
    readonly_fields = ("status", "reviewed_by", "reviewed_at")
    actions = ("submit_questions_for_review", "approve_questions", "return_questions_to_draft")

    @admin.action(description="Send selected draft questions to the reviewer queue")
    def submit_questions_for_review(self, request, queryset):
        eligible = queryset.filter(status=Question.Status.DRAFT)
        count = eligible.update(status=Question.Status.REVIEW)
        self.message_user(
            request,
            f"{count} draft question(s) sent to the reviewer queue; they remain hidden from learners.",
            messages.SUCCESS,
        )
        skipped = queryset.count() - count
        if skipped:
            self.message_user(
                request,
                f"{skipped} selected question(s) were skipped because they were not drafts.",
                messages.WARNING,
            )

    @admin.action(description="Approve selected questions for learner quizzes (record audit)")
    def approve_questions(self, request, queryset):
        approved = 0
        skipped = 0
        with transaction.atomic():
            for question in queryset.select_for_update():
                if question.status != Question.Status.REVIEW:
                    skipped += 1
                    continue
                question.status = Question.Status.PUBLISHED
                question.reviewed_by = request.user
                question.reviewed_at = timezone.now()
                question.review_note = "Approved through Django Admin."
                question.save(update_fields=["status", "reviewed_by", "reviewed_at", "review_note", "updated_at"])
                ContentReviewDecision.objects.create(
                    content_object=question,
                    reviewer=request.user,
                    decision=ContentReviewDecision.Decision.APPROVED,
                    review_note="Approved through Django Admin.",
                )
                approved += 1
        self.message_user(
            request,
            f"{approved} question(s) approved and now available in topic practice; reviewer and decision audit recorded.",
            messages.SUCCESS,
        )
        if skipped:
            self.message_user(
                request,
                f"{skipped} selected question(s) were skipped because they were not awaiting review.",
                messages.WARNING,
            )

    @admin.action(description="Return selected questions to draft (not published)")
    def return_questions_to_draft(self, request, queryset):
        eligible = queryset.exclude(status=Question.Status.PUBLISHED)
        count = eligible.update(status=Question.Status.DRAFT)
        self.message_user(
            request,
            f"{count} question(s) returned to draft. They remain hidden from learners.",
            messages.SUCCESS,
        )
        skipped = queryset.count() - count
        if skipped:
            self.message_user(
                request,
                f"{skipped} published question(s) were left unchanged; unpublish them individually if needed.",
                messages.WARNING,
            )
