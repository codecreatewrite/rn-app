from django.contrib import admin, messages
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db import transaction
from review.models import ContentReviewDecision
from accounts.admin_permissions import SuperuserOnlyAdminMixin
from .models import Track, Subject, Topic


class TrackAdminForm(forms.ModelForm):
    class Meta:
        model = Track
        fields = "__all__"

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("is_current_class_track") and not cleaned.get("is_active"):
            raise ValidationError("The Current Class track must be active while designated.")
        if cleaned.get("is_current_class_track"):
            other_tracks = Track.objects.filter(is_current_class_track=True).exclude(pk=self.instance.pk)
            if other_tracks.exists():
                raise ValidationError(
                    "Only one learning track may be designated as the current class track. "
                    "Turn off the existing designation first."
                )
        return cleaned


class SubjectInline(admin.TabularInline):
    model = Subject
    extra = 0


class TopicInline(admin.TabularInline):
    model = Topic
    extra = 0
    fields = (
        "title", "slug", "summary", "learning_objectives", "estimated_minutes",
        "display_order", "tracks", "origin", "source_title", "source_organization",
        "source_edition", "source_year", "source_page", "source_url", "source_notes",
    )
    readonly_fields = ("created_by", "review_status", "is_published", "reviewed_by", "reviewed_at", "review_note")


@admin.register(Track)
class TrackAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    form = TrackAdminForm
    list_display = ("name", "slug", "is_active", "is_current_class_track", "display_order")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SubjectInline]


@admin.register(Subject)
class SubjectAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("name", "track", "is_active", "display_order")
    list_filter = ("track", "is_active")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [TopicInline]


class TopicAdminForm(forms.ModelForm):
    class Meta:
        model = Topic
        fields = "__all__"

    def clean(self):
        cleaned = super().clean()
        if self.instance.pk and self.instance.is_published:
            protected_fields = (
                "subject", "title", "slug", "summary", "learning_objectives",
                "estimated_minutes", "display_order", "origin", "source_title",
                "source_organization", "source_edition", "source_year",
                "source_page", "source_url", "source_notes",
            )
            changed = any(cleaned.get(field) != getattr(self.instance, field) for field in protected_fields)
            selected_tracks = set(track.pk for track in cleaned.get("tracks", []))
            existing_tracks = set(self.instance.tracks.values_list("pk", flat=True))
            if changed or selected_tracks != existing_tracks:
                raise ValidationError(
                    "Published topic content or track mapping cannot be edited directly. "
                    "Use the owner action to pause it for editorial re-review first."
                )
        return cleaned

    def save(self, commit=True):
        topic = super().save(commit=commit)
        if commit and not topic.tracks.exists():
            topic.tracks.add(topic.subject.track)
        return topic


