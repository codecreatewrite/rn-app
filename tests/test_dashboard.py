from django.test import TestCase
from django.urls import reverse

from accounts.models import User, Cohort
from curriculum.models import Track, Subject, Topic, StudyFocus
from practice.models import PracticeSession


class LearnerDashboardTests(TestCase):
    def setUp(self):
        self.cohort = Cohort.objects.create(name="RN Collective 400L", is_active=True)
        self.user = User.objects.create_user(username="dashlearner", password="safe-test-pass-123", cohort=self.cohort)
        self.track = Track.objects.create(name="RN Prep", slug="rn-prep")
        self.subject = Subject.objects.create(track=self.track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=self.subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.client.login(username="dashlearner", password="safe-test-pass-123")

    def test_dashboard_has_keyboard_accessible_section_shortcuts(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="Jump to dashboard sections"')
        for anchor in ("subject-progress", "continue-study", "recent-practice", "contribute-connect"):
            self.assertContains(response, f'href="#{anchor}"')
            self.assertContains(response, f'id="{anchor}"')

    def test_dashboard_has_one_clear_optional_next_step(self):
        next_topic = Topic.objects.create(
            subject=self.subject, title="Cardiac care", slug="cardiac-care",
            is_published=True, estimated_minutes=10,
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'aria-label="Suggested next study step"')
        self.assertContains(response, "A useful next step")
        self.assertContains(response, "Start this practice")
        self.assertContains(response, reverse("questions:topic_quiz", args=[self.track.slug, self.subject.slug, next_topic.slug]))

    def test_dashboard_next_step_respects_paused_study_focus(self):
        Topic.objects.create(subject=self.subject, title="Optional topic", slug="optional-topic", is_published=True)
        focus = StudyFocus.current()
        focus.mode = StudyFocus.Mode.PAUSED
        focus.title = "School examination period"
        focus.message = "Prioritize school exams."
        focus.save()
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Focus on your current class work")
        self.assertNotContains(response, "Start this practice")
        self.assertContains(response, "Browse study tracks")

    def test_dashboard_shows_empty_state_and_stats(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Completed sessions")
        self.assertContains(response, "No topic activity yet.")

    def test_dashboard_counts_only_current_users_sessions(self):
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=5, score=3)
        other = User.objects.create_user(username="other", password="safe-test-pass-123", cohort=self.cohort)
        PracticeSession.objects.create(user=other, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=8, score=7)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["session_count"], 1)
        self.assertEqual(response.context["question_count"], 5)
        self.assertContains(response, "3/5")
        self.assertNotContains(response, "7/8")

    def test_dashboard_shows_only_my_resumable_sessions(self):
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.IN_PROGRESS, question_count=2, saved_answers={"12": 1})
        other = User.objects.create_user(username="other-resume", password="safe-test-pass-123", cohort=self.cohort)
        PracticeSession.objects.create(user=other, topic=self.topic, status=PracticeSession.Status.IN_PROGRESS, question_count=2, saved_answers={"12": 0})
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Resume")
        self.assertEqual(len(response.context["in_progress_sessions"]), 1)

    def test_dashboard_shows_private_subject_progress_for_published_topics(self):
        second = Topic.objects.create(subject=self.subject, title="Cardiac care", slug="cardiac-care", is_published=True)
        draft = Topic.objects.create(subject=self.subject, title="Draft topic", slug="draft-topic", is_published=False)
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=4, score=3)
        PracticeSession.objects.create(user=self.user, topic=draft, status=PracticeSession.Status.COMPLETED, question_count=2, score=1)
        other = User.objects.create_user(username="subject-progress-other", password="safe-test-pass-123", cohort=self.cohort)
        PracticeSession.objects.create(user=other, topic=second, status=PracticeSession.Status.COMPLETED, question_count=3, score=2)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        progress = response.context["subject_progress"]
        self.assertEqual(len(progress), 1)
        self.assertEqual(progress[0]["completed_topics"], 1)
        self.assertEqual(progress[0]["published_topics"], 2)
        self.assertEqual(progress[0]["progress_percent"], 50)
        self.assertContains(response, "1 of 2 published topics practiced")
        self.assertContains(response, "50% · based on completed practice")
        self.assertContains(response, '<progress value="1" max="2"', html=False)
        self.assertEqual(progress[0]["completed_topics"], 1)  # draft topic practice is excluded from subject count

    def test_dashboard_subject_progress_is_empty_without_published_topics(self):
        self.topic.is_published = False
        self.topic.save()
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.context["subject_progress"], [])
    def test_dashboard_suggests_unpracticed_published_topics_privately(self):
        next_topic = Topic.objects.create(subject=self.subject, title="Cardiac care", slug="cardiac-care", is_published=True, estimated_minutes=20)
        draft = Topic.objects.create(subject=self.subject, title="Draft topic", slug="draft-topic", is_published=False)
        PracticeSession.objects.create(user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED, question_count=4, score=3)
        PracticeSession.objects.create(user=self.user, topic=draft, status=PracticeSession.Status.COMPLETED, question_count=2, score=1)
        other = User.objects.create_user(username="suggestions-other", password="safe-test-pass-123", cohort=self.cohort)
        PracticeSession.objects.create(user=other, topic=next_topic, status=PracticeSession.Status.COMPLETED, question_count=3, score=2)
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        suggestions = list(response.context["suggested_topics"])
        self.assertEqual([topic.pk for topic in suggestions], [next_topic.pk])
        self.assertContains(response, "Cardiac care")
        self.assertNotIn(draft.pk, [topic.pk for topic in suggestions])
    def test_dashboard_recent_completed_session_has_review_link(self):
        session = PracticeSession.objects.create(
            user=self.user, topic=self.topic, status=PracticeSession.Status.COMPLETED,
            question_count=5, score=3,
        )
        other = User.objects.create_user(username="dashboard-review-other", password="safe-test-pass-123", cohort=self.cohort)
        PracticeSession.objects.create(
            user=other, topic=self.topic, status=PracticeSession.Status.COMPLETED,
            question_count=4, score=4,
        )
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("practice:session_review", args=[session.pk]))
        self.assertEqual(len(response.context["recent_sessions"]), 1)

    def test_dashboard_shows_normal_optional_study_guidance(self):
        response = self.client.get(reverse("dashboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Normal study period")
        self.assertContains(response, "no quotas, streaks, or penalties")

    def test_light_focus_emphasizes_quick_optional_activity(self):
        focus = StudyFocus.current()
        focus.mode = StudyFocus.Mode.LIGHT
        focus.title = "School exam week"
        focus.message = "Keep extra revision light while preparing for school exams."
        focus.save()
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "School exam week")
        self.assertContains(response, "quick activities are emphasized")
        self.assertContains(response, "Longer study is optional")

    def test_paused_focus_hides_optional_topic_suggestions_without_blocking_access(self):
        next_topic = Topic.objects.create(subject=self.subject, title="Optional next topic", slug="optional-next", is_published=True)
        focus = StudyFocus.current()
        focus.mode = StudyFocus.Mode.PAUSED
        focus.title = "School examination period"
        focus.message = "Prioritize your school exams. RN Collective extras are paused."
        focus.save()
        response = self.client.get(reverse("dashboard"))
        self.assertContains(response, "Extra study activities are paused")
        self.assertNotContains(response, "Optional next topic")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get(reverse("curriculum:track_list")).status_code, 200)

    def test_study_focus_is_a_single_global_setting(self):
        StudyFocus.objects.create(title="First setting", mode=StudyFocus.Mode.LIGHT)
        StudyFocus.objects.create(title="Updated setting", mode=StudyFocus.Mode.PAUSED)
        self.assertEqual(StudyFocus.objects.count(), 1)
        self.assertEqual(StudyFocus.current().title, "Updated setting")

    def test_study_focus_admin_is_owner_only(self):
        staff = User.objects.create_user(username="focus-staff", password="staff-password", is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.get("/admin/curriculum/studyfocus/").status_code, 403)
        owner = User.objects.create_superuser(username="focus-owner", email="owner@example.com", password="owner-password")
        self.client.force_login(owner)
        self.assertEqual(self.client.get("/admin/curriculum/studyfocus/").status_code, 200)
