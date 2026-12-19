from unittest.mock import patch

from django.contrib import admin
from django.test import TestCase, RequestFactory

from accounts.models import User
from curriculum.models import Subject, Topic, Track
from questions.admin import QuestionAdmin
from questions.models import Question
from review.models import ContentReviewDecision


class QuestionAdminAuditTests(TestCase):
    def setUp(self):
        track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        subject = Subject.objects.create(track=track, name="Adult Nursing", slug="adult-nursing")
        topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.question = Question.objects.create(
            topic=topic, prompt="Admin approval test?", options=["A", "B"],
            correct_option=1, explanation="B is correct.", status=Question.Status.REVIEW,
        )
        self.admin_user = User.objects.create_superuser(username="audit-admin", password="safe-test-pass-123")
        self.request = RequestFactory().post("/admin/questions/question/")
        self.request.user = self.admin_user
        self.question_admin = QuestionAdmin(Question, admin.site)

    def test_admin_approval_records_reviewer_timestamp_and_decision(self):
        with patch.object(self.question_admin, "message_user"):
            self.question_admin.approve_questions(self.request, Question.objects.filter(pk=self.question.pk))
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
        self.assertEqual(self.question.reviewed_by, self.admin_user)
        self.assertIsNotNone(self.question.reviewed_at)
        self.assertEqual(self.question.review_note, "Approved through Django Admin.")
        audit = ContentReviewDecision.objects.get(object_id=self.question.pk)
        self.assertEqual(audit.reviewer, self.admin_user)
        self.assertEqual(audit.decision, ContentReviewDecision.Decision.APPROVED)
        self.assertEqual(audit.review_note, "Approved through Django Admin.")

    def test_admin_action_does_not_reapprove_already_published_question(self):
        self.question.status = Question.Status.PUBLISHED
        self.question.save(update_fields=["status"])
        with patch.object(self.question_admin, "message_user"):
            self.question_admin.approve_questions(self.request, Question.objects.filter(pk=self.question.pk))
        self.question.refresh_from_db()
        self.assertIsNone(self.question.reviewed_by)
        self.assertFalse(ContentReviewDecision.objects.filter(object_id=self.question.pk).exists())

    def test_admin_question_status_is_read_only_and_draft_can_enter_review_queue(self):
        self.assertIn("status", self.question_admin.readonly_fields)
        self.question.status = Question.Status.DRAFT
        self.question.save(update_fields=["status"])
        with patch.object(self.question_admin, "message_user"):
            self.question_admin.submit_questions_for_review(self.request, Question.objects.filter(pk=self.question.pk))
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.REVIEW)
        self.assertFalse(ContentReviewDecision.objects.filter(object_id=self.question.pk).exists())
