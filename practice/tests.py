from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from curriculum.models import Track, Subject, Topic
from accounts.models import Cohort
from questions.models import Question
from .models import PracticeSession, QuestionAttempt


class PracticeReviewTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.user = get_user_model().objects.create_user(username="reviewer", password="safe-test-password", cohort=self.cohort)
        track = Track.objects.create(name="RN Prep", slug="rn-prep")
        subject = Subject.objects.create(track=track, name="Medical", slug="medical")
        self.topic = Topic.objects.create(subject=subject, title="Fluids", slug="fluids", is_published=True)
        self.question = Question.objects.create(
            topic=self.topic, prompt="Best finding?", options=["A", "B"], correct_option=1,
            explanation="B is the correct choice.", status=Question.Status.PUBLISHED,
        )
        self.session = PracticeSession.objects.create(
            user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED,
            question_count=1, score=0,
        )
        QuestionAttempt.objects.create(
            session=self.session, question=self.question, selected_option=0, is_correct=False,
        )

    def test_owner_can_review_completed_attempt(self):
        self.client.login(username="reviewer", password="safe-test-password")
        response = self.client.get(reverse("practice:session_review", args=[self.session.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Best finding?")
        self.assertContains(response, "Your answer:")
        self.assertContains(response, "B is the correct choice.")
        practice_again = reverse("questions:topic_quiz", args=[self.topic.subject.track.slug, self.topic.subject.slug, self.topic.slug])
        self.assertContains(response, practice_again)

    def test_review_uses_immutable_snapshot_for_source_and_question_details(self):
        attempt = self.session.attempts.get()
        attempt.question_snapshot = {
            "prompt": "Snapshot prompt from practice",
            "options": ["Snapshot option A", "Snapshot option B"],
            "correct_option": 1,
            "explanation": "Snapshot explanation",
            "source_title": "Source captured during attempt",
            "source_url": "https://example.org/verified-source",
            "origin": Question.Origin.REVIEWER_AUTHORED,
        }
        attempt.save(update_fields=["question_snapshot"])
        self.question.prompt = "Current edited question"
        self.question.source_title = ""
        self.question.source_url = ""
        self.question.save(update_fields=["prompt", "source_title", "source_url"])

        self.client.login(username="reviewer", password="safe-test-password")
        response = self.client.get(reverse("practice:session_review", args=[self.session.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Snapshot prompt from practice")
        self.assertContains(response, "Snapshot explanation")
        self.assertContains(response, "Source captured during attempt")
        self.assertContains(response, "https://example.org/verified-source")
        self.assertNotContains(response, "Current edited question")

    def test_other_user_cannot_review_session(self):
        get_user_model().objects.create_user(username="other", password="safe-test-password", cohort=self.cohort)
        self.client.login(username="other", password="safe-test-password")
        response = self.client.get(reverse("practice:session_review", args=[self.session.pk]))
        self.assertEqual(response.status_code, 404)

    def test_in_progress_session_has_no_review_page(self):
        self.client.login(username="reviewer", password="safe-test-password")
        self.session.status = PracticeSession.Status.IN_PROGRESS
        self.session.save(update_fields=["status"])
        response = self.client.get(reverse("practice:session_review", args=[self.session.pk]))
        self.assertEqual(response.status_code, 404)

    def test_retry_mode_only_shows_questions_missed_in_owned_session(self):
        mastered = Question.objects.create(
            topic=self.topic, prompt="Already mastered?", options=["A", "B"],
            correct_option=0, explanation="A is correct.",
            status=Question.Status.PUBLISHED,
        )
        QuestionAttempt.objects.create(
            session=self.session, question=mastered, selected_option=0, is_correct=True,
        )
        self.client.login(username="reviewer", password="safe-test-password")
        url = reverse(
            "questions:topic_quiz",
            args=[self.topic.subject.track.slug, self.topic.subject.slug, self.topic.slug],
        )
        response = self.client.get(url, {"retry_session": self.session.pk})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Best finding?")
        self.assertNotContains(response, "Already mastered?")
        self.assertContains(response, "Focused revision")

    def test_retry_mode_rejects_another_users_session(self):
        get_user_model().objects.create_user(username="other", password="safe-test-password", cohort=self.cohort)
        self.client.login(username="other", password="safe-test-password")
        url = reverse(
            "questions:topic_quiz",
            args=[self.topic.subject.track.slug, self.topic.subject.slug, self.topic.slug],
        )
        response = self.client.get(url, {"retry_session": self.session.pk})
        self.assertEqual(response.status_code, 404)
    def test_review_page_has_dashboard_and_history_navigation(self):
        self.client.login(username="reviewer", password="safe-test-password")
        response = self.client.get(reverse("practice:session_review", args=[self.session.pk]))
        self.assertContains(response, reverse("dashboard"))
        self.assertContains(response, reverse("practice:history"))


    def test_history_page_has_private_learning_record_and_resume_or_review_actions(self):
        self.client.login(username="reviewer", password="safe-test-password")
        response = self.client.get(reverse("practice:history"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "practice-history-page")
        self.assertContains(response, "history-session-card")
        self.assertContains(response, "private reflection tool")
        self.assertContains(response, reverse("practice:session_review", args=[self.session.pk]))
