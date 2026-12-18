from django.test import TestCase
from curriculum.models import Track,Subject,Topic
class CurriculumModelTests(TestCase):
    def test_topic_relationship_and_default_unpublished(self):
        track=Track.objects.create(name="RN Prep",slug="rn-prep")
        subject=Subject.objects.create(track=track,name="Adult Nursing",slug="adult-nursing")
        topic=Topic.objects.create(subject=subject,title="Fluid balance",slug="fluid-balance")
        self.assertEqual(topic.subject.track,track)
        self.assertFalse(topic.is_published)
