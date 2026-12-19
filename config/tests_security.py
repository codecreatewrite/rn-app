import os
import subprocess
import sys

from django.conf import settings
from django.test import SimpleTestCase, override_settings

from config.settings import email_backend_for_configuration


class ProductionSecurityConfigurationTests(SimpleTestCase):
    def test_security_headers_and_protective_middleware_are_present(self):
        self.assertFalse(settings.DEBUG)
        self.assertTrue(settings.SECURE_CONTENT_TYPE_NOSNIFF)
        self.assertEqual(settings.X_FRAME_OPTIONS, "DENY")
        self.assertEqual(settings.SECURE_REFERRER_POLICY, "same-origin")
        self.assertEqual(settings.SECURE_CROSS_ORIGIN_OPENER_POLICY, "same-origin")
        self.assertIn("django.middleware.security.SecurityMiddleware", settings.MIDDLEWARE)
        self.assertIn("django.middleware.csrf.CsrfViewMiddleware", settings.MIDDLEWARE)
        self.assertIn("django.contrib.sessions.middleware.SessionMiddleware", settings.MIDDLEWARE)
        self.assertIn("django.contrib.auth.middleware.AuthenticationMiddleware", settings.MIDDLEWARE)
        self.assertIn("axes.middleware.AxesMiddleware", settings.MIDDLEWARE)
        self.assertEqual(settings.MIDDLEWARE[-1], "axes.middleware.AxesMiddleware")
        self.assertEqual(settings.AXES_FAILURE_LIMIT, 5)
        self.assertEqual(settings.AXES_COOLOFF_TIME, 1)
        self.assertEqual(settings.AXES_LOCKOUT_PARAMETERS, ["username"])
        self.assertEqual(settings.AXES_CLIENT_IP_CALLABLE, "config.security.get_login_attempt_client_ip")
        self.assertTrue(settings.AXES_USE_ATTEMPT_EXPIRATION)
        self.assertTrue(settings.AXES_DISABLE_ACCESS_LOG)
        self.assertEqual(settings.AUTHENTICATION_BACKENDS[0], "axes.backends.AxesStandaloneBackend")

    @override_settings(SECURE_SSL_REDIRECT=True, SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True)
    def test_https_redirect_and_secure_session_csrf_cookies_can_be_enabled(self):
        self.assertTrue(settings.SECURE_SSL_REDIRECT)
        self.assertTrue(settings.SESSION_COOKIE_SECURE)
        self.assertTrue(settings.CSRF_COOKIE_SECURE)

    def test_hsts_is_off_by_default_until_production_host_is_verified(self):
        self.assertEqual(settings.SECURE_HSTS_SECONDS, 0)
        self.assertFalse(settings.SECURE_HSTS_INCLUDE_SUBDOMAINS)
        self.assertFalse(settings.SECURE_HSTS_PRELOAD)

    def test_password_reset_email_backend_never_prints_tokens_in_production_logs(self):
        self.assertEqual(
            email_backend_for_configuration(False, "", "", ""),
            "django.core.mail.backends.dummy.EmailBackend",
        )
        self.assertEqual(
            email_backend_for_configuration(True, "", "", ""),
            "django.core.mail.backends.console.EmailBackend",
        )
        self.assertEqual(
            email_backend_for_configuration(False, "smtp.example.org", "sender", "secret"),
            "django.core.mail.backends.smtp.EmailBackend",
        )

    def test_production_secret_key_must_be_configured_and_not_development_fallback(self):
        from config.settings import SECRET_KEY
        self.assertTrue(SECRET_KEY)
        self.assertNotEqual(SECRET_KEY, "unsafe-development-key-change-me")
        self.assertFalse(settings.DEBUG)

    def test_production_startup_fails_closed_without_secret_key(self):
        env = os.environ.copy()
        env["DJANGO_DEBUG"] = "False"
        env.pop("DJANGO_SECRET_KEY", None)
        result = subprocess.run(
            [sys.executable, "-c", "import config.settings"],
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY must be set", result.stderr)

    def test_production_startup_rejects_development_secret_fallback(self):
        env = os.environ.copy()
        env["DJANGO_DEBUG"] = "False"
        env["DJANGO_SECRET_KEY"] = "unsafe-development-key-change-me"
        result = subprocess.run(
            [sys.executable, "-c", "import config.settings"],
            env=env,
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("insecure development SECRET_KEY", result.stderr)

    def test_allowed_hosts_are_explicit_not_wildcard(self):
        self.assertTrue(settings.ALLOWED_HOSTS)
        self.assertNotIn("*", settings.ALLOWED_HOSTS)
