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
        from accounts.models import Cohort, User
        self.cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.member = User.objects.create_user(username="browse-member", password="safe-test-password", cohort=self.cohort)
        self.client = Client()
        self.client.force_login(self.member)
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
        self.assertContains(response, "Two connected ways to learn")
        self.assertContains(response, "Learning track")

    def test_track_list_omits_inactive_subjects_and_shows_empty_state(self):
        Subject.objects.create(track=self.track, name="Hidden subject", slug="hidden-subject", is_active=False)
        empty_track = Track.objects.create(name="Current class learning", slug="current-class")
        Subject.objects.create(track=empty_track, name="Inactive only", slug="inactive-only", is_active=False)
        response = self.client.get(reverse("curriculum:track_list"))
        self.assertContains(response, "RN Exam Prep")
        self.assertNotContains(response, "Hidden subject")
        self.assertNotContains(response, "Inactive only")
        self.assertContains(response, "Subjects will appear here as the curriculum is prepared and reviewed.")

    def test_subject_page_only_shows_published_topics(self):
        response = self.client.get(
            reverse("curriculum:subject_detail", args=[self.track.slug, self.subject.slug])
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Fluid balance")
        self.assertNotContains(response, "Draft topic")

    def test_logged_in_subject_page_labels_saved_topics_for_removal(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_user(username="topic-saver", password="safe-test-password", cohort=self.cohort)
        user.saved_topics.add(self.topic)
        self.client.login(username="topic-saver", password="safe-test-password")
        response = self.client.get(reverse("curriculum:subject_detail", args=[self.track.slug, self.subject.slug]))
        self.assertContains(response, "Remove saved topic")
        self.assertNotContains(response, ">Save topic</button>")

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

    def test_topic_page_links_to_adjacent_published_topics_only(self):
        previous = Topic.objects.create(subject=self.subject, title="Previous", slug="previous", is_published=True, display_order=1)
        self.topic.display_order = 2
        self.topic.save()
        following = Topic.objects.create(subject=self.subject, title="Next", slug="next", is_published=True, display_order=3)
        response = self.client.get(reverse("curriculum:topic_detail", args=[self.track.slug, self.subject.slug, self.topic.slug]))
        self.assertContains(response, reverse("curriculum:topic_detail", args=[self.track.slug, self.subject.slug, previous.slug]))
        self.assertContains(response, reverse("curriculum:topic_detail", args=[self.track.slug, self.subject.slug, following.slug]))
        self.assertNotContains(response, reverse("curriculum:topic_detail", args=[self.track.slug, self.subject.slug, self.draft.slug]))

    def test_unpublished_topic_returns_404(self):
        response = self.client.get(
            reverse("curriculum:topic_detail", args=[
                self.track.slug, self.subject.slug, self.draft.slug
            ])
        )
        self.assertEqual(response.status_code, 404)


    def test_subject_page_shows_private_practice_progress_for_member(self):
        from django.contrib.auth import get_user_model
        from practice.models import PracticeSession
        user = get_user_model().objects.create_user(username="progress-member", password="safe-test-password", cohort=self.cohort)
        PracticeSession.objects.create(user=user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=3, score=2)
        self.client.login(username="progress-member", password="safe-test-password")
        response = self.client.get(reverse("curriculum:subject_detail", args=[self.track.slug, self.subject.slug]))
        self.assertContains(response, "Practice activity:")
        self.assertContains(response, "1 of 1 published topics have at least one completed practice session.")
        self.assertContains(response, "This is an activity indicator, not a mastery score.")

    def test_subject_page_requires_active_cohort_membership(self):
        self.client.logout()
        response = self.client.get(reverse("curriculum:subject_detail", args=[self.track.slug, self.subject.slug]))
        self.assertRedirects(response, reverse("login") + "?next=" + reverse("curriculum:subject_detail", args=[self.track.slug, self.subject.slug]))


from .models import StudyResource


class StudyLibraryTests(TestCase):
    def setUp(self):
        from accounts.models import Cohort, User
        self.cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        member = User.objects.create_user(username="library-member", password="safe-test-password", cohort=self.cohort)
        self.client.force_login(member)
        self.track = Track.objects.create(name="Exam preparation", slug="exam-prep")
        self.subject = Subject.objects.create(
            track=self.track, name="Medical nursing", slug="medical-nursing"
        )
        self.topic = Topic.objects.create(
            subject=self.subject, title="Fluid balance", slug="fluid-balance",
            summary="Fluid and electrolyte management", is_published=True,
        )
        self.resource = StudyResource.objects.create(
            topic=self.topic, title="Fluid balance revision notes",
            description="A concise review of electrolytes",
            resource_type=StudyResource.ResourceType.NOTES,
            resource_url="https://example.com/fluid-notes",
            status=StudyResource.Status.PUBLISHED,
        )
        self.pending = StudyResource.objects.create(
            topic=self.topic, title="Unreviewed fluid guide",
            description="Pending content",
            resource_type=StudyResource.ResourceType.ARTICLE,
            resource_url="https://example.com/pending",
            status=StudyResource.Status.REVIEW,
        )

    def test_library_shows_published_topics_and_resources_only(self):
        response = self.client.get(reverse("curriculum:study_library"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Fluid balance")
        self.assertContains(response, "Fluid balance revision notes")
        self.assertNotContains(response, "Unreviewed fluid guide")

    def test_search_matches_topic_and_resource_content(self):
        response = self.client.get(reverse("curriculum:study_library"), {"q": "electrolytes"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Fluid balance revision notes")
        self.assertNotContains(response, "Unreviewed fluid guide")

    def test_resource_type_filter(self):
        response = self.client.get(
            reverse("curriculum:study_library"), {"type": StudyResource.ResourceType.NOTES}
        )
        self.assertContains(response, "Fluid balance revision notes")
        self.assertNotContains(response, "Unreviewed fluid guide")

    def test_unpublished_topic_and_its_resources_are_not_listed(self):
        hidden_topic = Topic.objects.create(
            subject=self.subject, title="Draft cardiac topic", slug="draft-cardiac",
            is_published=False,
        )
        StudyResource.objects.create(
            topic=hidden_topic, title="Draft topic resource", description="Hidden",
            resource_url="https://example.com/draft",
            status=StudyResource.Status.PUBLISHED,
        )
        response = self.client.get(reverse("curriculum:study_library"))
        self.assertNotContains(response, "Draft cardiac topic")
        self.assertNotContains(response, "Draft topic resource")

    
    def test_completed_practice_marks_topic_for_current_member_only(self):
        from django.contrib.auth import get_user_model
        from practice.models import PracticeSession
        user = get_user_model().objects.create_user(username="topic-practicer", password="safe-test-password", cohort=self.cohort)
        other = get_user_model().objects.create_user(username="other-practicer", password="safe-test-password", cohort=self.cohort)
        PracticeSession.objects.create(user=user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=4, score=3)
        PracticeSession.objects.create(user=other, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=4, score=2)
        draft_topic = Topic.objects.create(subject=self.subject, title="Draft practice topic", slug="draft-practice", is_published=False) 
        PracticeSession.objects.create(user=user, topic=draft_topic, status=PracticeSession.Status.COMPLETED, question_count=2, score=1)
        self.client.login(username="topic-practicer", password="safe-test-password")
        response = self.client.get(reverse("curriculum:subject_detail", args=[self.track.slug, self.subject.slug]))
        self.assertContains(response, "Practiced")
        self.assertContains(response, "Fluid balance")
        self.assertNotContains(response, "Draft topic")

    def test_subject_progress_includes_percentage_and_accessible_progress_bar(self):
        from django.contrib.auth import get_user_model
        from practice.models import PracticeSession
        user = get_user_model().objects.create_user(username="progress-percent", password="safe-test-password", cohort=self.cohort)
        second = Topic.objects.create(subject=self.subject, title="Cardiac care", slug="cardiac-care", is_published=True)
        PracticeSession.objects.create(user=user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=3, score=2)
        self.client.login(username="progress-percent", password="safe-test-password")
        response = self.client.get(reverse("curriculum:subject_detail", args=[self.track.slug, self.subject.slug]))
        self.assertEqual(response.context["practice_progress_percent"], 50)
        self.assertContains(response, "50% of published topics touched by completed practice.")
        self.assertContains(response, '<progress value="1" max="2"', html=False)


from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from .models import StudyFocus


class CurrentClassFocusDashboardTests(TestCase):
    def setUp(self):
        from accounts.models import Cohort
        cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.member = get_user_model().objects.create_user(
            username="current-focus-member", password="safe-test-password", cohort=cohort,
        )
        self.track = Track.objects.create(
            name="Current Class Learning", slug="current-class",
            is_current_class_track=True,
        )
        self.subject = Subject.objects.create(
            track=self.track, name="Medical Nursing", slug="medical-nursing",
        )
        self.topic = Topic.objects.create(
            subject=self.subject, title="Fluid balance", slug="fluid-balance",
            summary="Owner-reviewed class focus topic.", is_published=True,
        )
        focus = StudyFocus.current()
        focus.current_class_topic = self.topic
        focus.save()

    def test_dashboard_shows_confirmed_current_class_topic_separately_from_optional_suggestions(self):
        self.client.force_login(self.member)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Owner-confirmed current class focus")
        self.assertContains(response, "Current class topic")
        self.assertContains(response, "Fluid balance")
        self.assertContains(response, "Owner-reviewed class focus topic.")
        self.assertContains(response, "Open current class topic")
        self.assertContains(response, "A useful next step · optional")

    def test_dashboard_hides_current_class_topic_when_unpublished_or_track_not_designated(self):
        self.topic.is_published = False
        self.topic.save()
        self.client.force_login(self.member)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "Owner-reviewed class focus topic.")
        self.assertContains(response, "has not selected a published current class topic yet")

    def test_admin_focus_topic_choices_are_limited_to_published_current_class_track(self):
        from curriculum.admin import StudyFocusAdminForm
        exam_track = Track.objects.create(name="NMCN Preparation", slug="nmcn-prep")
        exam_subject = Subject.objects.create(track=exam_track, name="Exam Subject", slug="exam-subject")
        exam_topic = Topic.objects.create(
            subject=exam_subject, title="Exam topic", slug="exam-topic", is_published=True,
        )
        unpublished = Topic.objects.create(
            subject=self.subject, title="Draft class topic", slug="draft-class-topic",
            is_published=False,
        )
        form = StudyFocusAdminForm(instance=StudyFocus.current())
        choices = set(form.fields["current_class_topic"].queryset.values_list("pk", flat=True))
        self.assertIn(self.topic.pk, choices)
        self.assertNotIn(exam_topic.pk, choices)
        self.assertNotIn(unpublished.pk, choices)

    def test_admin_prevents_second_or_inactive_current_class_track(self):
        from curriculum.admin import TrackAdminForm
        second = TrackAdminForm(data={
            "name": "Another class track", "slug": "another-class-track",
            "description": "", "is_active": True, "is_current_class_track": True,
            "display_order": 0,
        })
        self.assertFalse(second.is_valid())
        self.assertIn("Only one learning track", str(second.errors))
        inactive = TrackAdminForm(data={
            "name": "Inactive class track", "slug": "inactive-class-track",
            "description": "", "is_active": False, "is_current_class_track": True,
            "display_order": 0,
        })
        self.assertFalse(inactive.is_valid())
        self.assertIn("must be active", str(inactive.errors))
