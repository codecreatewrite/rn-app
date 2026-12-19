import re

from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class PasswordRecoveryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="learner-reset", email="learner@example.com", password="OldSafePass!2026"
        )

    def test_reset_request_sends_link_for_registered_email(self):
        response = self.client.post(reverse("password_reset"), {"email": self.user.email})
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("accounts/reset/", mail.outbox[0].body)
        self.assertIn("password reset was requested", mail.outbox[0].body.lower())

    def test_reset_request_does_not_disclose_unknown_email(self):
        response = self.client.post(reverse("password_reset"), {"email": "unknown@example.com"})
        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)

    def test_email_link_can_change_password_and_sign_in(self):
        self.client.post(reverse("password_reset"), {"email": self.user.email})
        body = mail.outbox[0].body
        match = re.search(r"http://testserver/accounts/reset/([^/]+)/([^/]+)/", body)
        self.assertIsNotNone(match)
        reset_url = reverse("password_reset_confirm", kwargs={"uidb64": match.group(1), "token": match.group(2)})
        confirm_response = self.client.get(reset_url)
        self.assertEqual(confirm_response.status_code, 302)
        password_form_url = confirm_response["Location"]
        response = self.client.post(password_form_url, {
            "new_password1": "NewSafePass!2026",
            "new_password2": "NewSafePass!2026",
        })
        self.assertRedirects(response, reverse("password_reset_complete"))
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("NewSafePass!2026"))
        self.assertTrue(self.client.login(username=self.user.username, password="NewSafePass!2026"))
