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

    def test_profile_directory_visibility_is_opt_in_and_private_fields_are_not_rendered(self):
        self.member.email = "private.contact@example.test"
        self.member.display_name = "Directory learner"
        self.member.profile_bio = "I enjoy peer study."
        self.member.show_in_directory = False
        self.member.save(update_fields=["email", "display_name", "profile_bio", "show_in_directory"])
        self.client.force_login(self.member)
        profile = self.client.get(reverse("accounts:profile"))
        directory = self.client.get(reverse("accounts:member_directory"))
        self.assertEqual(profile.status_code, 200)
        self.assertContains(profile, "profile-privacy-note")
        self.assertContains(profile, "Show my profile in the class directory")
        self.assertEqual(directory.status_code, 200)
        self.assertNotContains(directory, "Directory learner")
        self.member.show_in_directory = True
        self.member.save(update_fields=["show_in_directory"])
        directory = self.client.get(reverse("accounts:member_directory"))
        self.assertContains(directory, "Directory learner")
        self.assertContains(directory, "I enjoy peer study.")
        self.assertNotContains(directory, "private.contact@example.test")

    def test_password_recovery_result_pages_use_consistent_neutral_account_ui(self):
        reset_done = self.client.get(reverse("password_reset_done"))
        reset_complete = self.client.get(reverse("password_reset_complete"))
        self.assertEqual(reset_done.status_code, 200)
        self.assertEqual(reset_complete.status_code, 200)
        self.assertContains(reset_done, "recovery-result-page")
        self.assertContains(reset_done, "If an account with that email exists")
        self.assertContains(reset_done, "does not confirm whether an account is registered")
        self.assertContains(reset_complete, "recovery-result-page")
        self.assertContains(reset_complete, "Password updated")
        self.assertContains(reset_complete, reverse("login"))

    def test_public_home_and_eligibility_boundary_have_clear_page_hooks(self):
        home = self.client.get(reverse("home"))
        eligibility = self.client.get(reverse("eligibility_required"))
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "landing-page")
        self.assertContains(home, "Two connected learning tracks")
        self.assertContains(home, "Learn together.")
        self.assertEqual(eligibility.status_code, 200)
        self.assertContains(eligibility, "eligibility-page")
        self.assertContains(eligibility, "Class access needs confirmation")
        self.assertContains(eligibility, "You do not need to create a second account")

    def test_owner_operations_panel_is_only_rendered_for_superuser(self):
        self.client.force_login(self.member)
        learner_admin = self.client.get(reverse("admin:index"))
        self.assertEqual(learner_admin.status_code, 302)\n        self.assertNotIn("rn-admin-guide", learner_admin.content.decode())
        owner = User.objects.create_superuser(username="owner-panel", password="safe-test-password")
        self.client.force_login(owner)
        owner_admin = self.client.get(reverse("admin:index"))
        self.assertEqual(owner_admin.status_code, 200)
        self.assertContains(owner_admin, "rn-admin-guide")
        self.assertContains(owner_admin, "bootstrap_admin")
        self.assertContains(owner_admin, "Academic review queue")
