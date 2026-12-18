from django.conf import settings
from django.db import models
class Track(models.Model):
    name=models.CharField(max_length=120,unique=True)
    slug=models.SlugField(max_length=140,unique=True)
    description=models.TextField(blank=True)
    is_active=models.BooleanField(default=True)
    display_order=models.PositiveSmallIntegerField(default=0)
    class Meta: ordering=["display_order","name"]
    def __str__(self): return self.name
class Subject(models.Model):
    track=models.ForeignKey(Track,on_delete=models.CASCADE,related_name="subjects")
    name=models.CharField(max_length=180)
    slug=models.SlugField(max_length=200)
    description=models.TextField(blank=True)
    display_order=models.PositiveSmallIntegerField(default=0)
    is_active=models.BooleanField(default=True)
    class Meta:
        ordering=["track","display_order","name"]
        constraints=[models.UniqueConstraint(fields=["track","slug"],name="unique_subject_slug_per_track")]
    def __str__(self): return f"{self.track}: {self.name}"
class Topic(models.Model):
    subject=models.ForeignKey(Subject,on_delete=models.CASCADE,related_name="topics")
    title=models.CharField(max_length=200)
    slug=models.SlugField(max_length=220)
    summary=models.TextField(blank=True)
    learning_objectives=models.TextField(blank=True,help_text="One objective per line")
    estimated_minutes=models.PositiveSmallIntegerField(default=15)
    display_order=models.PositiveSmallIntegerField(default=0)
    is_published=models.BooleanField(default=False)
    class Meta:
        ordering=["subject","display_order","title"]
        constraints=[models.UniqueConstraint(fields=["subject","slug"],name="unique_topic_slug_per_subject")]
    def __str__(self): return self.title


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


class Announcement(models.Model):
    title = models.CharField(max_length=180)
    body = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="class_announcements")
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
