from django.test import TestCase
from django.urls import reverse

from curriculum.models import Subject, Topic, Track
from questions.models import Question


class TopicQuizTests(TestCase):
    def setUp(self):
        self.track = Track.objects.create(name="RN Exam Prep", slug="rn-exam-prep")
        self.subject = Subject.objects.create(track=self.track, name="Adult Nursing", slug="adult-nursing")
        self.topic = Topic.objects.create(subject=self.subject, title="Fluid balance", slug="fluid-balance", is_published=True)
        self.url = reverse("questions:topic_quiz", kwargs={
            "track_slug": self.track.slug,
            "subject_slug": self.subject.slug,
            "topic_slug": self.topic.slug,
        })
        self.published = Question.objects.create(
            topic=self.topic, prompt="Which is a sign of dehydration?",
            options=["Edema", "Dry mucous membranes", "Bounding pulse"],
            correct_option=1, explanation="Reduced fluid volume can cause dry mucous membranes.",
            status=Question.Status.PUBLISHED,
        )
        Question.objects.create(
            topic=self.topic, prompt="Draft question?", options=["A", "B"],
            correct_option=0, explanation="Draft explanation", status=Question.Status.DRAFT,
        )

    def test_quiz_only_shows_published_questions(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Which is a sign of dehydration?")
        self.assertNotContains(response, "Draft question?")

    def test_post_scores_answer_and_shows_explanation(self):
        response = self.client.post(self.url, {f"question_{self.published.pk}": "1"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your result: 1 / 1")
        self.assertContains(response, "Reduced fluid volume can cause dry mucous membranes.")

    def test_unpublished_topic_is_not_quizzable(self):
        self.topic.is_published = False
        self.topic.save()
        self.assertEqual(self.client.get(self.url).status_code, 404)
