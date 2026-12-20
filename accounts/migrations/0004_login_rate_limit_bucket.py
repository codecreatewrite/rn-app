from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("accounts", "0003_user_email_case_insensitive_unique"),
    ]

    operations = [
        migrations.CreateModel(
            name="LoginRateLimitBucket",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("bucket_key", models.CharField(max_length=64, unique=True)),
                ("scope", models.CharField(choices=[("ip", "IP address")], max_length=16)),
                ("window_started_at", models.DateTimeField()),
                ("expires_at", models.DateTimeField(db_index=True)),
                ("hit_count", models.PositiveIntegerField(default=1)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
        ),
        migrations.AddIndex(
            model_name="loginratelimitbucket",
            index=models.Index(fields=["scope", "expires_at"], name="accounts_loginrl_scope_exp"),
        ),
    ]
