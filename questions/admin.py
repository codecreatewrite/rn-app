from django.contrib import admin

from .models import Question


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "topic", "submitted_by", "status", "updated_at")
    list_filter = ("status", "topic__subject__track")
    search_fields = ("prompt", "explanation", "source_title", "submitted_by__username")
    list_select_related = ("topic", "topic__subject")
