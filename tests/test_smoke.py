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
