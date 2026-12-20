from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command, CommandError
from django.test import TestCase


class BootstrapAdminCommandTests(TestCase):
    def test_refuses_sqlite_without_explicit_local_opt_in(self):
        with patch("accounts.management.commands.bootstrap_admin.getpass") as password_prompt:
            with self.assertRaises(CommandError):
                call_command("bootstrap_admin", username="site-owner", stdout=StringIO())
        password_prompt.assert_not_called()
        self.assertFalse(get_user_model().objects.filter(username="site-owner").exists())

    def test_creates_superuser_with_hashed_password(self):
        with patch("accounts.management.commands.bootstrap_admin.getpass", side_effect=["ValidPass!2026", "ValidPass!2026"]):
            call_command("bootstrap_admin", allow_sqlite=True, username="site-owner", email="owner@example.com", stdout=StringIO())
        user = get_user_model().objects.get(username="site-owner")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.is_active)
        self.assertTrue(user.check_password("ValidPass!2026"))
        self.assertNotEqual(user.password, "ValidPass!2026")

    def test_new_admin_rejects_email_already_used_by_another_account(self):
        get_user_model().objects.create_user(
            username="existing-email-owner", email="owner@example.com", password="safe-test-password",
        )
        with patch("accounts.management.commands.bootstrap_admin.getpass", side_effect=["ValidPass!2026", "ValidPass!2026"]):
            with self.assertRaises(CommandError):
                call_command("bootstrap_admin", allow_sqlite=True, username="new-admin", email="OWNER@example.com", stdout=StringIO())
        self.assertFalse(get_user_model().objects.filter(username="new-admin").exists())

    def test_promotion_rejects_email_owned_by_another_account(self):
        target = get_user_model().objects.create_user(username="target-owner", password="existing-pass")
        get_user_model().objects.create_user(
            username="other-email-owner", email="owner@example.com", password="safe-test-password",
        )
        with self.assertRaises(CommandError):
            call_command("bootstrap_admin", allow_sqlite=True, username="target-owner", email="OWNER@example.com", promote_existing=True, stdout=StringIO())
        target.refresh_from_db()
        self.assertFalse(target.is_staff)
        self.assertFalse(target.is_superuser)

    def test_existing_account_requires_explicit_promotion(self):
        user = get_user_model().objects.create_user(username="student", password="student-pass")
        with self.assertRaises(CommandError):
            call_command("bootstrap_admin", allow_sqlite=True, username="student", stdout=StringIO())
        user.refresh_from_db()
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_explicitly_promotes_existing_account_without_changing_password(self):
        user = get_user_model().objects.create_user(username="trusted-owner", password="existing-pass")
        call_command("bootstrap_admin", allow_sqlite=True, username="trusted-owner", promote_existing=True, stdout=StringIO())
        user.refresh_from_db()
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password("existing-pass"))

    def test_inactive_account_is_not_reactivated_by_promotion(self):
        user = get_user_model().objects.create_user(username="suspended-owner", password="existing-pass", is_active=False)
        with self.assertRaises(CommandError):
            call_command("bootstrap_admin", allow_sqlite=True, username="suspended-owner", promote_existing=True, stdout=StringIO())
        user.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_rejects_password_mismatch(self):
        with patch("accounts.management.commands.bootstrap_admin.getpass", side_effect=["FirstPass!2026", "OtherPass!2026"]):
            with self.assertRaises(CommandError):
                call_command("bootstrap_admin", allow_sqlite=True, username="site-owner", stdout=StringIO())
        self.assertFalse(get_user_model().objects.filter(username="site-owner").exists())

    def test_existing_active_superuser_is_safe_to_rerun(self):
        user = get_user_model().objects.create_superuser(username="site-owner", password="owner-pass")
        call_command("bootstrap_admin", allow_sqlite=True, username="site-owner", stdout=StringIO())
        user.refresh_from_db()
        self.assertTrue(user.is_superuser)

    def test_inactive_existing_superuser_cannot_be_bootstrapped_as_active(self):
        user = get_user_model().objects.create_superuser(username="inactive-owner", password="owner-pass", is_active=False)
        with self.assertRaises(CommandError):
            call_command("bootstrap_admin", allow_sqlite=True, username="inactive-owner", stdout=StringIO())
        user.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_blank_username_is_rejected_before_password_prompt(self):
        with patch("accounts.management.commands.bootstrap_admin.getpass") as password_prompt:
            with self.assertRaises(CommandError):
                call_command("bootstrap_admin", allow_sqlite=True, username="   ", stdout=StringIO())
        password_prompt.assert_not_called()

    def test_blank_password_does_not_create_admin(self):
        with patch("accounts.management.commands.bootstrap_admin.getpass", side_effect=["", ""]):
            with self.assertRaises(CommandError):
                call_command("bootstrap_admin", allow_sqlite=True, username="site-owner", stdout=StringIO())
        self.assertFalse(get_user_model().objects.filter(username="site-owner").exists())
