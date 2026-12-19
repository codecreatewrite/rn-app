from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.models import Cohort, User
from curriculum.models import Track, Subject, Topic, TopicDiscussionPost
from review.views import REVIEWER_GROUP_NAME


class TopicDiscussionWorkflowTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="Pilot cohort", is_active=True)
        self.member = User.objects.create_user(
            username="discussion-member",
            password="safe-test-password",
            cohort=self.cohort,
        )
        self.reviewer = User.objects.create_user(
            username="discussion-reviewer",
            password="safe-test-password",
        )
        group, _ = Group.objects.get_or_create(name=REVIEWER_GROUP_NAME)
        self.reviewer.groups.add(group)
        track = Track.objects.create(name="Class", slug="class")
        subject = Subject.objects.create(track=track, name="Nursing", slug="nursing")
        self.topic = Topic.objects.create(
            subject=subject,
            title="Fluid balance",
            slug="fluid",
            is_published=True,
        )
        self.url = reverse(
            "curriculum:topic_discussion",
            args=["class", "nursing", "fluid"],
        )

    def test_discussion_direct_url_honors_inactive_subject_and_track(self):
        self.client.force_login(self.member)
        self.topic.subject.is_active = False
        self.topic.subject.save(update_fields=["is_active"])
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.topic.subject.is_active = True
        self.topic.subject.save(update_fields=["is_active"])
        self.topic.subject.track.is_active = False
        self.topic.subject.track.save(update_fields=["is_active"])
        self.assertEqual(self.client.get(self.url).status_code, 404)

    def test_published_member_discussion_content_is_html_escaped(self):
        post = TopicDiscussionPost.objects.create(
            topic=self.topic, submitted_by=self.member,
            title="<img src=x onerror=alert(1)>",
            body="<script>alert(1)</script>",
            status=TopicDiscussionPost.Status.PUBLISHED,
        )
        self.client.force_login(self.member)
        response = self.client.get(self.url)
        self.assertContains(response, "&lt;img src=x onerror=alert(1)&gt;")
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertNotContains(response, "<script>alert(1)</script>")

    def test_new_question_is_private_pending_review_until_approved(self):
        self.client.force_login(self.member)
        response = self.client.post(
            self.url,
            {"title": "Can someone explain?", "body": "My question"},
        )
        self.assertRedirects(response, self.url)
        post = TopicDiscussionPost.objects.get()
        self.assertEqual(post.status, TopicDiscussionPost.Status.REVIEW)
        self.assertNotContains(self.client.get(self.url), "Can someone explain?")

        self.client.force_login(self.reviewer)
        response = self.client.post(
            reverse("review:submission_action", args=["discussion", post.pk, "approve"])
        )
        self.assertEqual(response.status_code, 302)
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.PUBLISHED)
        self.assertEqual(post.reviewed_by, self.reviewer)
        self.assertIsNotNone(post.reviewed_at)

        self.client.force_login(self.member)
        self.assertContains(self.client.get(self.url), "Can someone explain?")

    def test_reply_requires_published_parent_and_is_pending(self):
        parent = TopicDiscussionPost.objects.create(
            topic=self.topic,
            submitted_by=self.reviewer,
            title="Question",
            body="Question body",
            status=TopicDiscussionPost.Status.PUBLISHED,
        )
        self.client.force_login(self.member)
        self.client.post(self.url, {"parent_id": parent.pk, "body": "My reply"})
        reply = TopicDiscussionPost.objects.get(parent=parent)
        self.assertEqual(reply.status, TopicDiscussionPost.Status.REVIEW)

    def test_replies_are_grouped_to_their_parent_and_empty_state_is_per_thread(self):
        first = TopicDiscussionPost.objects.create(
            topic=self.topic, submitted_by=self.reviewer, title="First question",
            body="First body", status=TopicDiscussionPost.Status.PUBLISHED,
        )
        second = TopicDiscussionPost.objects.create(
            topic=self.topic, submitted_by=self.reviewer, title="Second question",
            body="Second body", status=TopicDiscussionPost.Status.PUBLISHED,
        )
        TopicDiscussionPost.objects.create(
            topic=self.topic, parent=first, submitted_by=self.member, title="",
            body="Reply to first", status=TopicDiscussionPost.Status.PUBLISHED,
        )
        self.client.force_login(self.member)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        posts = {post.pk: post for post in response.context["posts"]}
        self.assertEqual([reply.body for reply in posts[first.pk].visible_replies], ["Reply to first"])
        self.assertEqual(posts[second.pk].visible_replies, [])
        self.assertContains(response, "No published replies yet.")

    def test_pending_parent_cannot_receive_replies(self):
        parent = TopicDiscussionPost.objects.create(
            topic=self.topic,
            submitted_by=self.reviewer,
            title="Unreviewed question",
            body="Question body",
            status=TopicDiscussionPost.Status.REVIEW,
        )
        self.client.force_login(self.member)
        response = self.client.post(
            self.url,
            {"parent_id": parent.pk, "body": "Attempted reply"},
        )
        self.assertEqual(response.status_code, 404)
        self.assertFalse(TopicDiscussionPost.objects.filter(body="Attempted reply").exists())

    def test_member_can_report_published_post_to_hide_pending_review(self):
        post = TopicDiscussionPost.objects.create(
            topic=self.topic,
            submitted_by=self.reviewer,
            title="Published question",
            body="Post",
            status=TopicDiscussionPost.Status.PUBLISHED,
            reviewed_by=self.reviewer,
        )
        self.client.force_login(self.member)
        response = self.client.post(
            reverse("curriculum:report_discussion_post", args=[post.pk])
        )
        self.assertEqual(response.status_code, 302)
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.REVIEW)
        self.assertIsNone(post.reviewed_by)
        self.assertIsNone(post.reviewed_at)
        self.assertNotContains(self.client.get(self.url), "Published question")

    def test_report_endpoint_rejects_get_requests(self):
        post = TopicDiscussionPost.objects.create(
            topic=self.topic,
            submitted_by=self.reviewer,
            title="Published question",
            body="Post",
            status=TopicDiscussionPost.Status.PUBLISHED,
        )
        self.client.force_login(self.member)
        response = self.client.get(
            reverse("curriculum:report_discussion_post", args=[post.pk])
        )
        self.assertEqual(response.status_code, 405)
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.PUBLISHED)

    def test_ineligible_account_cannot_report_class_discussion(self):
        ineligible = User.objects.create_user(
            username="not-in-cohort",
            password="safe-test-password",
        )
        post = TopicDiscussionPost.objects.create(
            topic=self.topic,
            submitted_by=self.reviewer,
            title="Published question",
            body="Post",
            status=TopicDiscussionPost.Status.PUBLISHED,
        )
        self.client.force_login(ineligible)
        response = self.client.post(
            reverse("curriculum:report_discussion_post", args=[post.pk])
        )
        self.assertRedirects(response, reverse("accounts:eligibility_required"))
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.PUBLISHED)
