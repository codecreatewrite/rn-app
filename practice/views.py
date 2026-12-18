from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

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
    return {
        "session_count": completed.count(),
        "question_count": sum(session.question_count for session in completed),
        "recent_sessions": recent,
        "in_progress_sessions": in_progress,
        "topic_progress": topic_progress,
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
