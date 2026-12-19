from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class OwnerAdminHomeTests(TestCase):
    def test_owner_admin_index_has_operational_links_and_privilege_guidance(self):
        owner = User.objects.create_superuser(username="admin-home-owner", password="safe-test-password")
        self.client.force_login(owner)
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 200)
        for label, path in (
            ("Class cohort and enrollment", "/admin/accounts/cohort/"),
            ("Current study focus", "/admin/curriculum/studyfocus/"),
            ("Learning tracks", "/admin/curriculum/track/"),
            ("Academic review queue", "/review/"),
            ("Private feedback inbox", "/admin/curriculum/learnerfeedback/"),
            ("Service health", "/health/"),
        ):
            self.assertContains(response, f'href="{path}"')
            self.assertContains(response, label)
        self.assertContains(response, "bootstrap_admin")
        self.assertContains(response, "not grant superuser access to reviewers or learners")

    def test_reviewer_and_ordinary_staff_do_not_get_owner_admin_home(self):
        reviewer = User.objects.create_user(username="admin-home-reviewer", password="safe-test-password", is_staff=True)
        self.client.force_login(reviewer)
        response = self.client.get(reverse("admin:index"))
        # Django Admin's generic index is available to staff; the RN owner-only
        # operations panel and its links must not be rendered for them.
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "RN Collective · Owner operations")
        self.assertNotContains(response, "Class cohort and enrollment")
        self.assertNotContains(response, "bootstrap_admin")
