from django.test import TestCase
from django.urls import reverse

from accounts.models import Cohort, User
from review.views import REVIEWER_GROUP_NAME


class ReviewerQueueNavigationTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="Current 400L", is_active=True)
        self.reviewer = User.objects.create_user(username="queue-reviewer", password="safe-test-password", cohort=cohort)
        self.reviewer.groups.create(name=REVIEWER_GROUP_NAME)

    def test_reviewer_dashboard_has_keyboard_accessible_queue_shortcuts_and_targets(self):
        self.client.force_login(self.reviewer)
        response = self.client.get(reverse("review:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="Jump to review queues"')
        for section in ("quality-reports", "editorial-rereview", "question-review", "discussion-review", "resource-review"):
            self.assertContains(response, f'href="#{section}"')
            self.assertContains(response, f'id="{section}"')
        self.assertContains(response, "No learner quality reports waiting for investigation.")
        self.assertContains(response, "No questions waiting for review.")
