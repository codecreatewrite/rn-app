from django.contrib import admin

from accounts.admin_permissions import SuperuserOnlyAdminMixin
from .models import PracticeSession, QuestionAttempt


class QuestionAttemptInline(admin.TabularInline):
    model = QuestionAttempt
    extra = 0
    readonly_fields = ("question", "selected_option", "is_correct", "answered_at")


@admin.register(PracticeSession)
class PracticeSessionAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("user", "topic", "status", "score", "question_count", "started_at")
    list_filter = ("status", "topic__tracks", "topic__subject__track", "started_at")
    search_fields = ("user__username", "topic__title")
    inlines = [QuestionAttemptInline]
