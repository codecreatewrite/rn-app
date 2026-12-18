from django.test import TestCase
from django.urls import reverse
from accounts.models import User
from curriculum.models import Track, Subject, Topic, StudyResource
from questions.models import Question

class SubmissionReviewTests(TestCase):
    def setUp(self):
        track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        subject = Subject.objects.create(track=track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.question = Question.objects.create(topic=self.topic, prompt="Review question?", options=["A", "B"], correct_option=1, explanation="Because B", status=Question.Status.REVIEW)
        self.resource = StudyResource.objects.create(topic=self.topic, title="Review guide", description="A guide", resource_url="https://example.com/guide", status=StudyResource.Status.REVIEW)
        self.dashboard = reverse("review:dashboard")
        User.objects.create_user(username="learner", password="safe-test-pass-123")
        User.objects.create_user(username="reviewer", password="safe-test-pass-123", is_staff=True)
    def test_dashboard_requires_staff(self):
        self.assertEqual(self.client.get(self.dashboard).status_code, 302)
        self.client.login(username="learner", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 403)
    def test_staff_approves_question_and_resource(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 200)
        self.client.post(reverse("review:submission_action", args=["question", self.question.pk, "approve"]))
        self.client.post(reverse("review:submission_action", args=["resource", self.resource.pk, "approve"]))
        self.question.refresh_from_db(); self.resource.refresh_from_db()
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
