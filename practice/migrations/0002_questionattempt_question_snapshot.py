from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("practice", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="questionattempt",
            name="question_snapshot",
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
