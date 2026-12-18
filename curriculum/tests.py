from django.test import TestCase

from .models import Track, Subject, Topic


class CurriculumModelTests(TestCase):
    def setUp(self):
        self.track = Track.objects.create(name="Class study", slug="class-study")
        self.subject = Subject.objects.create(
            track=self.track, name="Fundamentals", slug="fundamentals"
        )
        self.topic = Topic.objects.create(
            subject=self.subject, title="Vital signs", slug="vital-signs"
        )

    def test_curriculum_relationships(self):
        self.assertEqual(self.subject.track, self.track)
        self.assertEqual(self.topic.subject, self.subject)
        self.assertEqual(self.track.subjects.count(), 1)
        self.assertEqual(self.subject.topics.count(), 1)

    def test_topic_is_unpublished_by_default(self):
        self.assertFalse(self.topic.is_published)

    def test_topic_estimated_time_has_default(self):
        self.assertEqual(self.topic.estimated_minutes, 15)


from django.test import Client
from django.urls import reverse


class CurriculumBrowsingTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        self.subject = Subject.objects.create(
            track=self.track, name="Medical Nursing", slug="medical-nursing"
        )
        self.topic = Topic.objects.create(
            subject=self.subject, title="Fluid balance", slug="fluid-balance",
            summary="Understand fluid balance.", is_published=True,
        )
        self.draft = Topic.objects.create(
            subject=self.subject, title="Draft topic", slug="draft-topic",
            is_published=False,
        )

    def test_track_list_shows_active_track_and_subject(self):
        response = self.client.get(reverse("curriculum:track_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "RN Exam Prep")
        self.assertContains(response, "Medical Nursing")

    def test_subject_page_only_shows_published_topics(self):
        response = self.client.get(
            reverse("curriculum:subject_detail", args=[self.track.slug, self.subject.slug])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Fluid balance")
        self.assertNotContains(response, "Draft topic")

    def test_topic_page_shows_learning_content(self):
        self.topic.learning_objectives = "Explain fluid balance\\nIdentify imbalance"
        self.topic.save()
        response = self.client.get(
            reverse("curriculum:topic_detail", args=[
                self.track.slug, self.subject.slug, self.topic.slug
            ])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Understand fluid balance.")
        self.assertContains(response, "Explain fluid balance")

    def test_unpublished_topic_returns_404(self):
        response = self.client.get(
            reverse("curriculum:topic_detail", args=[
                self.track.slug, self.subject.slug, self.draft.slug
            ])
        )
        self.assertEqual(response.status_code, 404)
