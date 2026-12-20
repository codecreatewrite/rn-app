from django.conf import settings
from django.db import models


class Track(models.Model):
    name=models.CharField(max_length=120,unique=True)
    slug=models.SlugField(max_length=140,unique=True)
    description=models.TextField(blank=True)
    is_active=models.BooleanField(default=True)
    is_current_class_track=models.BooleanField(default=False, help_text="Owner marks the one track used for current class focus. Do not guess from the track name.")
    display_order=models.PositiveSmallIntegerField(default=0)
    class Meta:
        ordering=["display_order","name"]
        constraints=[models.UniqueConstraint(fields=["is_current_class_track"], condition=models.Q(is_current_class_track=True), name="one_current_class_track"), models.CheckConstraint(condition=models.Q(is_current_class_track=False) | models.Q(is_active=True), name="current_class_track_must_be_active")]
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
    class ReviewStatus(models.TextChoices):
        DRAFT = "draft", "Draft"
        REVIEW = "review", "Awaiting academic review"
        CORRECTION = "correction", "Needs correction"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Rejected"

    class Origin(models.TextChoices):
        CURRICULUM_OUTLINE = "curriculum_outline", "Curriculum outline / syllabus"
        SOURCE_BASED_SUMMARY = "source_based_summary", "Source-based paraphrase / summary"
        REVIEWER_AUTHORED = "reviewer_authored", "Reviewer-authored learning content"
        AI_ASSISTED_DRAFT = "ai_assisted_draft", "AI-assisted draft (must be verified)"
        OTHER_VERIFIED = "other_verified", "Other verified origin"

    subject=models.ForeignKey(Subject,on_delete=models.CASCADE,related_name="topics")
    title=models.CharField(max_length=200)
    slug=models.SlugField(max_length=220)
    summary=models.TextField(blank=True)
    learning_objectives=models.TextField(blank=True,help_text="One objective per line")
    estimated_minutes=models.PositiveSmallIntegerField(default=15)
    display_order=models.PositiveSmallIntegerField(default=0)
    is_published=models.BooleanField(default=False)
    tracks=models.ManyToManyField(Track,related_name="topics",blank=True,help_text="Learning tracks where this canonical topic appears. Share the same topic across tracks instead of copying it.")
    review_status=models.CharField(max_length=12,choices=ReviewStatus.choices,default=ReviewStatus.DRAFT)
    origin=models.CharField(max_length=24,choices=Origin.choices,default=Origin.CURRICULUM_OUTLINE)
    source_title=models.CharField(max_length=250,blank=True,help_text="Document/course/reference title; do not guess.")
    source_organization=models.CharField(max_length=200,blank=True,help_text="Publisher, school, or organization if known.")
    source_edition=models.CharField(max_length=120,blank=True)
    source_year=models.CharField(max_length=80,blank=True,help_text="Year or date if known; unknown is allowed.")
    source_page=models.CharField(max_length=100,blank=True,help_text="Page, section, course code, or location if known.")
    source_url=models.URLField(blank=True)
    source_notes=models.TextField(blank=True,help_text="Learner-visible source/context notes (limitations or curriculum mapping); keep internal reviewer comments in review_note.")
    created_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True,related_name="curriculum_topics_created")
    reviewed_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,blank=True,related_name="curriculum_topics_reviewed")
    reviewed_at=models.DateTimeField(null=True,blank=True)
    review_note=models.CharField(max_length=500,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        ordering=["subject","display_order","title"]
        constraints=[models.UniqueConstraint(fields=["subject","slug"],name="unique_topic_slug_per_subject")]
    def save(self, *args, **kwargs):
        # Keep the legacy published flag in sync with review state. Existing
        # code/tests that explicitly set is_published=True remain compatible;
        # workflow transitions set review_status and publication together.
        if self.review_status == self.ReviewStatus.PUBLISHED:
            if not self.is_published:
                # Explicit unpublish must win; mark the item for correction/re-review.
                self.review_status = self.ReviewStatus.CORRECTION
        elif self.review_status == self.ReviewStatus.DRAFT and self.is_published:
            # Backward-compatible authoring path; the reviewer workflow sets both.
            self.review_status = self.ReviewStatus.PUBLISHED
        else:
            self.is_published = False
        if kwargs.get("update_fields") is not None:
            # State normalization may change both values even when caller only
            # requested one; persist the invariant together.
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"review_status", "is_published"}
        super().save(*args, **kwargs)
        # Preserve the original subject's track as the default membership for
        # new topics; admin/editor may add other tracks to share one canonical topic.
        if self.pk and not self.tracks.exists():
            self.tracks.add(self.subject.track)
    @property
    def has_reviewable_source(self):
        return bool(self.source_title.strip() or self.source_url.strip())
    @property
    def primary_track(self):
        """Choose a safe active navigation track for views without route context."""
        active_tracks = [track for track in self.tracks.all() if track.is_active]
        if self.subject.track in active_tracks:
            return self.subject.track
        if active_tracks:
            return sorted(active_tracks, key=lambda track: (not track.is_current_class_track, track.display_order, track.name))[0]
        return self.subject.track
    def __str__(self): return self.title


