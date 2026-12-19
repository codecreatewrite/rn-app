from django.test import TestCase
from django.urls import reverse
from accounts.models import Cohort, User
from curriculum.models import Track, Subject, Topic
from questions.models import Question
from questions.quality_models import QuestionQualityFeedback
from review.models import ContentReviewDecision
from review.views import REVIEWER_GROUP_NAME


class ReviewerQualityFeedbackTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.learner = User.objects.create_user(username="reporter", password="safe-test-password", cohort=cohort)
        self.reviewer = User.objects.create_user(username="reviewer", password="safe-test-password", cohort=cohort)
        self.reviewer.groups.create(name=REVIEWER_GROUP_NAME)
        track = Track.objects.create(name="Class Learning", slug="class-learning")
        subject = Subject.objects.create(track=track, name="Nursing", slug="nursing")
        topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.question = Question.objects.create(topic=topic, prompt="Question prompt?", options=["A", "B"], correct_option=0, explanation="A is correct.", status=Question.Status.PUBLISHED)
        self.report = QuestionQualityFeedback.objects.create(question=self.question, learner=self.learner, rating=1, concern="answer", details="Possible wrong key.")

    def action(self, decision, note="Checked against cited course reference."):
        return self.client.post(reverse("review:quality_feedback_action", args=[self.report.pk, decision]), {"reviewer_note": note})

    def test_student_cannot_access_review_queue_or_triage_reports(self):
        self.client.force_login(self.learner)
        self.assertEqual(self.client.get(reverse("review:dashboard")).status_code, 403)
        self.assertEqual(self.action("resolve").status_code, 403)

    def test_reviewer_can_resolve_without_changing_question(self):
        self.client.force_login(self.reviewer)
        response = self.action("resolve")
        self.assertRedirects(response, reverse("review:dashboard"))
        self.report.refresh_from_db()
        self.question.refresh_from_db()
        self.assertEqual(self.report.review_status, QuestionQualityFeedback.ReviewStatus.RESOLVED)
        self.assertEqual(self.report.reviewed_by, self.reviewer)
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
        self.assertEqual(ContentReviewDecision.objects.count(), 0)

    def test_reviewer_editorial_action_unpublishes_for_re_review_and_audits(self):
        self.client.force_login(self.reviewer)
        self.action("action")
        self.report.refresh_from_db()
        self.question.refresh_from_db()
        self.assertEqual(self.report.review_status, QuestionQualityFeedback.ReviewStatus.ACTIONED)
        self.assertEqual(self.question.status, Question.Status.CORRECTION)
        decision = ContentReviewDecision.objects.get()
        self.assertEqual(decision.reviewer, self.reviewer)
        self.assertEqual(decision.decision, ContentReviewDecision.Decision.NEEDS_CORRECTION)
        self.assertIn(str(self.report.pk), decision.review_note)

    def test_resolve_or_action_requires_reason(self):
        self.client.force_login(self.reviewer)
        self.action("resolve", "")
        self.assertEqual(self.report.review_status, QuestionQualityFeedback.ReviewStatus.OPEN)
        self.action("action", "")
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)



    def test_paused_question_can_return_to_queue_for_final_review(self):
        self.client.force_login(self.reviewer)
        self.action("action")
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.CORRECTION)
        response = self.client.post(reverse("review:queue_question_for_re_review", args=[self.question.pk]))
        self.assertRedirects(response, reverse("review:dashboard"))
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.REVIEW)
        self.assertContains(self.client.get(reverse("review:dashboard")), "Questions awaiting review")
        self.assertEqual(ContentReviewDecision.objects.count(), 2)

    def test_only_correction_questions_can_be_returned_to_review_queue(self):
        self.client.force_login(self.reviewer)
        response = self.client.post(reverse("review:queue_question_for_re_review", args=[self.question.pk]))
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
