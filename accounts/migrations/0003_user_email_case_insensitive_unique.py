from django.db import migrations, models
from django.db.models import Q
from django.db.models.functions import Lower

def reject_existing_duplicate_emails(apps, schema_editor):
    User = apps.get_model("accounts", "User")
    duplicates = (User.objects.exclude(email="").annotate(normalized_email=Lower("email"))
        .values("normalized_email").annotate(total=models.Count("id")).filter(total__gt=1))
    if duplicates.exists():
        raise RuntimeError("Cannot add case-insensitive unique email constraint: existing accounts contain duplicate email addresses. Resolve duplicates safely, then rerun migrations.")

class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_initial")]
    operations = [
        migrations.RunPython(reject_existing_duplicate_emails, migrations.RunPython.noop),
        migrations.AddConstraint(model_name="user", constraint=models.UniqueConstraint(Lower("email"), condition=~Q(email=""), name="accounts_user_email_ci_unique")),
    ]
