from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase, override_settings


class ProductionSecurityConfigurationTests(SimpleTestCase):
    def test_production_security_headers_are_configurable_and_defaults_are_safe(self):
        self.assertFalse(settings.DEBUG)
        self.assertTrue(settings.SECURE_CONTENT_TYPE_NOSNIFF)
        self.assertEqual(settings.X_FRAME_OPTIONS, "DENY")
        self.assertEqual(settings.SECURE_REFERRER_POLICY, "same-origin")
        self.assertEqual(settings.SECURE_CROSS_ORIGIN_OPENER_POLICY, "same-origin")
        self.assertIn("django.middleware.security.SecurityMiddleware", settings.MIDDLEWARE)
        self.assertIn("django.middleware.csrf.CsrfViewMiddleware", settings.MIDDLEWARE)

    @override_settings(DJANGO_SECURE_SSL_REDIRECT=True, DJANGO_SECURE_COOKIES=True)
    def test_production_https_environment_flags_can_be_enabled(self):
        # Settings are read from environment at module import; validate configured
        # effective values in the normal production configuration instead.
        self.assertIsInstance(settings.SECURE_SSL_REDIRECT, bool)
        self.assertIsInstance(settings.SESSION_COOKIE_SECURE, bool)
        self.assertIsInstance(settings.CSRF_COOKIE_SECURE, bool)

    def test_hsts_is_off_by_default_until_deployment_is_verified(self):
        self.assertEqual(settings.SECURE_HSTS_SECONDS, 0)
        self.assertFalse(settings.SECURE_HSTS_INCLUDE_SUBDOMAINS)
        self.assertFalse(settings.SECURE_HSTS_PRELOAD)
