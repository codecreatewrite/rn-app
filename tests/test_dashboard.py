from django.test import TestCase
from django.urls import reverse

from accounts.models import User
from curriculum.models import Track, Subject, Topic
from practice.models import PracticeSession


class LearnerDashboardTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="dashlearner", password="safe-test-pass-123")
        self.track = Track.objects.create(name="RN Prep", slug="rn-prep")
        self.subject = Subject.objects.create(track=self.track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=self.subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.client.login(username="dashlearner", password="safe-test-pass-123")

    def test_dashboard_shows_empty_state_and_stats(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Completed sessions")
        self.assertContains(response, "No topic activity yet.")

    def test_dashboard_counts_only_current_users_sessions(self):
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=5, score=3)
        other = User.objects.create_user(username="other", password="safe-test-pass-123")
        PracticeSession.objects.create(user=other, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=8, score=7)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["session_count"], 1)
        self.assertEqual(response.context["question_count"], 5)
        self.assertContains(response, "3/5")
        self.assertNotContains(response, "7/8")

    def test_dashboard_shows_only_my_resumable_sessions(self):
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.IN_PROGRESS, question_count=2, saved_answers={"12": 1})
        other = User.objects.create_user(username="other-resume", password="safe-test-pass-123")
        PracticeSession.objects.create(user=other, topic=self.topic, status=PracticeSession.Status.IN_PROGRESS, question_count=2, saved_answers={"12": 0})
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Resume")
        self.assertEqual(len(response.context["in_progress_sessions"]), 1)
