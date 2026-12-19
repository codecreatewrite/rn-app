from django.conf import settings
from django.db import models

from questions.models import Question


class QuestionReviewDecision(models.Model):
    class Decision(models.TextChoices):
        APPROVED = "approved", "Approved and published"
        REJECTED = "rejected", "Rejected"

    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="review_decisions",
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="question_review_decisions",
    )
    decision = models.CharField(max_length=12, choices=Decision.choices)
    review_note = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]

    def __str__(self):
        return f"{self.question_id}: {self.get_decision_display()} by {self.reviewer_id}"
