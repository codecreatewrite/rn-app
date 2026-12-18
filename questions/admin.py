from django.contrib import admin, messages

from .models import Question


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "topic", "submitted_by", "status", "updated_at")
    list_filter = ("status", "topic__subject__track")
    search_fields = ("prompt", "explanation", "source_title", "submitted_by__username")
    list_select_related = ("topic", "topic__subject", "submitted_by")
    actions = ("approve_questions", "return_questions_to_draft")

    @admin.action(description="Approve selected questions for learner quizzes")
    def approve_questions(self, request, queryset):
        eligible = queryset.filter(status=Question.Status.REVIEW)
        count = eligible.update(status=Question.Status.PUBLISHED)
        self.message_user(
            request,
            f"{count} question(s) approved and now available in topic practice.",
            messages.SUCCESS,
        )
        skipped = queryset.count() - count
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
