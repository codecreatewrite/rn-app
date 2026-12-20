from datetime import timedelta
from unittest.mock import patch

from django.db import DatabaseError
from django.test import TestCase, override_settings
from django.utils import timezone
from django.urls import reverse

from accounts.models import LoginRateLimitBucket, User


@override_settings(
    RN_LOGIN_RATE_LIMIT_ENABLED=True,
    RN_LOGIN_RATE_LIMIT_TRUST_X_FORWARDED_FOR=True,
    RN_LOGIN_RATE_LIMIT_WINDOW_SECONDS=600,
    RN_LOGIN_RATE_LIMIT_IP_MAX_HITS=3,
    AXES_ENABLED=False,
)
class LoginIPRateLimitTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="rate-limit-user",
            email="rate-limit@example.org",
            password="Correct-Test-Password-123",
        )
        self.login_url = reverse("login")

    def post_login(self, ip="203.0.113.10", username=None, password="wrong"):
        return self.client.post(
            self.login_url,
            {
                "username": username or self.user.username,
                "password": password,
            },
            HTTP_X_FORWARDED_FOR=ip,
        )

    def test_excess_login_posts_from_one_ip_receive_429_and_retry_after(self):
        for _ in range(3):
            response = self.post_login()
            self.assertEqual(response.status_code, 200)
        response = self.post_login()
        self.assertEqual(response.status_code, 429)
        self.assertGreaterEqual(int(response["Retry-After"]), 1)
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertNotIn(self.user.username, response.content.decode())

    def test_other_ip_has_an_independent_counter(self):
        for _ in range(4):
            response = self.post_login(ip="203.0.113.10")
        self.assertEqual(response.status_code, 429)
        response = self.post_login(ip="203.0.113.11")
        self.assertEqual(response.status_code, 200)

    def test_only_hmac_bucket_key_is_persisted_not_raw_ip_or_username(self):
        self.post_login()
        bucket = LoginRateLimitBucket.objects.get()
        self.assertEqual(bucket.scope, "ip")
        self.assertEqual(len(bucket.bucket_key), 64)
        self.assertNotIn("203.0.113.10", bucket.bucket_key)
        self.assertNotIn(self.user.username, bucket.bucket_key)

    def test_missing_or_invalid_forwarded_ip_fails_closed(self):
        response = self.client.post(
            self.login_url,
            {"username": self.user.username, "password": "wrong"},
        )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(LoginRateLimitBucket.objects.count(), 0)
        response = self.client.post(
            self.login_url,
            {"username": self.user.username, "password": "wrong"},
            HTTP_X_FORWARDED_FOR="not-an-ip, 203.0.113.10",
        )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(LoginRateLimitBucket.objects.count(), 0)

    def test_counter_rolls_over_after_window(self):
        fixed_now = timezone.now()
        with patch("accounts.login_rate_limit_middleware.timezone.now", return_value=fixed_now):
            for _ in range(4):
                response = self.post_login()
            self.assertEqual(response.status_code, 429)
        with patch(
            "accounts.login_rate_limit_middleware.timezone.now",
            return_value=fixed_now + timedelta(minutes=21),
        ):
            response = self.post_login()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(LoginRateLimitBucket.objects.count(), 1)

    @override_settings(RN_LOGIN_RATE_LIMIT_ENABLED=False)
    def test_feature_is_off_by_default_and_does_not_interfere_when_disabled(self):
        response = self.post_login()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(LoginRateLimitBucket.objects.count(), 0)

    @override_settings(RN_LOGIN_RATE_LIMIT_WINDOW_SECONDS=0)
    def test_invalid_window_configuration_fails_closed(self):
        response = self.post_login()
        self.assertEqual(response.status_code, 503)
        self.assertEqual(LoginRateLimitBucket.objects.count(), 0)

    @override_settings(RN_LOGIN_RATE_LIMIT_IP_MAX_HITS=0)
    def test_invalid_hit_limit_configuration_fails_closed(self):
        response = self.post_login()
        self.assertEqual(response.status_code, 503)
        self.assertEqual(LoginRateLimitBucket.objects.count(), 0)

    def test_limiter_store_failure_returns_retryable_503(self):
        with patch(
            "accounts.login_rate_limit_middleware.LoginRateLimitBucket.objects.filter",
            side_effect=DatabaseError("temporary test outage"),
        ):
            response = self.post_login()
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response["Retry-After"], "30")
        self.assertEqual(LoginRateLimitBucket.objects.count(), 0)
