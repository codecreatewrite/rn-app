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
