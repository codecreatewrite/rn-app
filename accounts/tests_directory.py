from django.test import TestCase
from django.urls import reverse

from accounts.models import Cohort, User


class MemberDirectoryPrivacyTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="Current 400L", is_active=True)
        self.other_cohort = Cohort.objects.create(name="Previous 400L", is_active=False)
        self.viewer = User.objects.create_user(
            username="directory-viewer", password="safe-test-password", cohort=self.cohort,
        )
        self.same_class = User.objects.create_user(
            username="same-class", password="safe-test-password", cohort=self.cohort,
            display_name="Visible Classmate", profile_bio="Same class", show_in_directory=True,
        )
        self.other_class = User.objects.create_user(
            username="other-class", password="safe-test-password", cohort=self.other_cohort,
            display_name="Other Cohort Member", profile_bio="Different class", show_in_directory=True,
        )
        self.suspended = User.objects.create_user(
            username="suspended-member", password="safe-test-password", cohort=self.cohort,
            display_name="Suspended Classmate", show_in_directory=True, is_active=False,
        )
        self.opted_out = User.objects.create_user(
            username="opted-out", password="safe-test-password", cohort=self.cohort,
            display_name="Private Classmate", show_in_directory=False,
        )

    def test_directory_shows_only_opted_in_active_members_of_viewers_cohort(self):
        self.client.force_login(self.viewer)
        response = self.client.get(reverse("accounts:member_directory"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Visible Classmate")
        self.assertContains(response, "Same class")
        self.assertNotContains(response, "Other Cohort Member")
        self.assertNotContains(response, "Different class")
        self.assertNotContains(response, "Suspended Classmate")
        self.assertNotContains(response, "Private Classmate")
