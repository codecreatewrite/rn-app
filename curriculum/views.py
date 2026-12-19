from django.db.models import Prefetch
from django.shortcuts import get_object_or_404, render

from .models import Subject, Topic, Track, StudyResource


def track_list(request):
    active_subjects = Subject.objects.filter(is_active=True).order_by("name")
    tracks = Track.objects.filter(is_active=True).prefetch_related(
        Prefetch("subjects", queryset=active_subjects)
    )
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
    saved_topic_ids = set()
    practiced_topic_ids = set()
    if request.user.is_authenticated:
        saved_topic_ids = set(request.user.saved_topics.filter(is_published=True).values_list("pk", flat=True))
        from practice.models import PracticeSession
        practiced_topic_ids = set(
            PracticeSession.objects.filter(
                user=request.user,
                status=PracticeSession.Status.COMPLETED,
                topic__subject=subject,
            ).values_list("topic_id", flat=True).distinct()
        )
    published_topic_count = topics.count()
    practiced_topic_count = len(practiced_topic_ids.intersection(topics.values_list("pk", flat=True)))
    practice_progress_percent = round(practiced_topic_count * 100 / published_topic_count) if published_topic_count else 0
    return render(request, "curriculum/subject_detail.html", {
        "subject": subject, "topics": topics, "saved_topic_ids": saved_topic_ids,
        "practiced_topic_ids": practiced_topic_ids,
        "published_topic_count": published_topic_count,
        "practiced_topic_count": practiced_topic_count,
        "practice_progress_percent": practice_progress_percent,
    })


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
    published_topics = topic.subject.topics.filter(is_published=True)
    previous_topic = published_topics.filter(display_order__lt=topic.display_order).order_by("-display_order", "-title").first()
    next_topic = published_topics.filter(display_order__gt=topic.display_order).order_by("display_order", "title").first()
    return render(request, "curriculum/topic_detail.html", {
        "topic": topic, "objectives": objectives, "resources": resources,
        "previous_topic": previous_topic, "next_topic": next_topic,
    })
