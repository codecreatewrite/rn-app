from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Cohort


@override_settings(RN_CLASS_INVITE_CODE="cohort-join-2026")
class MemberRegistrationTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="RN Collective 400L", year_label="400L", is_active=True)
        self.url = reverse("register")

    def valid_payload(self, **overrides):
        payload = {
            "username": "newmember", "email": "member@example.com",
            "display_name": "New Member", "class_invite_code": "cohort-join-2026",
            "password1": "Strong-Password!2026", "password2": "Strong-Password!2026",
        }
        payload.update(overrides)
        return payload

    def test_valid_invite_registers_assigns_active_cohort_and_logs_in(self):
        response = self.client.post(self.url, self.valid_payload())
        self.assertRedirects(response, reverse("dashboard"))
        user = get_user_model().objects.get(username="newmember")
        self.assertEqual(user.cohort, self.cohort)
        self.assertTrue(user.check_password("Strong-Password!2026"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        get_user_model().objects.create_user(
            username="existing-email", email="member@example.com", password="safe-test-password",
        )
        response = self.client.post(self.url, self.valid_payload(email="MEMBER@example.com"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An account already uses this email address")
        self.assertFalse(get_user_model().objects.filter(username="newmember").exists())

    def test_invalid_invite_does_not_create_account(self):
        response = self.client.post(self.url, self.valid_payload(class_invite_code="wrong"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "class invite code is not valid")
        self.assertFalse(get_user_model().objects.filter(username="newmember").exists())

    def test_enrollment_closed_without_active_cohort(self):
        self.cohort.is_active = False
        self.cohort.save(update_fields=["is_active"])
        response = self.client.post(self.url, self.valid_payload())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Class enrollment is closed until the owner configures exactly one active cohort.")
        self.assertFalse(get_user_model().objects.filter(username="newmember").exists())

    def test_code_is_not_rendered_in_registration_form(self):
        response = self.client.get(self.url)
        self.assertContains(response, 'type="password"')
        self.assertNotContains(response, "cohort-join-2026")

    def test_existing_unassigned_member_is_redirected_from_class_learning(self):
        user = get_user_model().objects.create_user(username="unassigned", password="student-pass")
        self.client.force_login(user)
        response = self.client.get(reverse("curriculum:track_list"))
        self.assertRedirects(response, reverse("accounts:eligibility_required"))

    def test_eligible_member_can_access_tracks_and_dashboard(self):
        user = get_user_model().objects.create_user(username="eligible", password="student-pass", cohort=self.cohort)
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("curriculum:track_list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)

    def test_public_home_and_health_remain_available_without_membership(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)
        self.assertEqual(self.client.get(reverse("health")).status_code, 200)

    def test_inactive_cohort_member_loses_class_area_access(self):
        user = get_user_model().objects.create_user(username="inactivecohort", password="student-pass", cohort=self.cohort)
        self.cohort.is_active = False
        self.cohort.save(update_fields=["is_active"])
        self.client.force_login(user)
        self.assertRedirects(self.client.get(reverse("curriculum:track_list")), reverse("accounts:eligibility_required"))

    def test_multiple_active_cohorts_fail_closed(self):
        Cohort.objects.create(name="Unexpected second cohort", is_active=True)
        response = self.client.post(self.url, self.valid_payload())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "exactly one active cohort")
        self.assertFalse(get_user_model().objects.filter(username="newmember").exists())

    def test_staff_without_superuser_role_cannot_manage_cohorts(self):
        staff = get_user_model().objects.create_user(username="staff-only", password="staff-pass", is_staff=True)
        self.client.force_login(staff)
        response = self.client.get("/admin/accounts/cohort/")
        self.assertEqual(response.status_code, 403)

    def test_staff_without_cohort_does_not_bypass_class_eligibility(self):
        staff = get_user_model().objects.create_user(
            username="staff-no-cohort", password="staff-pass", is_staff=True,
        )
        self.client.force_login(staff)
        response = self.client.get(reverse("curriculum:track_list"))
        self.assertRedirects(response, reverse("accounts:eligibility_required"))

    @override_settings(RN_CLASS_INVITE_CODE="rotated-new-code")
    def test_rotated_invite_code_rejects_old_code_and_accepts_new_code(self):
        old_code_response = self.client.post(self.url, self.valid_payload())
        self.assertEqual(old_code_response.status_code, 200)
        self.assertContains(old_code_response, "class invite code is not valid")
        self.assertFalse(get_user_model().objects.filter(username="newmember").exists())

        new_code_response = self.client.post(
            self.url,
            self.valid_payload(class_invite_code="rotated-new-code"),
        )
        self.assertRedirects(new_code_response, reverse("dashboard"))
        member = get_user_model().objects.get(username="newmember")
        self.assertEqual(member.cohort, self.cohort)


@override_settings(RN_CLASS_INVITE_CODE="")
class ClosedEnrollmentTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="RN Collective 400L", year_label="400L", is_active=True)
        self.url = reverse("register")
        self.existing = get_user_model().objects.create_user(
            username="already-enrolled", password="student-pass", cohort=self.cohort,
        )

    def test_closed_registration_preserves_existing_member_access(self):
        self.client.force_login(self.existing)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        self.client.logout()

        response = self.client.post(self.url, {
            "username": "newmember", "email": "member@example.com",
            "display_name": "New Member", "class_invite_code": "some-code",
            "password1": "Strong-Password!2026", "password2": "Strong-Password!2026",
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "class invite code is not valid")
        self.assertTrue(get_user_model().objects.filter(pk=self.existing.pk).exists())
        self.assertFalse(get_user_model().objects.filter(username="newmember").exists())

    def test_suspended_member_with_existing_session_is_logged_out_and_denied(self):
        user = get_user_model().objects.create_user(
            username="suspended-session", password="student-pass", cohort=self.cohort,
        )
        self.client.force_login(user)
        user.is_active = False
        user.save(update_fields=["is_active"])

        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next=/dashboard/")
        self.assertEqual(
            self.client.get(reverse("curriculum:track_list")).status_code,
            302,
        )
        self.assertRedirects(
            self.client.get(reverse("curriculum:track_list")),
            f"{reverse('login')}?next=/study/",
        )

    def test_database_rejects_case_insensitive_duplicate_email(self):
        get_user_model().objects.create_user(username="email-owner", email="Unique.Member@example.com", password="safe-test-password")
        from django.db import IntegrityError, transaction
        with self.assertRaises(IntegrityError), transaction.atomic():
            get_user_model().objects.create_user(username="email-collision", email="unique.member@EXAMPLE.com", password="safe-test-password")

    @override_settings(RN_CLASS_INVITE_CODE="some-code")
    def test_registration_shows_safe_error_if_database_email_constraint_races(self):
        from unittest.mock import patch
        from django.db import IntegrityError
        payload = {
            "username": "newmember", "email": "member@example.com",
            "display_name": "New Member", "class_invite_code": "some-code",
            "password1": "Strong-Password!2026", "password2": "Strong-Password!2026",
        }
        with patch("accounts.registration_views.MemberRegistrationForm.save", side_effect=IntegrityError):
            response = self.client.post(self.url, payload)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "An account already uses this email address")
        self.assertFalse(get_user_model().objects.filter(username="newmember").exists())
