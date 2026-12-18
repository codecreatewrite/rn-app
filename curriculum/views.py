from django.shortcuts import get_object_or_404, render

from .models import Subject, Topic, Track, StudyResource


def track_list(request):
    tracks = Track.objects.filter(is_active=True).prefetch_related("subjects")
    return render(request, "curriculum/track_list.html", {"tracks": tracks})


def subject_detail(request, track_slug, subject_slug):
    subject = get_object_or_404(
        Subject.objects.select_related("track"),
        track__slug=track_slug,
        track__is_active=True,
        slug=subject_slug,
        is_active=True,
    )
    topics = subject.topics.filter(is_published=True)
    return render(request, "curriculum/subject_detail.html", {"subject": subject, "topics": topics})


def topic_detail(request, track_slug, subject_slug, topic_slug):
    topic = get_object_or_404(
        Topic.objects.select_related("subject", "subject__track"),
        subject__track__slug=track_slug,
        subject__track__is_active=True,
        subject__slug=subject_slug,
        subject__is_active=True,
        slug=topic_slug,
        is_published=True,
    )
    objectives = [line.strip() for line in topic.learning_objectives.splitlines() if line.strip()]
    resources = topic.study_resources.filter(status=StudyResource.Status.PUBLISHED)
    return render(request, "curriculum/topic_detail.html", {"topic": topic, "objectives": objectives, "resources": resources})
