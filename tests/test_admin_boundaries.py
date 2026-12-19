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
            reverse("admin:curriculum_learnerfeedback_changelist"),
            reverse("admin:questions_question_changelist"),
            reverse("admin:practice_practicesession_changelist"),
            reverse("admin:axes_accessattempt_changelist"),
            reverse("admin:axes_accesslog_changelist"),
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

    def test_every_registered_app_model_admin_is_owner_only(self):
        from django.contrib import admin
        from types import SimpleNamespace

        request = SimpleNamespace(user=self.staff)
        protected_apps = {"accounts", "curriculum", "questions", "practice", "axes"}
        registered = [
            (model, model_admin)
            for model, model_admin in admin.site._registry.items()
            if model._meta.app_label in protected_apps
        ]
        self.assertTrue(registered, "Expected app models to be registered in Django Admin")
        for model, model_admin in registered:
            with self.subTest(model=model._meta.label):
                self.assertFalse(model_admin.has_module_permission(request))
                self.assertFalse(model_admin.has_view_permission(request))
                self.assertFalse(model_admin.has_add_permission(request))
                self.assertFalse(model_admin.has_change_permission(request))
                self.assertFalse(model_admin.has_delete_permission(request))

    def test_axes_login_records_are_owner_only_read_only_and_not_addable(self):
        from django.contrib import admin
        from axes.models import AccessAttempt, AccessLog

        for model in (AccessAttempt, AccessLog):
            model_admin = admin.site._registry[model]
            with self.subTest(model=model.__name__):
                self.assertEqual(
                    set(model_admin.get_readonly_fields(None, None)),
                    {field.name for field in model._meta.fields},
                )
                self.assertFalse(model_admin.has_add_permission(None))
                self.assertIn("username", model_admin.list_display)
                self.assertIn("ip_address", model_admin.list_display)

    def test_owner_feedback_inbox_can_update_status_but_not_submission_content(self):
        from django.contrib import admin
        from curriculum.models import LearnerFeedback

        model_admin = admin.site._registry[LearnerFeedback]
        self.assertIn("status", model_admin.list_display)
        self.assertEqual(
            set(model_admin.readonly_fields),
            {"submitted_by", "category", "message", "created_at", "updated_at"},
        )

    def test_owner_can_read_feedback_and_manage_status_in_inbox(self):
        from curriculum.models import LearnerFeedback

        feedback = LearnerFeedback.objects.create(
            submitted_by=self.staff,
            category=LearnerFeedback.Category.BUG,
            message="Topic page is not loading on mobile.",
        )
        self.client.force_login(self.owner)
        response = self.client.get(reverse("admin:curriculum_learnerfeedback_change", args=[feedback.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Topic page is not loading on mobile.")
        self.assertContains(response, 'name="status"')
