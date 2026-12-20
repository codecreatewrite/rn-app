from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("curriculum", "0005_current_class_focus"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="track",
            constraint=models.UniqueConstraint(
                fields=("is_current_class_track",),
                condition=models.Q(is_current_class_track=True),
                name="one_current_class_track",
        migrations.AddConstraint(
            model_name="track",
            constraint=models.CheckConstraint(
                condition=models.Q(is_current_class_track=False) | models.Q(is_active=True),
                name="current_class_track_must_be_active",
            ),
        ),
            ),
        ),
    ]
