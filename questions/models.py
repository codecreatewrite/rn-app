from django.conf import settings
from django.db import models

from curriculum.models import Topic


class Question(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        REVIEW = "review", "Needs review"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Not approved"

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="questions")
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="question_submissions",
    )
    prompt = models.TextField()
    options = models.JSONField(help_text="List of answer choices, in display order")
    correct_option = models.PositiveSmallIntegerField()
    explanation = models.TextField()
    source_title = models.CharField(max_length=250, blank=True)
    source_url = models.URLField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "id"]

    @property
    def correct_answer(self):
        return self.options[self.correct_option] if isinstance(self.options, list) and self.correct_option < len(self.options) else ""

    def __str__(self):
        return self.prompt[:80]

    def clean(self):
        from django.core.exceptions import ValidationError
        if not isinstance(self.options, list) or len(self.options) < 2:
            raise ValidationError({"options": "Provide at least two answer options."})
        if any(not isinstance(option, str) or not option.strip() for option in self.options):
            raise ValidationError({"options": "Each option must be a non-empty string."})
        if self.correct_option >= len(self.options):
            raise ValidationError({"correct_option": "Correct option index must match an available option."})
