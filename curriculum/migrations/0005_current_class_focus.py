from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("curriculum", "0004_alter_learnerfeedback_options"),
    ]

    operations = [
        migrations.AddField(
            model_name="track",
            name="is_current_class_track",
            field=models.BooleanField(
                default=False,
                help_text="Owner marks the one track used for current class focus. Do not guess from the track name.",
            ),
        ),
        migrations.AddField(
            model_name="studyfocus",
            name="current_class_topic",
            field=models.ForeignKey(
                blank=True,
                help_text="Optional published topic from the owner-designated current-class track. Leave blank until class focus is confirmed.",
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="selected_as_current_focus",
                to="curriculum.topic",
            ),
        ),
    ]
