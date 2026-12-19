from django.test import TestCase
from django.urls import reverse

from accounts.models import User, Cohort
from curriculum.models import Subject, Topic, Track
from curriculum.resources import StudyResource


class StudyResourceContributionTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.user = User.objects.create_user(username="resourcecontributor", password="safe-test-pass-123", cohort=self.cohort)
        self.client.login(username="resourcecontributor", password="safe-test-pass-123")
        track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        subject = Subject.objects.create(track=track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.submit_url = reverse("curriculum:contribute_resource")
        self.list_url = reverse("curriculum:my_resources")

    def test_resource_submission_requires_login(self):
        self.client.logout()
        self.assertEqual(self.client.get(self.submit_url).status_code, 302)

    def test_resource_is_owned_and_held_for_review(self):
        self.client.login(username="resourcecontributor", password="safe-test-pass-123")
        response = self.client.post(self.submit_url, {
            "topic": self.topic.pk, "title": "Fluid balance revision slides",
            "resource_type": StudyResource.ResourceType.DOCUMENT,
            "description": "A concise revision deck for the topic.",
            "resource_url": "https://example.com/fluid-balance-slides",
        })
        self.assertRedirects(response, self.list_url)
        resource = StudyResource.objects.get(title="Fluid balance revision slides")
        self.assertEqual(resource.submitted_by, self.user)
        self.assertEqual(resource.status, StudyResource.Status.REVIEW)

    def test_resource_list_is_private_to_submitter(self):
        other = User.objects.create_user(username="another", password="safe-test-pass-123", cohort=self.cohort)
        StudyResource.objects.create(
            topic=self.topic, submitted_by=other, title="Other person's resource",
            description="Private submission", resource_url="https://example.com/other",
        )
        self.client.login(username="resourcecontributor", password="safe-test-pass-123")
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Other person's resource")

    def test_only_published_resources_appear_on_topic_page(self):
        StudyResource.objects.create(
            topic=self.topic, title="Approved study guide", description="Reviewed resource",
            resource_url="https://example.com/approved", status=StudyResource.Status.PUBLISHED,
        )
        StudyResource.objects.create(
            topic=self.topic, title="Unreviewed resource", description="Waiting for review",
            resource_url="https://example.com/pending", status=StudyResource.Status.REVIEW,
        )
        response = self.client.get(reverse("curriculum:topic_detail", kwargs={
            "track_slug": self.topic.subject.track.slug,
            "subject_slug": self.topic.subject.slug,
            "topic_slug": self.topic.slug,
        }))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Approved study guide")
        self.assertNotContains(response, "Unreviewed resource")
