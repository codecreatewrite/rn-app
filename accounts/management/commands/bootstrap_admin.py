from getpass import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import connection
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
            "--allow-sqlite",
            action="store_true",
            help="Explicitly allow bootstrap against SQLite for local development/testing only",
        )
        parser.add_argument(
            "--promote-existing",
            action="store_true",
            help="Explicitly grant staff and superuser privileges to an existing account",
        )

    def handle(self, *args, **options):
        if connection.vendor == "sqlite" and not options["allow_sqlite"]:
            raise CommandError(
                "Refusing to bootstrap an administrator against SQLite. Set DATABASE_URL to the intended PostgreSQL database, "
                "or pass --allow-sqlite for explicit local development/testing only."
            )
        User = get_user_model()
        username = options["username"].strip()
        email = options["email"].strip()
        if not username:
            raise CommandError("Username cannot be blank.")

        existing = User.objects.filter(username=username).first()
        if email:
            duplicate_email = User.objects.filter(email__iexact=email).exclude(pk=existing.pk if existing else None).first()
            if duplicate_email:
                raise CommandError(
                    f"Email address is already assigned to account '{duplicate_email.username}'. "
                    "Verify the intended account and use a unique administrator email."
                )
        if existing:
            if existing.is_superuser and existing.is_staff:
                if not existing.is_active:
                    raise CommandError("This administrator account is inactive. Reactivate it only through a trusted admin workflow.")
                self.stdout.write(self.style.SUCCESS(f"'{username}' already has administrator privileges."))
                return
            if not options["promote_existing"]:
                raise CommandError(f"Account '{username}' already exists. Verify ownership, then rerun with --promote-existing to deliberately elevate it.")
            if not existing.is_active:
                raise CommandError("This account is inactive. Do not reactivate it through bootstrap; investigate its suspension first.")
            existing.is_staff = True
            existing.is_superuser = True
            if email:
                existing.email = email
            existing.save(update_fields=["is_staff", "is_superuser", "email"])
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
            User._meta.get_field("username").clean(username, user)
            validate_password(password, user=user)
        except ValidationError as exc:
            raise CommandError(" ".join(exc.messages)) from exc
        User.objects.create_superuser(username=username, email=email, password=password)
        self.stdout.write(self.style.SUCCESS(f"Administrator '{username}' created. Sign in at /accounts/login/ and open /admin/."))
