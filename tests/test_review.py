from django.contrib.auth.models import Group
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from accounts.models import User, Cohort
from curriculum.models import ResourceProvenance, Track, Subject, Topic, StudyResource, TopicDiscussionPost
from questions.models import Question
from review.views import REVIEWER_GROUP_NAME


class SubmissionReviewTests(TestCase):
    def setUp(self):
        track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        subject = Subject.objects.create(track=track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.question = Question.objects.create(
            topic=self.topic, prompt="Review question?", options=["A", "B"],
            correct_option=1, explanation="Because B", status=Question.Status.REVIEW,
        )
        self.resource = StudyResource.objects.create(
            topic=self.topic, title="Review guide", description="A guide",
            resource_url="https://example.com/guide", status=StudyResource.Status.REVIEW,
        )
        self.provenance = ResourceProvenance.objects.create(
            resource=self.resource, author_or_organisation="Teaching team",
            source_access_notes="Source link and access details",
            rights_status=ResourceProvenance.RightsStatus.LINK_ONLY,
            rights_notes="Review the source page; no copied file is distributed.",
        )
        self.dashboard = reverse("review:dashboard")
        self.cohort = Cohort.objects.create(name="Review test cohort", is_active=True)
        self.learner = User.objects.create_user(username="learner", password="safe-test-pass-123", cohort=self.cohort)
        self.question.submitted_by = self.learner
        self.question.save(update_fields=["submitted_by"])
        self.resource.submitted_by = self.learner
        self.resource.save(update_fields=["submitted_by"])
        self.staff = User.objects.create_user(username="staff-member", password="safe-test-pass-123", is_staff=True)
        self.reviewer = User.objects.create_user(username="reviewer", password="safe-test-pass-123")
        reviewer_group, _ = Group.objects.get_or_create(name=REVIEWER_GROUP_NAME)
        self.reviewer.groups.add(reviewer_group)

    def test_dashboard_requires_login_and_reviewer_role(self):
        self.assertEqual(self.client.get(self.dashboard).status_code, 302)
        self.client.login(username="learner", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 403)
        self.client.logout()
        self.client.login(username="staff-member", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 403)

    def test_group_reviewer_can_review_without_staff_or_admin_access(self):
        self.assertFalse(self.reviewer.is_staff)
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 200)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 302)

    def test_superuser_can_review(self):
        User.objects.create_superuser(username="site-admin", password="safe-test-pass-123")
        self.client.login(username="site-admin", password="safe-test-pass-123")
        self.assertEqual(self.client.get(self.dashboard).status_code, 200)

    def test_reviewer_approves_question_and_resource(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.client.post(reverse("review:submission_action", args=["question", self.question.pk, "approve"]))
        self.client.post(reverse("review:submission_action", args=["resource", self.resource.pk, "approve"]))
        self.question.refresh_from_db()
        self.resource.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
        self.assertEqual(self.resource.status, StudyResource.Status.PUBLISHED)
        self.provenance.refresh_from_db()
        self.assertTrue(self.provenance.rights_checked)
        self.assertEqual(self.provenance.reviewed_by, self.reviewer)
        self.assertIsNotNone(self.provenance.reviewed_at)

    def test_rejected_question_remains_unpublished(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.client.post(reverse("review:submission_action", args=["question", self.question.pk, "reject"]))
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.REJECTED)
        self.assertFalse(Question.objects.filter(pk=self.question.pk, status=Question.Status.PUBLISHED).exists())

    def test_review_actions_are_post_only(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        url = reverse("review:submission_action", args=["question", self.question.pk, "approve"])
        self.assertEqual(self.client.get(url).status_code, 405)

    def test_resource_with_unknown_rights_cannot_be_published(self):
        self.provenance.rights_status = ResourceProvenance.RightsStatus.UNKNOWN
        self.provenance.save(update_fields=["rights_status"])
        self.client.login(username="reviewer", password="safe-test-pass-123")
        response = self.client.post(reverse("review:submission_action", args=["resource", self.resource.pk, "approve"]))
        self.assertRedirects(response, self.dashboard)
        self.resource.refresh_from_db()
        self.provenance.refresh_from_db()
        self.assertEqual(self.resource.status, StudyResource.Status.REVIEW)
        self.assertFalse(self.provenance.rights_checked)
        # The blocked publish leaves the item pending; the reviewer queue displays its rights status for follow-up.\n        self.assertContains(self.client.get(self.dashboard), "Not yet established")

    def test_resource_without_provenance_cannot_be_published(self):
        legacy = StudyResource.objects.create(
            topic=self.topic, title="Legacy resource", description="No source record",
            resource_url="https://example.com/legacy", status=StudyResource.Status.REVIEW,
        )
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.client.post(reverse("review:submission_action", args=["resource", legacy.pk, "approve"]))
        legacy.refresh_from_db()
        self.assertEqual(legacy.status, StudyResource.Status.REVIEW)

    def test_reviewer_requests_question_correction_with_audit_and_private_feedback(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        url = reverse("review:submission_action", args=["question", self.question.pk, "correction"])
        response = self.client.post(url, {"review_note": "Please add a reliable source and clarify the stem."})
        self.assertRedirects(response, self.dashboard)
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.CORRECTION)
        self.assertEqual(self.question.review_note, "Please add a reliable source and clarify the stem.")
        self.assertEqual(self.question.reviewed_by, self.reviewer)
        self.assertIsNotNone(self.question.reviewed_at)
        from review.models import ContentReviewDecision
        decision = ContentReviewDecision.objects.get(object_id=self.question.pk)
        self.assertEqual(decision.decision, ContentReviewDecision.Decision.NEEDS_CORRECTION)
        self.assertEqual(decision.reviewer, self.reviewer)
        self.client.logout()
        self.client.login(username="learner", password="safe-test-pass-123")
        mine = self.client.get(reverse("questions:my_submissions"))
        self.assertContains(mine, "Revision requested")
        self.assertContains(mine, "Please add a reliable source and clarify the stem.")


    def test_correction_requires_a_note_and_does_not_publish(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.client.post(reverse("review:submission_action", args=["resource", self.resource.pk, "correction"]), {"review_note": ""})
        self.resource.refresh_from_db()
        self.assertEqual(self.resource.status, StudyResource.Status.REVIEW)
        self.assertFalse(self.resource.review_note)

    def test_reviewer_requests_resource_correction_and_keeps_it_unpublished(self):
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.client.post(reverse("review:submission_action", args=["resource", self.resource.pk, "correction"]), {"review_note": "Please clarify licence/access restrictions."})
        self.resource.refresh_from_db()
        self.assertEqual(self.resource.status, StudyResource.Status.CORRECTION)
        self.assertEqual(self.resource.review_note, "Please clarify licence/access restrictions.")
        self.assertFalse(StudyResource.objects.filter(pk=self.resource.pk, status=StudyResource.Status.PUBLISHED).exists())
        self.client.logout()
        self.client.login(username="learner", password="safe-test-pass-123")
        self.assertContains(self.client.get(reverse("curriculum:my_resources")), "Please clarify licence/access restrictions.")

    def test_discussion_correction_feedback_is_private_and_audited(self):
        post = TopicDiscussionPost.objects.create(topic=self.topic, submitted_by=self.learner, title="My question", body="Question body", status=TopicDiscussionPost.Status.REVIEW)
        self.client.login(username="reviewer", password="safe-test-pass-123")
        self.client.post(reverse("review:submission_action", args=["discussion", post.pk, "correction"]), {"review_note": "Please add context and a source reference."})
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.CORRECTION)
        self.assertEqual(post.review_note, "Please add context and a source reference.")
        self.assertEqual(post.reviewed_by, self.reviewer)
        self.assertIsNotNone(post.reviewed_at)
        self.client.logout()
        self.client.login(username="learner", password="safe-test-pass-123")
        self.assertContains(self.client.get(reverse("curriculum:my_discussions")), "Please add context and a source reference.")

    def test_contributor_can_revise_correction_requested_question(self):
        self.question.status = Question.Status.CORRECTION
        self.question.review_note = "Please improve explanation."
        self.question.reviewed_by = self.reviewer
        self.question.reviewed_at = timezone.now()
        self.question.save()
        self.client.login(username="learner", password="safe-test-pass-123")
        revise_url = reverse("questions:revise_question", args=[self.question.pk])
        self.assertEqual(self.client.get(revise_url).status_code, 200)
        response = self.client.post(revise_url, {
            "topic": self.topic.pk, "prompt": "Revised question prompt?",
            "options_text": "Option A\nOption B", "correct_answer_number": "2",
            "explanation": "Improved explanation.", "source_title": "Source update",
            "source_url": "https://example.com/source",
            "origin": Question.Origin.STUDENT_SUBMITTED,
            "origin_details": "Revised student-created study item",
            "exam_year": "", "exam_session": "", "source_page": "",
        })
        self.assertRedirects(response, reverse("questions:my_submissions"))
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.REVIEW)
        self.assertEqual(self.question.prompt, "Revised question prompt?")
        self.assertEqual(self.question.review_note, "Please improve explanation.")
        self.assertEqual(self.question.submitted_by, self.learner)
        self.assertIsNone(self.question.reviewed_by)
        self.assertIsNone(self.question.reviewed_at)

    def test_contributor_can_revise_resource_and_rights_after_correction(self):
        self.resource.status = StudyResource.Status.CORRECTION
        self.resource.review_note = "Please add a fuller rights note."
        self.resource.reviewed_by = self.reviewer
        self.resource.reviewed_at = timezone.now()
        self.resource.save()
        self.provenance.rights_checked = True
        self.provenance.reviewed_by = self.reviewer
        self.provenance.reviewed_at = timezone.now()
        self.provenance.save()
        self.client.login(username="learner", password="safe-test-pass-123")
        revise_url = reverse("curriculum:revise_resource", args=[self.resource.pk])
        self.assertEqual(self.client.get(revise_url).status_code, 200)
        response = self.client.post(revise_url, {
            "topic": self.topic.pk, "title": "Revised resource", "resource_type": "notes",
            "description": "Updated description", "resource_url": "https://example.com/updated",
            "author_or_organisation": "Updated publisher", "edition": "2nd",
            "publication_date": "2026", "source_access_notes": "New access context",
            "rights_status": "link_only", "rights_notes": "Link to source only, no copying.",
        })
        self.assertRedirects(response, reverse("curriculum:my_resources"))
        self.resource.refresh_from_db()
        self.provenance.refresh_from_db()
        self.assertEqual(self.resource.status, StudyResource.Status.REVIEW)
        self.assertEqual(self.resource.title, "Revised resource")
        self.assertEqual(self.resource.review_note, "Please add a fuller rights note.")
        self.assertEqual(self.provenance.author_or_organisation, "Updated publisher")
        self.assertFalse(self.provenance.rights_checked)
        self.assertIsNone(self.resource.reviewed_by)
        self.assertIsNone(self.resource.reviewed_at)
        self.assertIsNone(self.provenance.reviewed_by)
        self.assertIsNone(self.provenance.reviewed_at)

    def test_contributor_can_revise_discussion_after_correction(self):
        post = TopicDiscussionPost.objects.create(topic=self.topic, submitted_by=self.learner, title="Original title", body="Original body", status=TopicDiscussionPost.Status.CORRECTION, review_note="Please clarify your source.", reviewed_by=self.reviewer, reviewed_at=timezone.now())
        self.client.login(username="learner", password="safe-test-pass-123")
        revise_url = reverse("curriculum:revise_discussion", args=[post.pk])
        self.assertEqual(self.client.get(revise_url).status_code, 200)
        response = self.client.post(revise_url, {"title": "Revised title", "body": "Revised body with source context."})
        self.assertRedirects(response, reverse("curriculum:my_discussions"))
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.REVIEW)
        self.assertEqual(post.title, "Revised title")
        self.assertEqual(post.body, "Revised body with source context.")
        self.assertEqual(post.review_note, "Please clarify your source.")
        self.assertIsNone(post.reviewed_by)
        self.assertIsNone(post.reviewed_at)

    def test_contributor_dashboard_data_is_private_to_owner(self):
        other = User.objects.create_user(username="another-learner", password="safe-test-pass-123", cohort=self.cohort)
        other_question = Question.objects.create(
            topic=self.topic, submitted_by=other, prompt="Other learner private question",
            options=["A", "B"], correct_option=0, explanation="Private rationale",
            status=Question.Status.CORRECTION, review_note="Private feedback for other learner",
        )
        other_resource = StudyResource.objects.create(
            topic=self.topic, submitted_by=other, title="Other learner private resource",
            description="Private resource", resource_url="https://example.com/private",
            status=StudyResource.Status.CORRECTION, review_note="Private rights feedback",
        )
        TopicDiscussionPost.objects.create(
            topic=self.topic, submitted_by=other, title="Other learner private discussion",
            body="Private discussion text", status=TopicDiscussionPost.Status.CORRECTION,
            review_note="Private discussion feedback",
        )
        self.client.login(username="learner", password="safe-test-pass-123")
        question_page = self.client.get(reverse("questions:my_submissions"))
        resource_page = self.client.get(reverse("curriculum:my_resources"))
        discussion_page = self.client.get(reverse("curriculum:my_discussions"))
        self.assertNotContains(question_page, "Other learner private question")
        self.assertNotContains(question_page, "Private feedback for other learner")
        self.assertNotContains(resource_page, "Other learner private resource")
        self.assertNotContains(resource_page, "Private rights feedback")
        self.assertNotContains(discussion_page, "Other learner private discussion")
        self.assertNotContains(discussion_page, "Private discussion feedback")
        self.assertEqual(self.client.get(reverse("questions:revise_question", args=[other_question.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("curriculum:revise_resource", args=[other_resource.pk])).status_code, 404)
        other_post = TopicDiscussionPost.objects.get(submitted_by=other)
        self.assertEqual(self.client.get(reverse("curriculum:revise_discussion", args=[other_post.pk])).status_code, 404)


    def test_second_reviewer_action_cannot_overwrite_terminal_decision_or_add_audit(self):
        from review.models import ContentReviewDecision

        self.client.login(username="reviewer", password="safe-test-pass-123")
        approve_url = reverse("review:submission_action", args=["question", self.question.pk, "approve"])
        reject_url = reverse("review:submission_action", args=["question", self.question.pk, "reject"])
        first = self.client.post(approve_url)
        self.assertRedirects(first, self.dashboard)
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
        self.assertEqual(ContentReviewDecision.objects.filter(object_id=self.question.pk).count(), 1)

        # Once approved, the item is no longer in the pending review queue.
        # A later stale/duplicate form post must not silently reverse it.
        second = self.client.post(reject_url)
        self.assertEqual(second.status_code, 404)
        self.question.refresh_from_db()
        self.assertEqual(self.question.status, Question.Status.PUBLISHED)
        self.assertEqual(ContentReviewDecision.objects.filter(object_id=self.question.pk).count(), 1)
