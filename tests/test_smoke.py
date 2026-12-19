from django.test import TestCase
from django.urls import reverse

class SmokeTests(TestCase):
    def test_home_loads(self):
        response=self.client.get(reverse("home"))
        self.assertEqual(response.status_code,200)
    def test_public_landing_page_explains_tracks_and_educational_boundaries(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        for phrase in (
            "Current Class Learning", "NMCN Exam Preparation",
            "Join with class invite code", "Log in to your account",
            "not an official NMCN portal", "not a guarantee of examination success",
            "No public scoreboards", "Student contributions go through academic review",
        ):
            self.assertContains(response, phrase)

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
        self.assertIn("details>summary{font-weight:750;cursor:pointer}", stylesheet)
        self.assertIn("table{display:block;max-width:100%;overflow-x:auto", stylesheet)
        self.assertIn("form button+button", stylesheet)
        self.assertIn("blockquote{margin:1rem 0", stylesheet)

    def test_shared_stylesheet_has_form_validation_and_status_accessibility_states(self):
        from pathlib import Path
        from django.conf import settings

        stylesheet = (Path(settings.BASE_DIR) / "templates" / "base.html").read_text()
        self.assertIn("input:disabled,select:disabled,textarea:disabled,button:disabled", stylesheet)
        self.assertIn('input[aria-invalid="true"]', stylesheet)
        self.assertIn(".helptext,.form-help,.field-help", stylesheet)
        self.assertIn("fieldset{border:1px solid var(--line)", stylesheet)
        self.assertIn("[role=\"status\"]{overflow-wrap:anywhere}", stylesheet)
        self.assertIn("button:focus-visible,.button:focus-visible", stylesheet)
