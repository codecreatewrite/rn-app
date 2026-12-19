from django.conf import settings
from django.db import models

from curriculum.models import Topic
from questions.models import Question


class PracticeSession(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS = "in_progress", "In progress"
        COMPLETED = "completed", "Completed"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="practice_sessions")
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="practice_sessions")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.IN_PROGRESS)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    question_count = models.PositiveSmallIntegerField(default=0)
    score = models.PositiveSmallIntegerField(default=0)
    target_minutes = models.PositiveSmallIntegerField(default=10)
    saved_answers = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-started_at"]

    @property
    def percentage(self):
        return round(self.score * 100 / self.question_count) if self.question_count else 0

    def __str__(self):
        return f"{self.user} · {self.topic} · {self.started_at:%Y-%m-%d}"


class QuestionAttempt(models.Model):
    session = models.ForeignKey(PracticeSession, on_delete=models.CASCADE, related_name="attempts")
    question = models.ForeignKey(Question, on_delete=models.PROTECT, related_name="attempts")
    selected_option = models.PositiveSmallIntegerField()
    is_correct = models.BooleanField()
    # Immutable content as seen when the learner answered; protects historical review
    # when a published question is subsequently edited by an administrator.
    question_snapshot = models.JSONField(default=dict, blank=True)
    answered_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["session", "question"], name="unique_question_per_practice_session")
        ]

    def __str__(self):
        return f"Attempt: {self.question_id} ({'correct' if self.is_correct else 'incorrect'})"
