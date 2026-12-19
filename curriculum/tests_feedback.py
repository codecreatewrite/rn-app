from django.test import TestCase
from django.urls import reverse

from accounts.models import Cohort, User
from curriculum.models import LearnerFeedback


class LearnerFeedbackTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.member = User.objects.create_user(username="feedback-member", password="safe-test-password", cohort=cohort)
        self.other = User.objects.create_user(username="feedback-other", password="safe-test-password", cohort=cohort)

    def test_feedback_page_requires_login(self):
        response = self.client.get(reverse("curriculum:feedback"))
        self.assertRedirects(response, reverse("login") + "?next=" + reverse("curriculum:feedback"))

    def test_member_can_send_private_feedback_and_see_own_history(self):
        self.client.force_login(self.member)
        response = self.client.post(reverse("curriculum:feedback"), {
            "category": "bug", "message": "The topic page does not load on my phone.",
        })
        self.assertRedirects(response, reverse("curriculum:feedback"))
        feedback = LearnerFeedback.objects.get()
        self.assertEqual(feedback.submitted_by, self.member)
        self.assertEqual(feedback.status, LearnerFeedback.Status.OPEN)
        page = self.client.get(reverse("curriculum:feedback"))
        self.assertContains(page, "Feedback is private")
        self.assertContains(page, "Your feedback history")
        self.assertContains(page, "The topic page does not load on my phone.")
        self.assertContains(page, "Open")

    def test_invalid_feedback_is_not_saved(self):
        self.client.force_login(self.member)
        self.client.post(reverse("curriculum:feedback"), {"category": "invalid", "message": ""})
        self.assertEqual(LearnerFeedback.objects.count(), 0)

    def test_feedback_is_not_visible_to_another_learner(self):
        feedback = LearnerFeedback.objects.create(submitted_by=self.member, category="bug", message="Private report")
        self.client.force_login(self.other)
        response = self.client.get(reverse("curriculum:feedback"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, feedback.message)
        self.assertNotContains(response, "Private report")
