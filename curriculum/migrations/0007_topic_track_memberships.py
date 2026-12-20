from django.db import migrations, models


def backfill_subject_track_membership(apps, schema_editor):
    Topic = apps.get_model("curriculum", "Topic")
    db_alias = schema_editor.connection.alias
    for topic in Topic.objects.using(db_alias).select_related("subject").iterator():
        topic.tracks.add(topic.subject.track_id)


class Migration(migrations.Migration):
    dependencies = [
        ("curriculum", "0006_one_current_class_track"),
    ]

    operations = [
        migrations.AddField(
            model_name="topic",
            name="tracks",
            field=models.ManyToManyField(
                blank=True,
                help_text="Learning tracks where this canonical topic appears. Share the same topic across tracks instead of copying it.",
                related_name="topics",
                to="curriculum.track",
            ),
        ),
        migrations.RunPython(backfill_subject_track_membership, migrations.RunPython.noop),
    ]
