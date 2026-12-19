from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from django.urls import reverse

from accounts.models import Cohort
from curriculum.models import ResourceProvenance, StudyResource, Topic, Track, Subject, TopicDiscussionPost
from questions.models import Question
from review.models import ContentReviewDecision
from review.views import REVIEWER_GROUP_NAME


class ReviewerPermissionAndWorkflowTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.member = get_user_model().objects.create_user(
            username="learner", password="learner-password", cohort=self.cohort,
        )
        self.reviewer = get_user_model().objects.create_user(
            username="content-reviewer", password="reviewer-password", cohort=self.cohort,
        )
        reviewer_group, _ = Group.objects.get_or_create(name=REVIEWER_GROUP_NAME)
        self.reviewer.groups.add(reviewer_group)
        self.track = Track.objects.create(name="Class learning", slug="class-learning")
        self.subject = Subject.objects.create(track=self.track, name="Fundamentals", slug="fundamentals")
        self.topic = Topic.objects.create(
            subject=self.subject, title="Fluid balance", slug="fluid-balance", is_published=True,
        )
        self.question = Question.objects.create(
            topic=self.topic, submitted_by=self.member, prompt="Review question",
            options=["A", "B"], correct_option=0, explanation="A is correct.",
            status=Question.Status.REVIEW,
        )

    def decision_record(self, item):
        return ContentReviewDecision.objects.get(
            content_type=ContentType.objects.get_for_model(item),
            object_id=item.pk,
        )

    def action_url(self, item_type, item_id, decision="approve"):
        return reverse("review:submission_action", kwargs={
            "item_type": item_type, "item_id": item_id, "decision": decision,
        })

    def test_learner_cannot_open_review_queue_or_publish_content(self):
        self.client.force_login(self.member)
        self.assertEqual(self.client.get(reverse("review:dashboard")).status_code, 403)
        response = self.client.post(self.action_url("question", self.question.pk))
        self.assertEqual(response.status_code, 403)
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.REVIEW)

    def test_assigned_reviewer_can_review_without_staff_or_admin_privileges(self):
        self.client.force_login(self.reviewer)
        self.assertFalse(self.reviewer.is_staff)
        self.assertFalse(self.reviewer.is_superuser)
        self.assertEqual(self.client.get(reverse("review:dashboard")).status_code, 200)
        admin_response = self.client.get("/admin/")
        self.assertNotEqual(admin_response.status_code, 200)

    def test_reviewer_cannot_manage_curriculum_or_users_in_django_admin(self):
        self.client.force_login(self.reviewer)
        for url in ("/admin/curriculum/track/", "/admin/curriculum/topic/", "/admin/accounts/user/", "/admin/accounts/cohort/"):
            response = self.client.get(url)
            self.assertNotEqual(response.status_code, 200, msg=f"Reviewer unexpectedly accessed {url}")

    def test_superuser_can_open_owner_managed_admin_sections(self):
        owner = get_user_model().objects.create_superuser(
            username="rn-owner", email="owner@example.org", password="owner-password",
        )
        self.client.force_login(owner)
        for url in ("/admin/curriculum/track/", "/admin/curriculum/topic/", "/admin/accounts/user/", "/admin/accounts/cohort/"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 200, msg=f"Owner cannot access {url}")

    def test_reviewer_queue_renders_review_context_and_separate_decision_forms(self):
        self.client.force_login(self.reviewer)
        response = self.client.get(reverse("review:dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Academic moderation")
        self.assertContains(response, "Questions awaiting review")
        self.assertContains(response, "Resources awaiting review")
        self.assertContains(response, "Topic discussion awaiting review")
        self.assertContains(response, "Approve and publish")
        self.assertContains(response, "Request correction")
        self.assertContains(response, "Reject submission")
        self.assertNotContains(response, 'style="display:inline"')

    def test_reviewer_approval_records_decision_actor_timestamp_and_note(self):
        self.client.force_login(self.reviewer)
        response = self.client.post(self.action_url("question", self.question.pk), {
            "review_note": "Verified against the approved class source.",
        })
        self.assertRedirects(response, reverse("review:dashboard"))
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
        audit = self.decision_record(self.question)
        self.assertEqual(audit.reviewer, self.reviewer)
        self.assertEqual(audit.decision, ContentReviewDecision.Decision.APPROVED)
        self.assertEqual(audit.review_note, "Verified against the approved class source.")
        self.assertIsNotNone(audit.created_at)

    def test_reviewer_approval_publishes_discussion_and_records_audit(self):
        post = TopicDiscussionPost.objects.create(
            topic=self.topic, submitted_by=self.member, title="Student question",
            body="Can someone explain fluid balance?", status=TopicDiscussionPost.Status.REVIEW,
        )
        self.client.force_login(self.reviewer)
        response = self.client.post(self.action_url("discussion", post.pk), {
            "review_note": "Clarified and appropriate for class discussion.",
        })
        self.assertRedirects(response, reverse("review:dashboard"))
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.PUBLISHED)
        self.assertEqual(post.reviewed_by, self.reviewer)
        self.assertIsNotNone(post.reviewed_at)
        self.assertEqual(post.review_note, "Clarified and appropriate for class discussion.")
        audit = self.decision_record(post)
        self.assertEqual(audit.reviewer, self.reviewer)
        self.assertEqual(audit.review_note, post.review_note)

    def test_reviewer_cannot_decide_own_question_or_resource_submission(self):
        own_question = Question.objects.create(
            topic=self.topic, submitted_by=self.reviewer, prompt="Reviewer authored question",
            options=["A", "B"], correct_option=0, explanation="A is correct.",
            status=Question.Status.REVIEW,
        )
        own_resource = StudyResource.objects.create(
            topic=self.topic, submitted_by=self.reviewer, title="Reviewer resource",
            description="Self-submitted resource", resource_url="https://example.org/self",
            status=StudyResource.Status.REVIEW,
        )
        own_discussion = TopicDiscussionPost.objects.create(
            topic=self.topic, submitted_by=self.reviewer, title="Reviewer discussion",
            body="Self-submitted discussion", status=TopicDiscussionPost.Status.REVIEW,
        )
        ResourceProvenance.objects.create(
            resource=own_resource, source_access_notes="Publisher link",
            rights_status=ResourceProvenance.RightsStatus.LINK_ONLY,
        )
        self.client.force_login(self.reviewer)
        for item_type, item_id in (("question", own_question.pk), ("resource", own_resource.pk), ("discussion", own_discussion.pk)):
            response = self.client.post(self.action_url(item_type, item_id, "approve"))
            self.assertRedirects(response, reverse("review:dashboard"))
        own_question.refresh_from_db()
        own_resource.refresh_from_db()
        own_discussion.refresh_from_db()
        self.assertEqual(own_question.status, Question.Status.REVIEW)
        self.assertEqual(own_resource.status, StudyResource.Status.REVIEW)
        self.assertEqual(own_discussion.status, TopicDiscussionPost.Status.REVIEW)
        self.assertFalse(ContentReviewDecision.objects.filter(object_id=own_question.pk).exists())
        self.assertFalse(ContentReviewDecision.objects.filter(object_id=own_resource.pk).exists())
        self.assertFalse(ContentReviewDecision.objects.filter(object_id=own_discussion.pk).exists())

    def test_resource_approval_blocks_missing_or_unclear_rights(self):
        resource = StudyResource.objects.create(
            topic=self.topic, submitted_by=self.member, title="Unclear rights",
            description="Resource awaiting rights check", resource_url="https://example.org/resource",
            status=StudyResource.Status.REVIEW,
        )
        ResourceProvenance.objects.create(
            resource=resource, source_access_notes="Shared by a classmate",
            rights_status=ResourceProvenance.RightsStatus.UNKNOWN,
        )
        self.client.force_login(self.reviewer)
        self.client.post(self.action_url("resource", resource.pk))
        resource.refresh_from_db()
        self.assertEqual(resource.status, StudyResource.Status.REVIEW)
        self.assertFalse(ContentReviewDecision.objects.filter(
            content_type=ContentType.objects.get_for_model(resource), object_id=resource.pk,
        ).exists())

    def test_resource_approval_records_rights_review_and_decision_note(self):
        resource = StudyResource.objects.create(
            topic=self.topic, submitted_by=self.member, title="Link-only resource",
            description="External resource", resource_url="https://example.org/resource",
            status=StudyResource.Status.REVIEW,
        )
        provenance = ResourceProvenance.objects.create(
            resource=resource, source_access_notes="Publisher page; share the public link only",
            rights_status=ResourceProvenance.RightsStatus.LINK_ONLY,
        )
        self.client.force_login(self.reviewer)
        response = self.client.post(self.action_url("resource", resource.pk), {
            "review_note": "Publisher link checked; do not copy or upload.",
        })
        self.assertRedirects(response, reverse("review:dashboard"))
        resource.refresh_from_db()
        provenance.refresh_from_db()
        self.assertEqual(resource.status, StudyResource.Status.PUBLISHED)
        self.assertTrue(provenance.rights_checked)
        self.assertEqual(provenance.reviewed_by, self.reviewer)
        self.assertIsNotNone(provenance.reviewed_at)
        audit = self.decision_record(resource)
        self.assertEqual(audit.reviewer, self.reviewer)
        self.assertEqual(audit.review_note, "Publisher link checked; do not copy or upload.")

    def test_suspended_reviewer_with_existing_session_is_logged_out_and_denied(self):
        self.client.force_login(self.reviewer)
        self.reviewer.is_active = False
        self.reviewer.save(update_fields=["is_active"])

        response = self.client.get(reverse("review:dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next=/review/")
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.REVIEW)

    def test_review_decision_endpoint_rejects_get_requests(self):
        self.client.force_login(self.reviewer)
        response = self.client.get(self.action_url("question", self.question.pk))
        self.assertEqual(response.status_code, 405)
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.REVIEW)
        self.assertFalse(ContentReviewDecision.objects.filter(
            content_type=ContentType.objects.get_for_model(self.question),
            object_id=self.question.pk,
        ).exists())
