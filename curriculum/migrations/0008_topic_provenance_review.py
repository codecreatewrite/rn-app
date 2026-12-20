from django.conf import settings
from django.db import migrations, models
from django.db.models import Q
from django.utils import timezone
import django.db.models.deletion


def backfill_topic_review_status(apps, schema_editor):
    Topic = apps.get_model("curriculum", "Topic")
    db_alias = schema_editor.connection.alias
    published_with_source = Topic.objects.using(db_alias).filter(
        is_published=True,
        learning_objectives__gt="",
    ).filter(Q(source_title__gt="") | Q(source_url__gt=""))
    published_with_source.update(review_status="published")
    Topic.objects.using(db_alias).filter(is_published=True).exclude(pk__in=published_with_source.values("pk")).update(
        review_status="correction",
        is_published=False,
        review_note="Unpublished during provenance rollout: add source metadata and learning objectives, then resubmit for academic review.",
    )
    Topic.objects.using(db_alias).filter(is_published=False, review_status="draft").update(review_status="draft")


def backfill_topic_timestamps(apps, schema_editor):
    Topic = apps.get_model("curriculum", "Topic")
    db_alias = schema_editor.connection.alias
    now = timezone.now()
    Topic.objects.using(db_alias).filter(created_at__isnull=True).update(created_at=now)
    Topic.objects.using(db_alias).filter(updated_at__isnull=True).update(updated_at=now)


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0001_initial"),
        ("curriculum", "0007_topic_track_memberships"),
    ]

    operations = [
        migrations.AddField(
            model_name="topic",
            name="review_status",
            field=models.CharField(choices=[("draft", "Draft"), ("review", "Awaiting academic review"), ("correction", "Needs correction"), ("published", "Published"), ("rejected", "Rejected")], default="draft", max_length=12),
        ),
        migrations.AddField(
            model_name="topic",
            name="origin",
            field=models.CharField(choices=[("curriculum_outline", "Curriculum outline / syllabus"), ("source_based_summary", "Source-based paraphrase / summary"), ("reviewer_authored", "Reviewer-authored learning content"), ("ai_assisted_draft", "AI-assisted draft (must be verified)"), ("other_verified", "Other verified origin")], default="curriculum_outline", max_length=24),
        ),
        migrations.AddField(model_name="topic", name="source_title", field=models.CharField(blank=True, help_text="Document/course/reference title; do not guess.", max_length=250)),
        migrations.AddField(model_name="topic", name="source_organization", field=models.CharField(blank=True, help_text="Publisher, school, or organization if known.", max_length=200)),
        migrations.AddField(model_name="topic", name="source_edition", field=models.CharField(blank=True, max_length=120)),
        migrations.AddField(model_name="topic", name="source_year", field=models.CharField(blank=True, help_text="Year or date if known; unknown is allowed.", max_length=80)),
        migrations.AddField(model_name="topic", name="source_page", field=models.CharField(blank=True, help_text="Page, section, course code, or location if known.", max_length=100)),
        migrations.AddField(model_name="topic", name="source_url", field=models.URLField(blank=True)),
        migrations.AddField(model_name="topic", name="source_notes", field=models.TextField(blank=True, help_text="Learner-visible source/context notes (limitations or curriculum mapping); keep internal reviewer comments in review_note.")),
        migrations.AddField(model_name="topic", name="created_by", field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="curriculum_topics_created", to=settings.AUTH_USER_MODEL)),
        migrations.AddField(model_name="topic", name="reviewed_by", field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="curriculum_topics_reviewed", to=settings.AUTH_USER_MODEL)),
        migrations.AddField(model_name="topic", name="reviewed_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="topic", name="review_note", field=models.CharField(blank=True, max_length=500)),
        migrations.AddField(model_name="topic", name="created_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="topic", name="updated_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.RunPython(backfill_topic_review_status, migrations.RunPython.noop),
        migrations.RunPython(backfill_topic_timestamps, migrations.RunPython.noop),
        migrations.AlterField(model_name="topic", name="created_at", field=models.DateTimeField(auto_now_add=True)),
        migrations.AlterField(model_name="topic", name="updated_at", field=models.DateTimeField(auto_now=True)),
    ]
