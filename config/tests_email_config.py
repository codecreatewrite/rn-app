from django.test import SimpleTestCase

from config.email_config import email_backend_for_configuration


class EmailBackendConfigurationTests(SimpleTestCase):
    def test_resend_api_backend_takes_precedence_for_free_render(self):
        self.assertEqual(
            email_backend_for_configuration(False, "smtp.example.com", "user", "password", "re_sending_key"),
            "anymail.backends.resend.EmailBackend",
        )

    def test_smtp_backend_is_selected_when_credentials_are_configured(self):
        self.assertEqual(
            email_backend_for_configuration(False, "smtp.example.com", "user", "password"),
            "django.core.mail.backends.smtp.EmailBackend",
        )

    def test_local_development_uses_console_without_email_credentials(self):
        self.assertEqual(
            email_backend_for_configuration(True, "", "", ""),
            "django.core.mail.backends.console.EmailBackend",
        )

    def test_production_without_email_credentials_never_prints_reset_tokens(self):
        self.assertEqual(
            email_backend_for_configuration(False, "", "", ""),
            "django.core.mail.backends.dummy.EmailBackend",
        )
