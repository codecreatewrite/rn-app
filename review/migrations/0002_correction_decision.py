from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("review", "0001_initial")]
    operations = [
        migrations.AlterField(
            model_name="contentreviewdecision", name="decision",
            field=models.CharField(choices=[("approved", "Approved and published"), ("correction", "Needs correction"), ("rejected", "Rejected")], max_length=12),
        ),
    ]
