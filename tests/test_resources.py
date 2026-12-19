from django.test import TestCase
from django.urls import reverse

from accounts.models import User, Cohort
from curriculum.models import ResourceProvenance, Subject, Topic, Track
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
            "author_or_organisation": "RN Collective study group",
            "edition": "Class revision v1",
            "publication_date": "2026",
            "source_access_notes": "Shared web link; no file copy attached.",
            "rights_status": ResourceProvenance.RightsStatus.LINK_ONLY,
            "rights_notes": "Link-only; original material remains at its source.",
        })
        self.assertRedirects(response, self.list_url)
        resource = StudyResource.objects.get(title="Fluid balance revision slides")
        self.assertEqual(resource.submitted_by, self.user)
        self.assertEqual(resource.status, StudyResource.Status.REVIEW)
        provenance = resource.provenance
        self.assertEqual(provenance.author_or_organisation, "RN Collective study group")
        self.assertEqual(provenance.rights_status, ResourceProvenance.RightsStatus.LINK_ONLY)
        self.assertFalse(provenance.rights_checked)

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
        approved = StudyResource.objects.create(
            topic=self.topic, title="Approved study guide", description="Reviewed resource",
            resource_url="https://example.com/approved", status=StudyResource.Status.PUBLISHED,
        )
        ResourceProvenance.objects.create(
            resource=approved, author_or_organisation="Teaching team",
            source_access_notes="Class-approved link", rights_status=ResourceProvenance.RightsStatus.LINK_ONLY,
            rights_notes="Use original hosted material; do not redistribute.",
            rights_checked=True,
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
        self.assertContains(response, "Class-approved link")
        self.assertContains(response, "Use original hosted material; do not redistribute.")
        self.assertContains(response, "Share link only")
        self.assertNotContains(response, "Unreviewed resource")

    def test_study_library_shows_source_and_rights_for_published_resources(self):
        resource = StudyResource.objects.create(
            topic=self.topic, title="Approved library reference", description="Reviewed reading",
            resource_url="https://example.com/reference", status=StudyResource.Status.PUBLISHED,
        )
        ResourceProvenance.objects.create(
            resource=resource, author_or_organisation="Nursing Education Press",
            edition="3rd edition", publication_date="2025",
            source_access_notes="Publisher's public preview link.",
            rights_status=ResourceProvenance.RightsStatus.LINK_ONLY,
            rights_notes="Preview only; do not upload or share copied chapters.",
            rights_checked=True,
        )
        response = self.client.get(reverse("curriculum:study_library"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Approved library reference")
        self.assertContains(response, "Nursing Education Press")
        self.assertContains(response, "Publisher&#x27;s public preview link.")
        self.assertContains(response, "Preview only; do not upload or share copied chapters.")
        self.assertContains(response, "Share link only")

    def test_submission_requires_source_access_details(self):
        data = {
            "topic": self.topic.pk, "title": "Missing source details", "resource_type": "document",
            "description": "A resource", "resource_url": "https://example.com/resource",
            "rights_status": ResourceProvenance.RightsStatus.UNKNOWN,
        }
        response = self.client.post(self.submit_url, data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(StudyResource.objects.filter(title="Missing source details").exists())
