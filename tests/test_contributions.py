from django.test import TestCase
from django.urls import reverse

from accounts.models import User, Cohort
from curriculum.models import Subject, Topic, Track
from questions.models import Question


class QuestionContributionTests(TestCase):
    def setUp(self):
        self.track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        self.subject = Subject.objects.create(track=self.track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=self.subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.user = User.objects.create_user(username="contributor", password="safe-test-pass-123", cohort=self.cohort)
        self.client.login(username="contributor", password="safe-test-pass-123")
        self.submit_url = reverse("questions:contribute_question")
        self.list_url = reverse("questions:my_submissions")

    def test_submission_requires_login(self):
        self.client.logout()
        response = self.client.get(self.submit_url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    def test_valid_submission_is_owned_and_queued_for_review_not_published(self):
        self.client.login(username="contributor", password="safe-test-pass-123")
        response = self.client.post(self.submit_url, {
            "topic": self.topic.pk,
            "prompt": "What is an early sign of dehydration?",
            "options_text": "Thirst\nEdema\nCrackles",
            "correct_answer_number": "1",
            "explanation": "Thirst can be an early indicator of fluid deficit.",
            "source_title": "Class notes",
            "source_url": "",
            "origin": Question.Origin.STUDENT_SUBMITTED,
            "origin_details": "Original student-created study item",
            "exam_year": "", "exam_session": "", "source_page": "",
        })
        self.assertRedirects(response, self.list_url)
        question = Question.objects.get(prompt="What is an early sign of dehydration?")
        self.assertEqual(question.submitted_by, self.user)
        self.assertEqual(question.options, ["Thirst", "Edema", "Crackles"])
        self.assertEqual(question.correct_option, 0)
        self.assertEqual(question.status, Question.Status.REVIEW)
        self.assertNotContains(self.client.get(reverse("questions:topic_quiz", kwargs={
            "track_slug": self.track.slug, "subject_slug": self.subject.slug, "topic_slug": self.topic.slug,
        })), question.prompt)

    def test_submissions_page_only_shows_current_users_questions(self):
        other = User.objects.create_user(username="other", password="safe-test-pass-123", cohort=self.cohort)
        Question.objects.create(
            topic=self.topic, submitted_by=other, prompt="Private other submission",
            options=["A", "B"], correct_option=0, explanation="Explanation",
            status=Question.Status.REVIEW,
        )
        self.client.login(username="contributor", password="safe-test-pass-123")
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Private other submission")
        self.assertContains(response, "You haven't submitted any questions yet.")

    def test_invalid_correct_answer_number_is_rejected(self):
        self.client.login(username="contributor", password="safe-test-pass-123")
        response = self.client.post(self.submit_url, {
            "topic": self.topic.pk, "prompt": "Sample?", "options_text": "A\nB",
            "correct_answer_number": "3", "explanation": "Because.",
            "source_title": "", "source_url": "",
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Question.objects.filter(prompt="Sample?").exists())

    def test_contribution_form_uses_shared_flash_message_region_once(self):
        response = self.client.get(self.submit_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content.decode().count('class="message"'), 0)\n        # This page does not create flash messages; the shared base template owns their rendering.
