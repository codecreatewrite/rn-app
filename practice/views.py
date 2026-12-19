from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from curriculum.models import Subject, Topic, StudyFocus
from .models import PracticeSession


@login_required
def practice_history(request):
    sessions = PracticeSession.objects.filter(user=request.user).select_related(
        "topic", "topic__subject", "topic__subject__track"
    ).prefetch_related("attempts")
    return render(request, "practice/history.html", {"sessions": sessions})


@login_required
def dashboard_summary(request):
    sessions = PracticeSession.objects.filter(user=request.user).select_related(
        "topic", "topic__subject", "topic__subject__track"
    )
    completed = sessions.filter(status=PracticeSession.Status.COMPLETED)
    in_progress = sessions.filter(status=PracticeSession.Status.IN_PROGRESS)
    recent = sessions[:5]
    topic_progress = []
    for topic in sessions.values("topic_id", "topic__title", "topic__subject__name").distinct():
        topic_sessions = completed.filter(topic_id=topic["topic_id"])
        topic_progress.append({
            "title": topic["topic__title"],
            "subject": topic["topic__subject__name"],
            "attempts": topic_sessions.count(),
            "latest": topic_sessions.first(),
        })

    practiced_topic_ids = set(completed.values_list("topic_id", flat=True).distinct())
    subject_progress = []
    subjects = Subject.objects.filter(
        is_active=True, track__is_active=True, topics__is_published=True
    ).distinct().select_related("track")
    for subject in subjects:
        published_topic_ids = set(
            Topic.objects.filter(subject=subject, is_published=True).values_list("pk", flat=True)
        )
        subject_progress.append({
            "subject": subject,
            "completed_topics": len(practiced_topic_ids.intersection(published_topic_ids)),
            "published_topics": len(published_topic_ids),
            "progress_percent": round(len(practiced_topic_ids.intersection(published_topic_ids)) * 100 / len(published_topic_ids)) if published_topic_ids else 0,
        })

    focus = StudyFocus.current()\n    suggested_topics = Topic.objects.filter(\n        is_published=True, subject__is_active=True, subject__track__is_active=True\n    ).exclude(pk__in=practiced_topic_ids).select_related("subject", "subject__track")[:5]\n    if focus.mode == StudyFocus.Mode.PAUSED:\n        suggested_topics = Topic.objects.none()

    return {
        "session_count": completed.count(),
        "question_count": sum(session.question_count for session in completed),
        "recent_sessions": recent,
        "in_progress_sessions": in_progress,
        "topic_progress": topic_progress,
        "subject_progress": subject_progress,
        "suggested_topics": suggested_topics,\n        "study_focus": focus,
    }


@login_required
def session_review(request, session_id):
    session = get_object_or_404(
        PracticeSession.objects.select_related("topic", "topic__subject", "topic__subject__track"),
        pk=session_id, user=request.user, status=PracticeSession.Status.COMPLETED,
    )
    attempts = list(session.attempts.select_related("question").all())
    for attempt in attempts:
        options = attempt.question.options
        attempt.selected_answer = options[attempt.selected_option] if 0 <= attempt.selected_option < len(options) else "Unavailable choice"
    return render(request, "practice/session_review.html", {
        "session": session,
        "attempts": attempts,
    })
