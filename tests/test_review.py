from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from curriculum.models import Track, Subject, Topic, StudyResource
from questions.models import Question
from review.views import REVIEWER_GROUP_NAME


class SubmissionReviewTests(TestCase):
    def setUp(self):
        track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        subject = Subject.objects.create(track=track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.question = Question.objects.create(
            topic=self.topic, prompt="Review question?", options=["A", "B"],
            correct_option=1, explanation="Because B", status=Question.Status.REVIEW,
        )
        self.resource = StudyResource.objects.create(
            topic=self.topic, title="Review guide", description="A guide",
            resource_url="https://example.com/guide", status=StudyResource.Status.REVIEW,
        )
        self.dashboard = reverse("review:dashboard")
        self.learner = User.objects.create_user(username="learner", password="safe-test-pass-123")
        self.staff = User.objects.create_user(username="staff-member", password="safe-test-pass-123", is_staff=True)
        self.reviewer = User.objects.create_user(username="reviewer", password="safe-test-pass-123")
        reviewer_group, _ = Group.objects.get_or_create(name=REVIEWER_GROUP_NAME)
        self.reviewer.groups.add(reviewer_group)

    def test_dashboard_requires_login_and_reviewer_role(self):
        self.assertEqual(self.client.get(self.dashboard).status_code, 302)
        self.client.login(username="learner", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 403)
        self.client.logout()
        self.client.login(username="staff-member", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 403)

    def test_group_reviewer_can_review_without_staff_or_admin_access(self):
        self.assertFalse(self.reviewer.is_staff)
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)

    def test_superuser_can_review(self):
        User.objects.create_superuser(username="site-admin", password="safe-test-pass-123")
        self.client.login(username="site-admin", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 200)

    def test_reviewer_approves_question_and_resource(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.client.post(reverse("review:submission_action", args=["question", self.question.pk, "approve"]))
        self.client.post(reverse("review:submission_action", args=["resource", self.resource.pk, "approve"]))
        self.question.refresh_from_db()
        self.resource.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
        self.assertEqual(self.resource.status, StudyResource.Status.PUBLISHED)

    def test_rejected_question_remains_unpublished(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.client.post(reverse("review:submission_action", args=["question", self.question.pk, "reject"]))
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.REJECTED)
        self.assertFalse(Question.objects.filter(pk=self.question.pk, status=Question.Status.PUBLISHED).exists())

    def test_review_actions_are_post_only(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        url = reverse("review:submission_action", args=["question", self.question.pk, "approve"])
        self.assertEqual(self.client.get(url).status_code, 405)
