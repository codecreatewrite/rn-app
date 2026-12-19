from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("questions", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.AlterField(
            model_name="question", name="status",
            field=models.CharField(choices=[("draft", "Draft"), ("review", "Needs review"), ("correction", "Needs correction"), ("published", "Published"), ("rejected", "Not approved")], default="draft", max_length=12),
        ),
        migrations.AddField(model_name="question", name="review_note", field=models.CharField(blank=True, max_length=500)),
        migrations.AddField(model_name="question", name="reviewed_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="question", name="reviewed_by", field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="question_submission_reviews", to=settings.AUTH_USER_MODEL)),
    ]
