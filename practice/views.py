from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render

from curriculum.models import Subject, Topic, Track, StudyFocus
from questions.models import Question
from .models import PracticeSession


@login_required
def practice_history(request):
    sessions = PracticeSession.objects.filter(user=request.user).select_related(
        "topic", "topic__subject", "topic__subject__track"
    ).prefetch_related("attempts", "topic__tracks")
    return render(request, "practice/history.html", {"sessions": sessions})


@login_required
def dashboard_summary(request):
    sessions = PracticeSession.objects.filter(user=request.user).select_related(
        "topic", "topic__subject", "topic__subject__track"
    ).prefetch_related("topic__tracks")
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
        is_active=True, track__is_active=True, topics__is_published=True, topics__tracks__is_active=True
    ).distinct().select_related("track")
    for subject in subjects:
        published_topic_ids = set(
            Topic.objects.filter(subject=subject, is_published=True, tracks__is_active=True).distinct().values_list("pk", flat=True)
        )
        subject_progress.append({
            "subject": subject,
            "completed_topics": len(practiced_topic_ids.intersection(published_topic_ids)),
            "published_topics": len(published_topic_ids),
            "progress_percent": round(len(practiced_topic_ids.intersection(published_topic_ids)) * 100 / len(published_topic_ids)) if published_topic_ids else 0,
        })

    focus = StudyFocus.current()
    current_class_topic = focus.current_class_topic
    if current_class_topic and not (
        current_class_topic.is_published
        and current_class_topic.subject.is_active
        and current_class_topic.tracks.filter(is_active=True, is_current_class_track=True).exists()
    ):
        current_class_topic = None
    suggested_topics = Topic.objects.filter(
        is_published=True, subject__is_active=True, tracks__is_active=True
    ).exclude(pk__in=practiced_topic_ids).select_related("subject", "subject__track").prefetch_related("tracks").distinct()[:5]
    if focus.mode == StudyFocus.Mode.PAUSED:
        suggested_topics = Topic.objects.none()

    return {
        "session_count": completed.count(),
        "question_count": sum(session.question_count for session in completed),
        "recent_sessions": recent,
        "in_progress_sessions": in_progress,
        "topic_progress": topic_progress,
        "subject_progress": subject_progress,
        "suggested_topics": suggested_topics,
        "study_focus": focus,
        "current_class_topic": current_class_topic,
        "current_class_track": Track.objects.filter(is_active=True, is_current_class_track=True).first(),
    }


@login_required
def session_review(request, session_id):
    session = get_object_or_404(
        PracticeSession.objects.select_related("topic", "topic__subject", "topic__subject__track").prefetch_related("topic__tracks"),
        pk=session_id, user=request.user, status=PracticeSession.Status.COMPLETED,
    )
    attempts = list(session.attempts.select_related("question").all())
    for attempt in attempts:
        snapshot = attempt.question_snapshot or {}
        options = snapshot.get("options", attempt.question.options)
        attempt.review_prompt = snapshot.get("prompt", attempt.question.prompt)
        attempt.review_correct_answer = (
            options[snapshot.get("correct_option", attempt.question.correct_option)]
            if isinstance(options, list)
            and isinstance(snapshot.get("correct_option", attempt.question.correct_option), int)
            and 0 <= snapshot.get("correct_option", attempt.question.correct_option) < len(options)
            else "Unavailable choice"
        )
        attempt.review_explanation = snapshot.get("explanation", attempt.question.explanation)
        attempt.review_source_title = snapshot.get("source_title", attempt.question.source_title)
        attempt.review_source_url = snapshot.get("source_url", attempt.question.source_url)
        origin_value = snapshot.get("origin", attempt.question.origin)
        attempt.review_origin = dict(Question.Origin.choices).get(origin_value, "Origin not recorded")
        attempt.review_origin_details = snapshot.get("origin_details", attempt.question.origin_details)
        attempt.review_exam_year = snapshot.get("exam_year", attempt.question.exam_year)
        attempt.review_exam_session = snapshot.get("exam_session", attempt.question.exam_session)
        attempt.review_source_page = snapshot.get("source_page", attempt.question.source_page)
        attempt.selected_answer = options[attempt.selected_option] if isinstance(options, list) and 0 <= attempt.selected_option < len(options) else "Unavailable choice"
    return render(request, "practice/session_review.html", {
        "session": session,
        "attempts": attempts,
    })