class StudyFocus(models.Model):
    class Mode(models.TextChoices):
        NORMAL = "normal", "Normal — optional activities available"
        LIGHT = "light", "Light — quick activity emphasis"
        PAUSED = "paused", "Pause extras — class work comes first"
    mode = models.CharField(max_length=12, choices=Mode.choices, default=Mode.NORMAL)
    title = models.CharField(max_length=160, default="Study at your own pace")
    message = models.TextField(blank=True, default="Optional study activities are here when useful. There are no quotas, streaks, or penalties for taking a break.", help_text="Learner-facing guidance. Keep it supportive and never use guilt or compulsory targets.")
    current_class_topic = models.ForeignKey("Topic", null=True, blank=True, on_delete=models.SET_NULL, related_name="selected_as_current_focus", help_text="Optional published topic from the owner-designated current-class track. Leave blank until class focus is confirmed.")
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = "study focus and workload guidance"
        verbose_name_plural = "study focus and workload guidance"
    def save(self, *args, **kwargs):
        self.pk = 1
        if StudyFocus.objects.filter(pk=1).exists():
            kwargs.pop("force_insert", None)
            kwargs["force_update"] = True
        super().save(*args, **kwargs)
    @classmethod
    def current(cls):
        focus, _ = cls.objects.get_or_create(pk=1)
        return focus
    def __str__(self): return self.title


class StudyResource(models.Model):
    class Status(models.TextChoices):
        REVIEW = "review", "Needs review"
        CORRECTION = "correction", "Needs correction"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Not approved"
    class ResourceType(models.TextChoices):
        NOTES = "notes", "Study notes"
        VIDEO = "video", "Video"
        ARTICLE = "article", "Article / reading"
        DOCUMENT = "document", "Document / slides"
        OTHER = "other", "Other resource"
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="study_resources")
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="study_resource_submissions")
    title = models.CharField(max_length=180)
    description = models.TextField()
    resource_type = models.CharField(max_length=12, choices=ResourceType.choices, default=ResourceType.NOTES)
    resource_url = models.URLField(help_text="Link to a shared document, article, video, or other learning resource.")
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REVIEW)
    review_note = models.CharField(max_length=500, blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="resource_submission_reviews")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering = ["-created_at", "title"]
    def __str__(self): return self.title


class Announcement(models.Model):
    title = models.CharField(max_length=180)
    body = models.TextField()
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="class_announcements")
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta: ordering = ["-created_at"]
    def __str__(self): return self.title


class ResourceProvenance(models.Model):
    """Source/access and rights declaration attached to a shared study resource."""
    class RightsStatus(models.TextChoices):
        UNKNOWN = "unknown", "Not yet established"
        LINK_ONLY = "link_only", "Share link only — no copy/reupload permission claimed"
        PERMISSION = "permission", "Permission to share confirmed by submitter"
        OPEN_LICENSE = "open_license", "Open licence stated (review licence terms)"
        PUBLIC_DOMAIN = "public_domain", "Public domain stated (review basis)"
        RESTRICTED = "restricted", "Restricted / do not distribute"
    resource = models.OneToOneField(StudyResource, on_delete=models.CASCADE, related_name="provenance")
    author_or_organisation = models.CharField(max_length=200, blank=True)
    edition = models.CharField(max_length=120, blank=True)
    publication_date = models.CharField(max_length=80, blank=True, help_text="Year or date, if known; do not guess.")
    source_access_notes = models.TextField(help_text="Where it comes from and how classmates can access it.")
    rights_status = models.CharField(max_length=20, choices=RightsStatus.choices, default=RightsStatus.UNKNOWN)
    rights_notes = models.TextField(blank=True, help_text="Licence, permission details, limitations, or why status is uncertain.")
    rights_checked = models.BooleanField(default=False)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="resource_provenance_reviews")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        verbose_name = "study resource source and rights record"
        verbose_name_plural = "study resource source and rights records"
    def can_be_published(self):
        return self.rights_status in {self.RightsStatus.LINK_ONLY, self.RightsStatus.PERMISSION, self.RightsStatus.OPEN_LICENSE, self.RightsStatus.PUBLIC_DOMAIN}
    def __str__(self): return f"Source and rights for {self.resource.title}"


class TopicDiscussionPost(models.Model):
    class Status(models.TextChoices):
        REVIEW = "review", "Needs review"
        CORRECTION = "correction", "Needs correction"
        PUBLISHED = "published", "Published"
        REJECTED = "rejected", "Not approved"
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="discussion_posts")
    parent = models.ForeignKey("self", on_delete=models.CASCADE, null=True, blank=True, related_name="replies")
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="topic_discussion_posts")
    title = models.CharField(max_length=180, blank=True)
    body = models.TextField(max_length=5000)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.REVIEW)
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="topic_discussion_reviews")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.CharField(max_length=500, blank=True)
    class Meta: ordering = ["-created_at"]
    def __str__(self): return self.title or f"Reply on {self.topic.title}"


class LearnerFeedback(models.Model):
    class Category(models.TextChoices):
        BUG = "bug", "Something is broken"
        ACADEMIC = "academic", "Academic content concern"
        RESOURCE = "resource", "Resource or access issue"
        IDEA = "idea", "Suggestion"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In progress"
        RESOLVED = "resolved", "Resolved"

    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learner_feedback")
    category = models.CharField(max_length=12, choices=Category.choices)
    message = models.TextField(max_length=5000)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.OPEN)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "learner feedback"
        verbose_name_plural = "learner feedback"

    def __str__(self):
        return f"{self.get_category_display()} feedback from {self.submitted_by} ({self.get_status_display()})"
