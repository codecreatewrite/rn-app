from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User


@override_settings(AXES_ENABLED=True, AXES_FAILURE_LIMIT=3, AXES_COOLOFF_TIME=1)
class LoginBruteForceProtectionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="lockout-user", email="lockout@example.org",
            password="Correct-Test-Password-123",
        )
        self.login_url = reverse("login")

    def test_repeated_bad_passwords_lock_out_following_login_attempts(self):
        for attempt in range(4):
            response = self.client.post(self.login_url, {
                "username": self.user.username,
                "password": "Incorrect-Password",
            })
        self.assertEqual(response.status_code, 429)
        valid_attempt = self.client.post(self.login_url, {
            "username": self.user.username,
            "password": "Correct-Test-Password-123",
        })
        self.assertEqual(valid_attempt.status_code, 429)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_successful_login_clears_prior_failure_tracking(self):
        self.client.post(self.login_url, {
            "username": self.user.username,
            "password": "Incorrect-Password",
        })
        response = self.client.post(self.login_url, {
            "username": self.user.username,
            "password": "Correct-Test-Password-123",
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn("_auth_user_id", self.client.session)
