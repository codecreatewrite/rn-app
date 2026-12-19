from django.test import TestCase
from django.urls import reverse

from accounts.models import User, Cohort
from curriculum.models import Track, Subject, Topic
from practice.models import PracticeSession


class LearnerDashboardTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.user = User.objects.create_user(username="dashlearner", password="safe-test-pass-123", cohort=cohort)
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
        other = User.objects.create_user(username="other", password="safe-test-pass-123", cohort=cohort)
        PracticeSession.objects.create(user=other, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=8, score=7)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["session_count"], 1)
        self.assertEqual(response.context["question_count"], 5)
        self.assertContains(response, "3/5")
        self.assertNotContains(response, "7/8")

    def test_dashboard_shows_only_my_resumable_sessions(self):
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.IN_PROGRESS, question_count=2, saved_answers={"12": 1})
        other = User.objects.create_user(username="other-resume", password="safe-test-pass-123", cohort=cohort)
        PracticeSession.objects.create(user=other, topic=self.topic, status=PracticeSession.Status.IN_PROGRESS, question_count=2, saved_answers={"12": 0})
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Resume")
        self.assertEqual(len(response.context["in_progress_sessions"]), 1)

    def test_dashboard_shows_private_subject_progress_for_published_topics(self):
        second = Topic.objects.create(subject=self.subject, title="Cardiac care", slug="cardiac-care", is_published=True)
        draft = Topic.objects.create(subject=self.subject, title="Draft topic", slug="draft-topic", is_published=False)
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=4, score=3)
        PracticeSession.objects.create(user=self.user, topic=draft, status=PracticeSession.Status.COMPLETED, question_count=2, score=1)
        other = User.objects.create_user(username="subject-progress-other", password="safe-test-pass-123", cohort=cohort)
        PracticeSession.objects.create(user=other, topic=second, status=PracticeSession.Status.COMPLETED, question_count=3, score=2)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        progress = response.context["subject_progress"]
        self.assertEqual(len(progress), 1)
        self.assertEqual(progress[0]["completed_topics"], 1)
        self.assertEqual(progress[0]["published_topics"], 2)
        self.assertEqual(progress[0]["progress_percent"], 50)
        self.assertContains(response, "1 of 2 published topics practiced (50%).")
        self.assertContains(response, '<progress value="1" max="2"', html=False)
        self.assertEqual(progress[0]["completed_topics"], 1)  # draft topic practice is excluded from subject count

    def test_dashboard_subject_progress_is_empty_without_published_topics(self):
        self.topic.is_published = False
        self.topic.save()
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["subject_progress"], [])
    def test_dashboard_suggests_unpracticed_published_topics_privately(self):
        next_topic = Topic.objects.create(subject=self.subject, title="Cardiac care", slug="cardiac-care", is_published=True, estimated_minutes=20)
        draft = Topic.objects.create(subject=self.subject, title="Draft topic", slug="draft-topic", is_published=False)
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=4, score=3)
        PracticeSession.objects.create(user=self.user, topic=draft, status=PracticeSession.Status.COMPLETED, question_count=2, score=1)
        other = User.objects.create_user(username="suggestions-other", password="safe-test-pass-123", cohort=cohort)
        PracticeSession.objects.create(user=other, topic=next_topic, status=PracticeSession.Status.COMPLETED, question_count=3, score=2)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        suggestions = list(response.context["suggested_topics"])
        self.assertEqual([topic.pk for topic in suggestions], [next_topic.pk])
        self.assertContains(response, "Cardiac care")
        self.assertNotIn(draft.pk, [topic.pk for topic in suggestions])
    def test_dashboard_recent_completed_session_has_review_link(self):
        session = PracticeSession.objects.create(
            user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED,
            question_count=5, score=3,
        )
        other = User.objects.create_user(username="dashboard-review-other", password="safe-test-pass-123", cohort=cohort)
        PracticeSession.objects.create(
            user=other, topic=self.topic, status=PracticeSession.Status.COMPLETED,
            question_count=4, score=4,
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("practice:session_review", args=[session.pk]))
        self.assertEqual(len(response.context["recent_sessions"]), 1)
