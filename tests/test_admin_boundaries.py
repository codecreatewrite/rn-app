from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class OwnerOnlyAdminBoundaryTests(TestCase):
    def setUp(self):
        self.staff = User.objects.create_user(
            username="ordinary-staff", password="safe-test-pass-123", is_staff=True,
        )
        self.reviewer = User.objects.create_user(
            username="content-reviewer", password="safe-test-pass-123", is_staff=True,
        )
        self.owner = User.objects.create_superuser(
            username="admin-owner", password="safe-test-pass-123",
        )
        from django.contrib.auth.models import Group
        reviewer_group, _ = Group.objects.get_or_create(name="Content Reviewers")
        self.reviewer.groups.add(reviewer_group)
        self.admin_urls = [
            reverse("admin:accounts_cohort_changelist"),
            reverse("admin:accounts_user_changelist"),
            reverse("admin:curriculum_track_changelist"),
            reverse("admin:curriculum_subject_changelist"),
            reverse("admin:curriculum_topic_changelist"),
            reverse("admin:curriculum_studyresource_changelist"),
            reverse("admin:curriculum_announcement_changelist"),
            reverse("admin:curriculum_studyfocus_changelist"),
            reverse("admin:questions_question_changelist"),
            reverse("admin:practice_practicesession_changelist"),
        ]

    def test_ordinary_staff_cannot_open_owner_admin_models(self):
        self.client.force_login(self.staff)
        for url in self.admin_urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_content_reviewer_cannot_open_owner_admin_models(self):
        self.client.force_login(self.reviewer)
        for url in self.admin_urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_superuser_can_open_owner_admin_models(self):
        self.client.force_login(self.owner)
        for url in self.admin_urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)
