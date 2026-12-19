from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from accounts.models import Cohort, User
from curriculum.models import Track, Subject, Topic, TopicDiscussionPost
from review.views import REVIEWER_GROUP_NAME


class TopicDiscussionWorkflowTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="Pilot cohort", is_active=True)
        self.member = User.objects.create_user(username="discussion-member", password="safe-test-password", cohort=self.cohort)
        self.reviewer = User.objects.create_user(username="discussion-reviewer", password="safe-test-password")
        group, _ = Group.objects.get_or_create(name=REVIEWER_GROUP_NAME)
        self.reviewer.groups.add(group)
        track = Track.objects.create(name="Class", slug="class")
        subject = Subject.objects.create(track=track, name="Nursing", slug="nursing")
        self.topic = Topic.objects.create(subject=subject, title="Fluid balance", slug="fluid", is_published=True)
        self.url = reverse("curriculum:topic_discussion", args=["class", "nursing", "fluid"])

    def test_new_question_is_private_pending_review_until_approved(self):
        self.client.force_login(self.member)
        response = self.client.post(self.url, {"title": "Can someone explain?", "body": "My question"})
        self.assertRedirects(response, self.url)
        post = TopicDiscussionPost.objects.get()
        self.assertEqual(post.status, TopicDiscussionPost.Status.REVIEW)
        self.assertNotContains(self.client.get(self.url), "Can someone explain?")
        self.client.force_login(self.reviewer)
        self.client.post(reverse("review:submission_action", args=["discussion", post.pk, "approve"]))
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.PUBLISHED)
        self.client.force_login(self.member)
        self.assertContains(self.client.get(self.url), "Can someone explain?")

    def test_reply_requires_published_parent_and_is_pending(self):
        parent = TopicDiscussionPost.objects.create(topic=self.topic, submitted_by=self.reviewer, title="Question", body="Question body", status=TopicDiscussionPost.Status.PUBLISHED)
        self.client.force_login(self.member)
        self.client.post(self.url, {"parent_id": parent.pk, "body": "My reply"})
        reply = TopicDiscussionPost.objects.get(parent=parent)
        self.assertEqual(reply.status, TopicDiscussionPost.Status.REVIEW)

    def test_member_can_report_published_post_to_hide_pending_review(self):
        post = TopicDiscussionPost.objects.create(topic=self.topic, submitted_by=self.reviewer, title="Published question", body="Post", status=TopicDiscussionPost.Status.PUBLISHED)
        self.client.force_login(self.member)
        self.client.post(reverse("curriculum:report_discussion_post", args=[post.pk]))
        post.refresh_from_db()
        self.assertEqual(post.status, TopicDiscussionPost.Status.REVIEW)
        self.assertNotContains(self.client.get(self.url), "Published question")
