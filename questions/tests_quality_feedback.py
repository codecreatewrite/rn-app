from django.test import TestCase
from django.urls import reverse
from accounts.models import Cohort, User
from curriculum.models import Track, Subject, Topic
from questions.models import Question
from questions.quality_models import QuestionQualityFeedback


class QuestionQualityFeedbackTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.learner = User.objects.create_user(username="quality-learner", password="safe-test-password", cohort=cohort)
        self.other = User.objects.create_user(username="quality-other", password="safe-test-password", cohort=cohort)
        track = Track.objects.create(name="Class Learning", slug="class-learning")
        subject = Subject.objects.create(track=track, name="Nursing", slug="nursing")
        self.topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.question = Question.objects.create(topic=self.topic, prompt="Question prompt?", options=["A", "B"], correct_option=0, explanation="A is correct.", status=Question.Status.PUBLISHED)

    def data(self, **extra):
        result = {"rating": "3", "concern": "answer", "details": "The key may be incorrect; please check against a reference.", "suggested_correction": "Please review option B.", "supporting_source": "Lecture notes, section 2"}
        result.update(extra)
        return result

    def test_login_required(self):
        response = self.client.get(reverse("questions:quality_feedback", args=[self.question.pk]))
        self.assertEqual(response.status_code, 302)

    def test_learner_can_report_and_report_is_private(self):
        self.client.force_login(self.learner)
        response = self.client.post(reverse("questions:quality_feedback", args=[self.question.pk]), self.data())
        self.assertRedirects(response, reverse("questions:quality_feedback", args=[self.question.pk]))
        feedback = QuestionQualityFeedback.objects.get()
        self.assertEqual(feedback.learner, self.learner)
        self.assertEqual(feedback.review_status, QuestionQualityFeedback.ReviewStatus.OPEN)
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
        self.client.force_login(self.other)
        page = self.client.get(reverse("questions:quality_feedback", args=[self.question.pk]))
        self.assertNotContains(page, feedback.details)

    def test_only_published_question_can_be_reported(self):
        self.client.force_login(self.learner)
        self.question.status = Question.Status.DRAFT
        self.question.save()
        self.assertEqual(self.client.get(reverse("questions:quality_feedback", args=[self.question.pk])).status_code, 404)

    def test_issue_requires_details_and_rating_range(self):
        self.client.force_login(self.learner)
        self.client.post(reverse("questions:quality_feedback", args=[self.question.pk]), self.data(details=""))
        self.assertEqual(QuestionQualityFeedback.objects.count(), 0)
        self.client.post(reverse("questions:quality_feedback", args=[self.question.pk]), self.data(rating="9"))
        self.assertEqual(QuestionQualityFeedback.objects.count(), 0)

    def test_one_report_per_learner_question_and_update_reopens(self):
        self.client.force_login(self.learner)
        feedback = QuestionQualityFeedback.objects.create(question=self.question, learner=self.learner, rating=2, concern="answer", details="Check the answer.")
        feedback.review_status, feedback.reviewer_note = QuestionQualityFeedback.ReviewStatus.RESOLVED, "Checked against source."
        feedback.save()
        response = self.client.post(reverse("questions:quality_feedback", args=[self.question.pk]), self.data(rating="4"))
        self.assertRedirects(response, reverse("questions:quality_feedback", args=[self.question.pk]))
        feedback.refresh_from_db()
        self.assertEqual(QuestionQualityFeedback.objects.count(), 1)
        self.assertEqual(feedback.rating, 4)
        self.assertEqual(feedback.review_status, QuestionQualityFeedback.ReviewStatus.OPEN)
        self.assertEqual(feedback.reviewer_note, "")

    def test_suspended_learner_cannot_submit_quality_feedback_with_existing_session(self):
        self.client.force_login(self.learner)
        self.learner.is_active = False
        self.learner.save(update_fields=["is_active"])
        response = self.client.get(reverse("questions:quality_feedback", args=[self.question.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_logged_in_non_cohort_user_cannot_submit_quality_feedback(self):
        outsider = User.objects.create_user(username="outsider", password="safe-test-password")
        self.client.force_login(outsider)
        response = self.client.get(reverse("questions:quality_feedback", args=[self.question.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:eligibility_required"), response.url)
