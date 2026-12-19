from django.test import TestCase
from django.urls import reverse

from curriculum.models import Subject, Topic, Track
from questions.models import Question
from practice.models import PracticeSession, QuestionAttempt
from accounts.models import User, Cohort


class TopicQuizTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        member = User.objects.create_user(username="quiz-member", password="safe-test-pass-123", cohort=cohort)
        self.client.login(username="quiz-member", password="safe-test-pass-123")
        self.track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        self.subject = Subject.objects.create(track=self.track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=self.subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.url = reverse("questions:topic_quiz", kwargs={
            "track_slug": self.track.slug,
            "subject_slug": self.subject.slug,
            "topic_slug": self.topic.slug,
        })
        self.published = Question.objects.create(
            topic=self.topic, prompt="Which is a sign of dehydration?",
            options=["Edema", "Dry mucous membranes", "Bounding pulse"],
            correct_option=1, explanation="Reduced fluid volume can cause dry mucous membranes.",
            status=Question.Status.PUBLISHED,
        )
        Question.objects.create(
            topic=self.topic, prompt="Draft question?", options=["A", "B"],
            correct_option=0, explanation="Draft explanation", status=Question.Status.DRAFT,
        )

    def test_quiz_only_shows_published_questions(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Which is a sign of dehydration?")
        self.assertNotContains(response, "Draft question?")

    def test_post_scores_answer_and_shows_explanation(self):
        response = self.client.post(self.url, {f"question_{self.published.pk}": "1"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your result: 1 / 1")
        self.assertContains(response, "Reduced fluid volume can cause dry mucous membranes.")
        self.assertContains(response, "Your answer:</strong> Dry mucous membranes")
        self.assertContains(response, 'value="1" checked disabled')

    def test_unpublished_topic_is_not_quizzable(self):
        self.topic.is_published = False
        self.topic.save()
        self.assertEqual(self.client.get(self.url).status_code, 404)


class SavedPracticeHistoryTests(TopicQuizTests):
    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user(username='learner', password='safe-test-pass-123', cohort=Cohort.objects.get(name="RN Collective 400L"))
        self.client.login(username='learner', password='safe-test-pass-123')

    def test_logged_in_quiz_saves_session_and_attempt(self):
        response = self.client.post(self.url, {f'question_{self.published.pk}': '1'})
        self.assertEqual(response.status_code, 200)
        session = PracticeSession.objects.get(user=self.user)
        self.assertEqual(session.score, 1)
        self.assertEqual(session.question_count, 1)
        self.assertEqual(session.target_minutes, 10)
        self.assertEqual(session.status, PracticeSession.Status.COMPLETED)
        attempt = QuestionAttempt.objects.get(session=session, question=self.published)
        self.assertTrue(attempt.is_correct)
        self.assertEqual(attempt.selected_option, 1)

    def test_history_requires_login(self):
        self.client.logout()
        self.assertEqual(self.client.get('/practice/history/').status_code, 302)
        self.client.login(username='learner', password='safe-test-pass-123')
        self.assertEqual(self.client.get('/practice/history/').status_code, 200)

    def test_completed_review_uses_question_version_seen_during_attempt(self):
        self.client.post(self.url, {f"question_{self.published.pk}": "1"})
        session = PracticeSession.objects.get(user=self.user, status=PracticeSession.Status.COMPLETED)

        self.published.prompt = "Edited question prompt"
        self.published.options = ["Changed answer A", "Changed answer B", "Changed answer C"]
        self.published.correct_option = 0
        self.published.explanation = "Edited explanation"
        self.published.source_title = "Edited source"
        self.published.save()

        response = self.client.get(reverse("practice:session_review", args=[session.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Which is a sign of dehydration?")
        self.assertContains(response, "Dry mucous membranes")
        self.assertContains(response, "Reduced fluid volume can cause dry mucous membranes.")
        self.assertNotContains(response, "Edited question prompt")
        self.assertNotContains(response, "Changed answer A")
        self.assertNotContains(response, "Edited explanation")


class ResumablePracticeTests(TopicQuizTests):
    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user(username="resumer", password="safe-test-pass-123", cohort=Cohort.objects.get(name="RN Collective 400L"))
        self.client.login(username="resumer", password="safe-test-pass-123")

    def test_save_answers_and_resume_quiz(self):
        response = self.client.post(self.url, {
            f"question_{self.published.pk}": "1", "target_minutes": "15", "action": "save",
        })
        self.assertEqual(response.status_code, 200)
        session = PracticeSession.objects.get(user=self.user, status=PracticeSession.Status.IN_PROGRESS)
        self.assertEqual(session.saved_answers[str(self.published.pk)], 1)
        resume = self.client.get(self.url, {"session": session.pk})
        self.assertEqual(resume.status_code, 200)
        self.assertContains(resume, "Save and resume later")
        self.assertContains(resume, 'value="1" checked')
        finished = self.client.post(self.url, {
            "session_id": session.pk, f"question_{self.published.pk}": "1", "action": "finish",
        })
        session.refresh_from_db()
        self.assertEqual(finished.status_code, 200)
        self.assertEqual(session.status, PracticeSession.Status.COMPLETED)
        self.assertEqual(session.score, 1)
        self.assertEqual(session.saved_answers, {})
