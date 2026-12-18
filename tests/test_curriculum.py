from django.test import TestCase
from curriculum.models import Track, Subject, Topic

class CurriculumModelTests(TestCase):
    def test_topic_belongs_to_subject_and_track(self):
        track=Track.objects.create(name="RN Prep",slug="rn-prep")
        subject=Subject.objects.create(track=track,name="Adult Nursing",slug="adult-nursing")
        topic=Topic.objects.create(subject=subject,title="Fluid balance",slug="fluid-balance")
        self.assertEqual(topic.subject.track,track)
        self.assertFalse(topic.is_published)

    def test_slug_unique_within_subject(self):
        track=Track.objects.create(name="Class",slug="class")
        subject=Subject.objects.create(track=track,name="Nursing",slug="nursing")
        Topic.objects.create(subject=subject,title="Vitals",slug="vitals")
        with self.assertRaises(Exception):
            Topic.objects.create(subject=subject,title="Vital signs",slug="vitals")
