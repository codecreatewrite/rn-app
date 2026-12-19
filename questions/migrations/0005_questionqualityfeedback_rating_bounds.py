from django.db import migrations, models
from django.db.models import Q


class Migration(migrations.Migration):
    dependencies = [
        ("questions", "0004_questionqualityfeedback"),
    ]

    operations = [
        migrations.AddConstraint(
            model_name="questionqualityfeedback",
            constraint=models.CheckConstraint(
                condition=Q(rating__gte=1, rating__lte=5),
                name="quality_feedback_rating_1_to_5",
            ),
        ),
    ]
