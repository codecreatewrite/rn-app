from django.test import TestCase
from django.urls import reverse

from accounts.models import Cohort, User
from curriculum.models import Track, Subject, Topic
from practice.models import PracticeSession


class PracticeHistoryScreenTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="Current 400L", is_active=True)
        self.learner = User.objects.create_user(username="history-learner", password="safe-test-password", cohort=cohort)
        track = Track.objects.create(name="Current Class Learning", slug="current-class")
        subject = Subject.objects.create(track=track, name="Nursing", slug="nursing")
        self.topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)

    def test_empty_history_has_clear_next_step_and_noncompetitive_copy(self):
        self.client.force_login(self.learner)
        response = self.client.get(reverse("practice:history"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your learning record starts when you do")
        self.assertContains(response, "Choose a study topic")
        self.assertContains(response, "private reflection tool")
        self.assertNotContains(response, "leaderboard")

    def test_history_shows_only_own_sessions_and_explains_time_guide_is_not_timer(self):
        own = PracticeSession.objects.create(
            user=self.learner, topic=self.topic, status=PracticeSession.Status.COMPLETED,
            question_count=5, score=3, target_minutes=10,
        )
        outsider = User.objects.create_user(username="history-outsider", password="safe-test-password", cohort=self.learner.cohort)
        PracticeSession.objects.create(
            user=outsider, topic=self.topic, status=PracticeSession.Status.COMPLETED,
            question_count=8, score=7, target_minutes=20,
        )
        self.client.force_login(self.learner)
        response = self.client.get(reverse("practice:history"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "3 / 5")
        self.assertContains(response, "Selected time guide: 10 minutes")
        self.assertContains(response, reverse("practice:session_review", args=[own.pk]))
        self.assertNotContains(response, "7 / 8")
        self.assertNotContains(response, "20 minutes")

    def test_unfinished_session_has_resume_action_not_review_link(self):
        session = PracticeSession.objects.create(
            user=self.learner, topic=self.topic, status=PracticeSession.Status.IN_PROGRESS,
            question_count=3, saved_answers={"1": 0},
        )
        self.client.force_login(self.learner)
        response = self.client.get(reverse("practice:history"))
        self.assertContains(response, "Resume practice")
        self.assertContains(response, f"?session={session.pk}")
        self.assertNotContains(response, "Review answers and explanations")
