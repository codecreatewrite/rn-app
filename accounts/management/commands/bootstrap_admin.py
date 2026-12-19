from getpass import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = (
        "Create the first RN Collective administrator, or explicitly promote an "
        "existing account. Passwords are entered securely at a prompt."
    )

    def add_arguments(self, parser):
        parser.add_argument("--username", required=True, help="Username for the administrator account")
        parser.add_argument("--email", default="", help="Administrator email address (optional)")
        parser.add_argument(
            "--promote-existing",
            action="store_true",
            help="Explicitly grant staff and superuser privileges to an existing account",
        )

    def handle(self, *args, **options):
        User = get_user_model()
        username = options["username"].strip()
        email = options["email"].strip()
        if not username:
            raise CommandError("Username cannot be blank.")

        existing = User.objects.filter(username=username).first()
        if existing:
            if existing.is_superuser and existing.is_staff:
                self.stdout.write(self.style.SUCCESS(
                    f"'{username}' already has active administrator privileges."
                    if existing.is_active else
                    f"'{username}' already has administrator privileges but is inactive."
                ))
                if not existing.is_active:
                    raise CommandError("This account is inactive. Reactivate it through a trusted admin workflow.")
                return
            if not options["promote_existing"]:
                raise CommandError(
                    f"Account '{username}' already exists. To deliberately promote it, "
                    "rerun with --promote-existing after verifying you own the account."
                )
            existing.is_staff = True
            existing.is_superuser = True
            existing.is_active = True
            if email:
                existing.email = email
            existing.save(update_fields=["is_staff", "is_superuser", "is_active", "email"])
            self.stdout.write(self.style.SUCCESS(f"Existing account '{username}' promoted to administrator."))
            return

        password = getpass("Password (input hidden): ")
        confirmation = getpass("Confirm password (input hidden): ")
        if not password:
            raise CommandError("Password cannot be blank.")
        if password != confirmation:
            raise CommandError("Passwords do not match.")
        user = User(username=username, email=email)
        try:
            validate_password(password, user=user)
        except Exception as exc:
            raise CommandError(str(exc)) from exc
        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(
            f"Administrator '{username}' created. Sign in at /accounts/login/ and open /admin/."
        ))
