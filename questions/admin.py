from django.contrib import admin

from .models import Question


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("id", "topic", "status", "updated_at")
    list_filter = ("status", "topic__subject__track")
    search_fields = ("prompt", "explanation", "source_title")
    list_select_related = ("topic", "topic__subject")
