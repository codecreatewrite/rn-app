from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("curriculum", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]
    operations = [
        migrations.AlterField(
            model_name="studyresource", name="status",
            field=models.CharField(choices=[("review", "Needs review"), ("correction", "Needs correction"), ("published", "Published"), ("rejected", "Not approved")], default="review", max_length=12),
        ),
        migrations.AddField(model_name="studyresource", name="review_note", field=models.CharField(blank=True, max_length=500)),
        migrations.AddField(model_name="studyresource", name="reviewed_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="studyresource", name="reviewed_by", field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="resource_submission_reviews", to=settings.AUTH_USER_MODEL)),
        migrations.AlterField(
            model_name="topicdiscussionpost", name="status",
            field=models.CharField(choices=[("review", "Needs review"), ("correction", "Needs correction"), ("published", "Published"), ("rejected", "Not approved")], default="review", max_length=12),
        ),
    ]
