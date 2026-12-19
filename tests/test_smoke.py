from django.test import TestCase
from django.urls import reverse

class SmokeTests(TestCase):
    def test_home_loads(self):
        response=self.client.get(reverse("home"))
        self.assertEqual(response.status_code,200)
    def test_health_reports_database(self):
        response=self.client.get(reverse("health"))
        self.assertEqual(response.status_code,200)
        self.assertEqual(response.json()["status"],"ok")

    def test_shared_stylesheet_has_closed_design_tokens_and_mobile_rules(self):
        from pathlib import Path
        from django.conf import settings

        stylesheet = (Path(settings.BASE_DIR) / "templates" / "base.html").read_text()
        self.assertIn("--shadow:0 8px 26px rgba(19,54,43,.06)}", stylesheet)
        self.assertIn("@media(max-width:560px)", stylesheet)
        self.assertIn(":focus-visible{outline:3px solid", stylesheet)
