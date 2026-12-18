from django.db import models

class Track(models.Model):
    """A study pathway such as class coursework or RN qualifying exam prep."""
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=140, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name

class Subject(models.Model):
    track = models.ForeignKey(Track, on_delete=models.CASCADE, related_name="subjects")
    name = models.CharField(max_length=180)
    slug = models.SlugField(max_length=200)
    description = models.TextField(blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["track", "display_order", "name"]
        constraints = [models.UniqueConstraint(fields=["track", "slug"], name="unique_subject_slug_per_track")]

    def __str__(self):
        return f"{self.track}: {self.name}"

class Topic(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="topics")
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220)
    summary = models.TextField(blank=True)
    learning_objectives = models.TextField(blank=True, help_text="One objective per line; can be refined into structured objectives later.")
    estimated_minutes = models.PositiveSmallIntegerField(default=15)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["subject", "display_order", "title"]
        constraints = [models.UniqueConstraint(fields=["subject", "slug"], name="unique_topic_slug_per_subject")]

    def __str__(self):
        return self.title
