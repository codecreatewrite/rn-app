from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from curriculum.models import Track, Subject, Topic
from accounts.models import Cohort
from .forms import QuestionContributionForm
from .models import Question


class QuestionContributionTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.user = get_user_model().objects.create_user(username="learner", password="safe-test-password", cohort=self.cohort)
        track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        subject = Subject.objects.create(track=track, name="Medical Nursing", slug="medical-nursing")
        self.topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.client.login(username="learner", password="safe-test-password")

    def valid_data(self):
        return {
            "topic": self.topic.pk, "prompt": "Which finding may indicate fluid volume deficit?",
            "options_text": "Dry mucous membranes\nPeripheral oedema\nBounding pulse",
            "correct_answer_number": 1, "explanation": "Dry mucous membranes can be a sign of dehydration.",
            "source_title": "Class notes", "source_url": "", "origin": Question.Origin.STUDENT_SUBMITTED,
            "origin_details": "Original student-created study item", "exam_year": "", "exam_session": "", "source_page": "",
        }

    def test_valid_submission_is_saved_for_review_not_published(self):
        form = QuestionContributionForm(data=self.valid_data())
        self.assertTrue(form.is_valid(), form.errors)
        question = form.save(self.user)
        self.assertEqual(question.status, Question.Status.REVIEW)
        self.assertEqual(question.correct_option, 0)
        self.assertEqual(question.options[0], "Dry mucous membranes")

    def test_form_rejects_correct_answer_number_outside_options(self):
        data = self.valid_data(); data["correct_answer_number"] = 4
        form = QuestionContributionForm(data=data)
        self.assertFalse(form.is_valid()); self.assertIn("correct_answer_number", form.errors)

    def test_contribution_page_requires_login(self):
        self.client.logout()
        response = self.client.get(reverse("questions:contribute_question"))
        self.assertEqual(response.status_code, 302); self.assertIn("/accounts/login/", response.url)

    def test_post_contribution_redirects_and_records_review_status(self):
        response = self.client.post(reverse("questions:contribute_question"), self.valid_data())
        self.assertRedirects(response, reverse("questions:my_submissions"))
        self.assertEqual(Question.objects.get(submitted_by=self.user).status, Question.Status.REVIEW)

    def test_my_submissions_shows_own_status_but_not_another_users(self):
        own = Question.objects.create(topic=self.topic, submitted_by=self.user, prompt="My question", options=["A", "B"], correct_option=0, explanation="Because.", status=Question.Status.REVIEW)
        other = get_user_model().objects.create_user(username="other", password="safe-test-password", cohort=self.cohort)
        Question.objects.create(topic=self.topic, submitted_by=other, prompt="Someone else's question", options=["A", "B"], correct_option=0, explanation="Because.", status=Question.Status.REVIEW)
        response = self.client.get(reverse("questions:my_submissions"))
        self.assertEqual(response.status_code, 200); self.assertContains(response, own.prompt); self.assertNotContains(response, "Someone else's question")

    def test_save_answers_renders_selection_and_preserves_time_target(self):
        question = Question.objects.create(topic=self.topic, prompt="Choose the finding", options=["A", "B", "C"], correct_option=1, explanation="Explanation.", status=Question.Status.PUBLISHED)
        response = self.client.post(reverse("questions:topic_quiz", args=["rn-exam-prep", "medical-nursing", "fluid-balance"]), {f"question_{question.pk}": "2", "target_minutes": "15", "action": "save"})
        self.assertEqual(response.status_code, 200); self.assertContains(response, 'value="2" checked'); self.assertContains(response, '<option value="15" selected>15 minutes · Standard</option>')
        session = response.context["active_session"]; self.assertEqual(session.saved_answers, {str(question.pk): 2})
        resumed = self.client.get(reverse("questions:topic_quiz", args=["rn-exam-prep", "medical-nursing", "fluid-balance"]), {"session": session.pk})
        self.assertContains(resumed, 'value="2" checked'); self.assertContains(resumed, '<option value="15" selected>15 minutes · Standard</option>')

    def test_save_and_resume_button_bypasses_browser_required_answers(self):
        Question.objects.create(topic=self.topic, prompt="Choose the finding", options=["A", "B"], correct_option=1, explanation="Explanation.", status=Question.Status.PUBLISHED)
        response = self.client.get(reverse("questions:topic_quiz", args=["rn-exam-prep", "medical-nursing", "fluid-balance"]))
        self.assertContains(response, 'value="save"')
        self.assertContains(response, 'formnovalidate')
        self.assertContains(response, "Save and resume later")
        self.assertContains(response, "not a countdown, limit or deadline")

    def test_topic_without_reviewed_questions_shows_empty_state_without_quiz_controls(self):
        response = self.client.get(reverse("questions:topic_quiz", args=["rn-exam-prep", "medical-nursing", "fluid-balance"]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Questions are still being reviewed")
        self.assertNotContains(response, 'value="save"')
        self.assertNotContains(response, "Save and resume later")

    def test_partial_answers_can_be_saved_and_resumed(self):
        first = Question.objects.create(topic=self.topic, prompt="First question", options=["A", "B"], correct_option=0, explanation="First explanation.", status=Question.Status.PUBLISHED)
        Question.objects.create(topic=self.topic, prompt="Second question", options=["A", "B"], correct_option=1, explanation="Second explanation.", status=Question.Status.PUBLISHED)
        response = self.client.post(reverse("questions:topic_quiz", args=["rn-exam-prep", "medical-nursing", "fluid-balance"]), {f"question_{first.pk}": "1", "target_minutes": "5", "action": "save"})
        self.assertEqual(response.status_code, 200)
        session = response.context["active_session"]
        self.assertEqual(session.saved_answers, {str(first.pk): 1})
        self.assertContains(response, 'value="1" checked')

    def test_topic_quiz_uses_accessible_question_card_and_answer_controls(self):
        Question.objects.create(topic=self.topic, prompt="Accessible prompt?", options=["Option A", "Option B"], correct_option=1, explanation="Option B is correct.", status=Question.Status.PUBLISHED)
        response = self.client.get(reverse("questions:topic_quiz", args=["rn-exam-prep", "medical-nursing", "fluid-balance"]))
        self.assertEqual(response.status_code, 200); self.assertContains(response, 'class="panel question-card"'); self.assertContains(response, 'class="question-option"'); self.assertContains(response, 'name="question_'); self.assertContains(response, "Optional time guide")
        self.assertNotContains(response, 'style="margin:1rem 0;padding:1rem')

    def test_saved_question_control_uses_separate_form_not_nested_quiz_form(self):
        question = Question.objects.create(topic=self.topic, prompt="Bookmark this?", options=["A", "B"], correct_option=0, explanation="A.", status=Question.Status.PUBLISHED)
        response = self.client.get(reverse("questions:topic_quiz", args=["rn-exam-prep", "medical-nursing", "fluid-balance"]))
        self.assertContains(response, f'id="save-question-{question.pk}"'); self.assertContains(response, f'form="save-question-{question.pk}"')

    def test_completed_quiz_links_directly_to_session_answer_review(self):
        question = Question.objects.create(topic=self.topic, prompt="Review this answer", options=["A", "B"], correct_option=0, explanation="A is correct.", status=Question.Status.PUBLISHED)
        response = self.client.post(reverse("questions:topic_quiz", args=["rn-exam-prep", "medical-nursing", "fluid-balance"]), {f"question_{question.pk}": "0", "target_minutes": "10", "action": "finish"})
        session = response.context["saved_session"]; self.assertIsNotNone(session)
        self.assertContains(response, reverse("practice:session_review", args=[session.pk])); self.assertContains(response, "Review this session")

    def test_question_model_rejects_negative_correct_option(self):
        question = Question(topic=self.topic, prompt="Invalid index", options=["A", "B"], correct_option=-1, explanation="Explanation.")
        with self.assertRaises(ValidationError): question.full_clean()

    def test_correct_answer_property_does_not_accept_negative_index(self):
        question = Question(topic=self.topic, prompt="Invalid index", options=["A", "B"], correct_option=-1, explanation="Explanation.")
        self.assertEqual(question.correct_answer, "")

    def test_quality_feedback_page_explains_rating_scope_and_private_review(self):
        question = Question.objects.create(
            topic=self.topic, prompt="Quality review prompt?",
            options=["Option A", "Option B"], correct_option=1,
            explanation="Reviewed rationale.", status=Question.Status.PUBLISHED,
        )
        response = self.client.get(reverse("questions:quality_feedback", args=[question.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "question-feedback-page")
        self.assertContains(response, "question-feedback-context")
        self.assertContains(response, "Ratings describe clarity and usefulness, not correctness.")
        self.assertContains(response, "Authorized reviewers investigate reports")
        self.assertContains(response, "question-feedback-form")
        self.assertContains(response, "not classmates")
        self.assertContains(response, "Reviewed rationale.")
