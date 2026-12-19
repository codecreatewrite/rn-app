from django.test import TestCase
from django.urls import reverse

from curriculum.models import Subject, Topic, Track
from accounts.models import Cohort, User


class CurriculumPageTests(TestCase):
    def setUp(self):
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        member = User.objects.create_user(username="curriculum-member", password="safe-test-password", cohort=cohort)
        self.client.force_login(member)
        self.track = Track.objects.create(name="Class Study", slug="class-study")
        self.subject = Subject.objects.create(track=self.track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(
            subject=self.subject,
            title="Fluid balance",
            slug="fluid-balance",
            summary="Fluid balance basics.",
            learning_objectives="Identify fluid balance signs.\nExplain monitoring.",
            is_published=True,
        )

    def test_track_list_shows_active_track_and_subject(self):
        response = self.client.get(reverse("curriculum:track_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Class Study")
        self.assertContains(response, "Adult Nursing")

    def test_subject_page_lists_only_published_topics(self):
        Topic.objects.create(subject=self.subject, title="Draft", slug="draft")
        response = self.client.get(reverse(
            "curriculum:subject_detail",
            kwargs={"track_slug": self.track.slug, "subject_slug": self.subject.slug},
        ))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Fluid balance")
        self.assertNotContains(response, "Draft")

    def test_topic_page_displays_objectives(self):
        response = self.client.get(reverse(
            "curriculum:topic_detail",
            kwargs={"track_slug": self.track.slug, "subject_slug": self.subject.slug, "topic_slug": self.topic.slug},
        ))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Identify fluid balance signs.")
        self.assertContains(response, "Explain monitoring.")

    def test_unpublished_topic_returns_404(self):
        draft = Topic.objects.create(subject=self.subject, title="Draft", slug="draft")
        response = self.client.get(reverse(
            "curriculum:topic_detail",
            kwargs={"track_slug": self.track.slug, "subject_slug": self.subject.slug, "topic_slug": draft.slug},
        ))
        self.assertEqual(response.status_code, 404)
