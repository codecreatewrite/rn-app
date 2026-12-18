from django.conf import settings
from django.db import models

from .models import Topic


class StudyResource(models.Model):
    class Status(models.TextChoices):
        REVIEW = "review", "Needs review"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Not approved"

    class ResourceType(models.TextChoices):
        NOTES = "notes", "Study notes"
        VIDEO = "video", "Video"
        ARTICLE = "article", "Article / reading"
        DOCUMENT = "document", "Document / slides"
        OTHER = "other", "Other resource"

    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="study_resources")
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="study_resource_submissions",
    )
    title = models.CharField(max_length=180)
    description = models.TextField()
    resource_type = models.CharField(max_length=12, choices=ResourceType.choices, default=ResourceType.NOTES)
    resource_url = models.URLField(help_text="Link to a shared document, article, video, or other learning resource.")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REVIEW)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "title"]

    def __str__(self):
        return self.title
