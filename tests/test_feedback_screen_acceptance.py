from django.test import TestCase
from django.urls import reverse

from accounts.models import Cohort, User
from curriculum.models import LearnerFeedback, Track, Subject, Topic
from questions.models import Question
from questions.quality_models import QuestionQualityFeedback


class LearnerFeedbackScreenAcceptanceTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="Current 400L", is_active=True)
        self.learner = User.objects.create_user(username="feedback-screen-learner", password="safe-test-password", cohort=cohort)
        other = User.objects.create_user(username="feedback-screen-other", password="safe-test-password", cohort=cohort)
        track = Track.objects.create(name="Current Class Learning", slug="current-class")
        subject = Subject.objects.create(track=track, name="Nursing", slug="nursing")
        topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.question = Question.objects.create(topic=topic, prompt="Question prompt?", options=["A", "B"], correct_option=0, explanation="A is correct.", status=Question.Status.PUBLISHED)
        LearnerFeedback.objects.create(submitted_by=other, category="bug", message="Other learner private feedback")
        QuestionQualityFeedback.objects.create(question=self.question, learner=other, rating=2, concern="answer", details="Other learner question report")

    def test_feedback_screen_explains_privacy_and_sensitive_data_boundary(self):
        self.client.force_login(self.learner)
        response = self.client.get(reverse("curriculum:feedback"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Send feedback")
        self.assertContains(response, "Feedback is private")
        self.assertContains(response, "patient-identifiable information, passwords, or private medical details")
        self.assertContains(response, "Your feedback history")
        self.assertNotContains(response, "Other learner private feedback")

    def test_question_quality_screen_has_accessible_labeled_fields_and_review_boundary(self):
        self.client.force_login(self.learner)
        response = self.client.get(reverse("questions:quality_feedback", args=[self.question.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Ratings describe clarity and usefulness, not correctness")
        self.assertContains(response, "Authorized reviewers investigate reports")
        self.assertContains(response, '<legend>Rating:</legend>')
        self.assertContains(response, 'for="id_concern"')
        self.assertContains(response, "Do not include patient-identifiable details, private records, passwords")
        self.assertNotContains(response, "Other learner question report")

    def test_quality_feedback_screen_can_explain_existing_report_status_privately(self):
        report = QuestionQualityFeedback.objects.create(question=self.question, learner=self.learner, rating=3, concern="explanation", details="Please clarify the rationale.")
        self.client.force_login(self.learner)
        response = self.client.get(reverse("questions:quality_feedback", args=[self.question.pk]))
        self.assertContains(response, "Your previous feedback")
        self.assertContains(response, report.get_review_status_display())
        self.assertContains(response, "Update feedback")
