from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("questions", "0003_question_origin_provenance"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.CreateModel(
            name="QuestionQualityFeedback",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("rating", models.PositiveSmallIntegerField(help_text="Clarity/usefulness rating, not a correctness verdict.")),
                ("concern", models.CharField(choices=[("none", "General quality feedback"), ("prompt", "Question wording or clarity"), ("options", "Answer choices"), ("answer", "Possible incorrect answer key"), ("explanation", "Explanation or rationale"), ("source", "Source or provenance"), ("outdated", "Potentially outdated information"), ("other", "Other academic concern")], default="none", max_length=12)),
                ("details", models.TextField(blank=True, max_length=2000)),
                ("suggested_correction", models.TextField(blank=True, max_length=2000)),
                ("supporting_source", models.CharField(blank=True, max_length=500)),
                ("review_status", models.CharField(choices=[("open", "Open — awaiting review"), ("investigating", "Under investigation"), ("resolved", "Reviewed — no change"), ("actioned", "Editorial action taken")], default="open", max_length=16)),
                ("reviewer_note", models.CharField(blank=True, max_length=1000)),
                ("reviewed_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("learner", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="question_quality_feedback", to=settings.AUTH_USER_MODEL)),
                ("question", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="quality_feedback", to="questions.question")),
                ("reviewed_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="question_quality_reviews", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["review_status", "-updated_at"]},
        ),
        migrations.AddConstraint(model_name="questionqualityfeedback", constraint=models.UniqueConstraint(fields=("question", "learner"), name="one_quality_feedback_per_learner_question")),
    ]
