from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.models import Cohort, User


class LearnerDashboardRenderingTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.member = User.objects.create_user(
            username="dashboard-member", password="safe-test-password",
            display_name="Learner", cohort=cohort,
        )
        self.reviewer = User.objects.create_user(
            username="dashboard-reviewer", password="safe-test-password", cohort=cohort,
        )
        group, _ = Group.objects.get_or_create(name="Content Reviewers")
        self.reviewer.groups.add(group)

    def test_dashboard_renders_workload_and_study_sections_without_literal_escape_artifacts(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Class workload guidance")
        self.assertContains(response, "Subject progress")
        self.assertContains(response, "Topics to explore next")
        self.assertContains(response, "Contribute and connect")
        self.assertNotContains(response, r"\n<section")
        self.assertNotContains(response, "Open content review queue")

    def test_dashboard_shows_review_queue_to_assigned_reviewer_not_general_staff(self):
        self.client.force_login(self.reviewer)
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Open content review queue")

    def test_login_and_registration_pages_render_account_entry_ui_and_invite_guidance(self):
        login_response = self.client.get(reverse("login"))
        register_response = self.client.get(reverse("register"))
        self.assertEqual(login_response.status_code, 200)
        self.assertEqual(register_response.status_code, 200)
        self.assertContains(login_response, "account-page")
        self.assertContains(login_response, "Welcome back")
        self.assertContains(login_response, "Forgot your password?")
        self.assertContains(register_response, "account-page")
        self.assertContains(register_response, "Eligible class members")
        self.assertContains(register_response, "current class invite code")
        self.assertContains(register_response, "account-note")