@admin.register(Topic)
class TopicAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    form = TopicAdminForm
    list_display = ("title", "subject", "review_status", "is_published", "origin", "display_order", "estimated_minutes")
    list_filter = ("review_status", "is_published", "origin", "tracks", "subject__track", "subject")
    search_fields = ("title", "summary", "learning_objectives", "source_title", "source_organization")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("is_published", "review_status", "created_by", "reviewed_by", "reviewed_at", "review_note")
    actions = ("submit_topics_for_review", "pause_topics_for_re_review")

    @admin.action(description="Send selected draft/correction topics to academic review")
    def submit_topics_for_review(self, request, queryset):
        eligible = queryset.filter(
            review_status__in=[Topic.ReviewStatus.DRAFT, Topic.ReviewStatus.CORRECTION],
            is_published=False,
        )
        count = eligible.update(review_status=Topic.ReviewStatus.REVIEW, updated_at=timezone.now())
        self.message_user(
            request,
            f"{count} topic(s) sent to academic review; they remain unpublished until approved.",
            messages.SUCCESS,
        )
        skipped = queryset.count() - count
        if skipped:
            self.message_user(
                request,
                f"{skipped} selected topic(s) were skipped because they were already published or not eligible for review.",
                messages.WARNING,
            )

    @admin.action(description="Pause selected published topics for editorial re-review")
    def pause_topics_for_re_review(self, request, queryset):
        count = 0
        now = timezone.now()
        with transaction.atomic():
            for topic in queryset.filter(review_status=Topic.ReviewStatus.PUBLISHED, is_published=True):
                topic.review_status = Topic.ReviewStatus.CORRECTION
                topic.is_published = False
                topic.reviewed_by = request.user
                topic.reviewed_at = now
                topic.review_note = "Owner/admin paused this published topic for editorial re-review before content or track mapping changes."
                topic.save(update_fields=["review_status", "is_published", "reviewed_by", "reviewed_at", "review_note", "updated_at"])
                ContentReviewDecision.objects.create(
                    content_object=topic, reviewer=request.user,
                    decision=ContentReviewDecision.Decision.NEEDS_CORRECTION,
                    review_note=topic.review_note,
                )
                count += 1
        self.message_user(
            request,
            f"{count} published topic(s) paused and hidden from learners for editorial re-review.",
            messages.SUCCESS,
        )

    def save_model(self, request, obj, form, change):
        if not obj.created_by_id:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


from .models import StudyResource, Announcement, ResourceProvenance


class ResourceProvenanceInline(admin.StackedInline):
    model = ResourceProvenance
    extra = 0
    max_num = 1
    readonly_fields = ("rights_checked", "reviewed_by", "reviewed_at")


@admin.register(StudyResource)
class StudyResourceAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("title", "topic", "submitted_by", "resource_type", "status", "created_at")
    list_filter = ("status", "resource_type", "topic__tracks", "topic__subject__track")
    search_fields = ("title", "description", "submitted_by__username")
    # Content and provenance may be edited by the owner, but publication must
    # happen in the reviewer workflow so rights checks and audit records run.
    readonly_fields = ("status", "submitted_by", "created_at", "updated_at", "reviewed_by", "reviewed_at")
    inlines = [ResourceProvenanceInline]


@admin.register(Announcement)
class AnnouncementAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("title", "created_by", "is_published", "created_at")
    list_filter = ("is_published", "created_at")
    search_fields = ("title", "body")
    readonly_fields = ("created_by", "created_at", "updated_at")


from .models import StudyFocus


class StudyFocusAdminForm(forms.ModelForm):
    class Meta:
        model = StudyFocus
        fields = "__all__"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["current_class_topic"].queryset = Topic.objects.filter(
            is_published=True, subject__is_active=True, tracks__is_active=True,
            tracks__is_current_class_track=True,
        ).select_related("subject", "subject__track").distinct()
        self.fields["current_class_topic"].help_text = (
            "Select only an already-published topic from the track explicitly marked as Current Class. "
            "Leave blank until the owner confirms the current topic."
        )


@admin.register(StudyFocus)
class StudyFocusAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    form = StudyFocusAdminForm
    list_display = ("title", "mode", "current_class_topic", "updated_at")
    readonly_fields = ("updated_at",)

    def has_module_permission(self, request):
        return request.user.is_superuser

    def has_view_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_add_permission(self, request):
        return request.user.is_superuser and not StudyFocus.objects.exists()

    def has_change_permission(self, request, obj=None):
        return request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return False


from .models import LearnerFeedback


@admin.register(LearnerFeedback)
class LearnerFeedbackAdmin(SuperuserOnlyAdminMixin, admin.ModelAdmin):
    list_display = ("category", "submitted_by", "status", "created_at", "updated_at")
    list_filter = ("category", "status", "created_at")
    search_fields = ("message", "submitted_by__username", "submitted_by__display_name")
    readonly_fields = ("submitted_by", "category", "message", "created_at", "updated_at")
    ordering = ("status", "-created_at")
