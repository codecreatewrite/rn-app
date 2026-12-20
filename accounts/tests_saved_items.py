from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from curriculum.models import StudyResource, Track, Subject, Topic
from accounts.models import Cohort
from questions.models import Question


class SavedRevisionItemsTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.user = get_user_model().objects.create_user(
            username="saved-learner", password="safe-test-password", cohort=cohort
        )
        self.other_user = get_user_model().objects.create_user(
            username="other-learner", password="safe-test-password", cohort=cohort
        )
        track = Track.objects.create(name="RN prep", slug="rn-prep")
        subject = Subject.objects.create(track=track, name="Medical", slug="medical")
        self.topic = Topic.objects.create(
            subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True
        )
        self.question = Question.objects.create(
            topic=self.topic, prompt="Which finding suggests dehydration?",
            options=["Dry mucosa", "Oedema"], correct_option=0,
            explanation="Dry mucosa can indicate dehydration.",
            status=Question.Status.PUBLISHED,
        )
        self.resource = StudyResource.objects.create(
            topic=self.topic, title="Fluid notes", description="Review notes",
            resource_type=StudyResource.ResourceType.NOTES,
            resource_url="https://example.com/notes",
            status=StudyResource.Status.PUBLISHED,
        )

    def test_saved_page_requires_login(self):
        response = self.client.get(reverse("accounts:saved_items"))
        self.assertEqual(response.status_code, 302)

    def test_saved_items_are_private_to_the_logged_in_user(self):
        self.user.saved_questions.add(self.question)
        self.user.saved_study_resources.add(self.resource)
        self.client.login(username="other-learner", password="safe-test-password")
        response = self.client.get(reverse("accounts:saved_items"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, self.question.prompt)
        self.assertNotContains(response, self.resource.title)

    def test_post_toggle_saves_published_question(self):
        self.client.login(username="saved-learner", password="safe-test-password")
        response = self.client.post(
            reverse("accounts:toggle_saved_question", args=[self.question.pk]),
            {"next": reverse("accounts:saved_items")},
        )
        self.assertRedirects(response, reverse("accounts:saved_items"))
        self.assertTrue(self.user.saved_questions.filter(pk=self.question.pk).exists())

    def test_post_toggle_saves_published_resource(self):
        self.client.login(username="saved-learner", password="safe-test-password")
        self.client.post(reverse("accounts:toggle_saved_resource", args=[self.resource.pk]))
        self.assertTrue(self.user.saved_study_resources.filter(pk=self.resource.pk).exists())

    def test_unpublished_question_cannot_be_saved(self):
        draft = Question.objects.create(
            topic=self.topic, prompt="Draft item", options=["A", "B"],
            correct_option=0, explanation="Draft", status=Question.Status.REVIEW,
        )
        self.client.login(username="saved-learner", password="safe-test-password")
        response = self.client.post(reverse("accounts:toggle_saved_question", args=[draft.pk]))
        self.assertEqual(response.status_code, 404)

    def test_post_toggle_saves_published_topic(self):
        self.client.login(username="saved-learner", password="safe-test-password")
        response = self.client.post(
            reverse("accounts:toggle_saved_topic", args=[self.topic.pk]),
            {"next": reverse("accounts:saved_items")},
        )
        self.assertRedirects(response, reverse("accounts:saved_items"))
        self.assertTrue(self.user.saved_topics.filter(pk=self.topic.pk).exists())

    def test_unpublished_topic_cannot_be_saved(self):
        draft_topic = Topic.objects.create(
            subject=self.topic.subject, title="Draft topic", slug="draft-topic",
            is_published=False,
        )
        self.client.login(username="saved-learner", password="safe-test-password")
        response = self.client.post(
            reverse("accounts:toggle_saved_topic", args=[draft_topic.pk])
        )
        self.assertEqual(response.status_code, 404)

    def test_saved_topic_page_is_private(self):
        self.user.saved_topics.add(self.topic)
        self.client.login(username="other-learner", password="safe-test-password")
        response = self.client.get(reverse("accounts:saved_items"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Fluid balance")

    def test_saved_revision_page_groups_items_with_actions_and_private_empty_states(self):
        self.client.login(username="saved-learner", password="safe-test-password")
        response = self.client.get(reverse("accounts:saved_items"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "saved-items-page")
        self.assertContains(response, "saved-topics-heading")
        self.assertContains(response, "saved-questions-heading")
        self.assertContains(response, "saved-resources-heading")
        self.assertContains(response, "Only you can see this saved list.")
        self.assertContains(response, "No saved topics yet")
        self.assertContains(response, "No saved questions yet")
        self.assertContains(response, "No saved resources yet")

    def test_saved_revision_cards_show_saved_content_and_remove_actions(self):
        self.user.saved_topics.add(self.topic)
        self.user.saved_questions.add(self.question)
        self.user.saved_study_resources.add(self.resource)
        self.client.login(username="saved-learner", password="safe-test-password")
        response = self.client.get(reverse("accounts:saved_items"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "saved-topic-card")
        self.assertContains(response, "saved-question-card")
        self.assertContains(response, "saved-resource-card")
        self.assertContains(response, "Open topic")
        self.assertContains(response, "Remove from saved")
        self.assertContains(response, "https://example.com/notes")
