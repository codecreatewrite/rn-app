from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from curriculum.models import Topic


class Question(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        REVIEW = "review", "Needs review"
        CORRECTION = "correction", "Needs correction"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Not approved"

    class Origin(models.TextChoices):
        ACTUAL_PAST_QUESTION = "actual_past_question", "Actual past RN question (documented source required)"
        LECTURER_MOCK = "lecturer_or_school_mock", "Lecturer / school mock"
        REVIEWER_AUTHORED = "reviewer_authored", "Reviewer-authored"
        STUDENT_SUBMITTED = "student_submitted", "Student-submitted"
        AI_ASSISTED_DRAFT = "ai_assisted_draft", "AI-assisted draft (must be independently verified)"
        OTHER_VERIFIED_SOURCE = "other_verified_source", "Other verified source"

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="questions")
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="question_submissions")
    prompt = models.TextField()
    options = models.JSONField(help_text="List of answer choices, in display order")
    correct_option = models.PositiveSmallIntegerField()
    explanation = models.TextField()
    source_title = models.CharField(max_length=250, blank=True)
    source_url = models.URLField(blank=True)
    origin = models.CharField(max_length=32, choices=Origin.choices, default=Origin.STUDENT_SUBMITTED)
    origin_details = models.CharField(max_length=250, blank=True, help_text="Where/how this question originated; do not invent provenance.")
    exam_year = models.PositiveSmallIntegerField(null=True, blank=True, help_text="Only enter a documented year.")
    exam_session = models.CharField(max_length=100, blank=True, help_text="Only enter a documented session.")
    source_page = models.CharField(max_length=100, blank=True, help_text="Page, question number or location, if documented.")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    review_note = models.CharField(max_length=500, blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="question_submission_reviews")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "id"]

    @property
    def correct_answer(self):
        if isinstance(self.options, list) and isinstance(self.correct_option, int) and 0 <= self.correct_option < len(self.options):
            return self.options[self.correct_option]
        return ""

    def __str__(self):
        return self.prompt[:80]

    def clean(self):
        if self.origin == self.Origin.ACTUAL_PAST_QUESTION and not ((self.source_title or "").strip() and (self.origin_details or "").strip()):
            raise ValidationError({"origin": "An actual past RN question requires documented source title and provenance details.", "origin_details": "Record the verifiable source, not an assumed or unverified claim."})
        if not isinstance(self.options, list) or len(self.options) < 2:
            raise ValidationError({"options": "Provide at least two answer options."})
        if any(not isinstance(option, str) or not option.strip() for option in self.options):
            raise ValidationError({"options": "Each option must be a non-empty string."})
        if not isinstance(self.correct_option, int) or not 0 <= self.correct_option < len(self.options):
            raise ValidationError({"correct_option": "Correct option index must match an available option."})


# Import quality-feedback model so Django registers it with the app model registry.
from .quality_models import QuestionQualityFeedback  # noqa: E402,F401
