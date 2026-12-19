from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("curriculum", "0003_learnerfeedback"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="learnerfeedback",
            options={
                "ordering": ["-created_at"],
                "verbose_name": "learner feedback",
                "verbose_name_plural": "learner feedback",
            },
        ),
    ]
