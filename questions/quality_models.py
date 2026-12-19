from django.conf import settings
from django.db import models
from django.db.models import Q


class QuestionQualityFeedback(models.Model):
    class Concern(models.TextChoices):
        NONE = "none", "General quality feedback"
        PROMPT = "prompt", "Question wording or clarity"
        OPTIONS = "options", "Answer choices"
        ANSWER = "answer", "Possible incorrect answer key"
        EXPLANATION = "explanation", "Explanation or rationale"
        SOURCE = "source", "Source or provenance"
        OUTDATED = "outdated", "Potentially outdated information"
        OTHER = "other", "Other academic concern"

    class ReviewStatus(models.TextChoices):
        OPEN = "open", "Open — awaiting review"
        INVESTIGATING = "investigating", "Under investigation"
        RESOLVED = "resolved", "Reviewed — no change"
        ACTIONED = "actioned", "Editorial action taken"

    question = models.ForeignKey("questions.Question", on_delete=models.CASCADE, related_name="quality_feedback")
    learner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="question_quality_feedback")
    rating = models.PositiveSmallIntegerField(help_text="Clarity/usefulness rating, not a correctness verdict.")
    concern = models.CharField(max_length=12, choices=Concern.choices, default=Concern.NONE)
    details = models.TextField(max_length=2000, blank=True)
    suggested_correction = models.TextField(max_length=2000, blank=True)
    supporting_source = models.CharField(max_length=500, blank=True)
    review_status = models.CharField(max_length=16, choices=ReviewStatus.choices, default=ReviewStatus.OPEN)
    reviewer_note = models.CharField(max_length=1000, blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="question_quality_reviews")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["review_status", "-updated_at"]
        constraints = [
            models.UniqueConstraint(fields=["question", "learner"], name="one_quality_feedback_per_learner_question"),
            models.CheckConstraint(condition=Q(rating__gte=1, rating__lte=5), name="quality_feedback_rating_1_to_5"),
        ]

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.rating not in range(1, 6):
            raise ValidationError({"rating": "Choose a rating from 1 to 5."})
        if self.concern != self.Concern.NONE and not (self.details or "").strip():
            raise ValidationError({"details": "Explain the concern so a reviewer can investigate it."})

    def __str__(self):
        return f"Feedback on question {self.question_id} ({self.get_review_status_display()})"
