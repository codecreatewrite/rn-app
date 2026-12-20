from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from curriculum.models import Topic, Track
from practice.models import PracticeSession, QuestionAttempt
from .models import Question


def topic_quiz(request, track_slug, subject_slug, topic_slug):
    track = get_object_or_404(Track, slug=track_slug, is_active=True)
    topic = get_object_or_404(
        Topic.objects.select_related("subject", "subject__track").prefetch_related("tracks"),
        tracks=track, subject__slug=subject_slug, slug=topic_slug,
        subject__is_active=True, is_published=True,
    )
    retry_session = None
    retry_session_id = request.GET.get("retry_session") or request.POST.get("retry_session")
    if request.user.is_authenticated and retry_session_id:
        retry_session = get_object_or_404(
            PracticeSession, pk=retry_session_id, user=request.user, topic=topic,
            status=PracticeSession.Status.COMPLETED,
        )
        missed_ids = retry_session.attempts.filter(is_correct=False).values_list("question_id", flat=True)
        questions = list(topic.questions.filter(status=Question.Status.PUBLISHED, pk__in=missed_ids))
    else:
        questions = list(topic.questions.filter(status=Question.Status.PUBLISHED))

    results = None
    saved_session = None
    active_session = None
    target_minutes = 10
    if request.user.is_authenticated:
        session_id = request.GET.get("session") or request.POST.get("session_id")
        if session_id:
            active_session = get_object_or_404(
                PracticeSession, pk=session_id, user=request.user, topic=topic,
                status=PracticeSession.Status.IN_PROGRESS,
            )
            target_minutes = active_session.target_minutes

    if request.method == "POST":
        try:
            requested_minutes = int(request.POST.get("target_minutes", str(target_minutes)))
        except (TypeError, ValueError):
            requested_minutes = target_minutes
        target_minutes = requested_minutes if requested_minutes in {5, 10, 15, 20, 30} else 10
        answers = {}
        for question in questions:
            try:
                selected = int(request.POST.get(f"question_{question.pk}", ""))
            except (TypeError, ValueError):
                selected = -1
            if 0 <= selected < len(question.options):
                answers[str(question.pk)] = selected
        action = request.POST.get("action", "finish")
        if request.user.is_authenticated and questions:
            if active_session is None:
                active_session = PracticeSession.objects.create(
                    user=request.user, topic=topic, status=PracticeSession.Status.IN_PROGRESS,
                    question_count=len(questions), target_minutes=target_minutes,
                )
            active_session.saved_answers = answers
            active_session.target_minutes = target_minutes
            if action == "save":
                active_session.save(update_fields=["saved_answers", "target_minutes"])
                for question in questions:
                    question.saved_selected = answers.get(str(question.pk))
                return render(request, "questions/topic_quiz.html", {
                    "track": track, "topic": topic, "questions": questions, "results": None,
                    "score": None, "saved_session": None, "active_session": active_session,
                    "target_minutes": target_minutes, "saved_answers": answers,
                    "saved_notice": True, "retry_session": retry_session,
                })
        results = []
        for question in questions:
            selected = answers.get(str(question.pk))
            correct = selected is not None and selected == question.correct_option
            question.saved_selected = selected
            results.append({
                "question": question, "selected": selected,
                "selected_answer": question.options[selected] if selected is not None else "No answer selected",
                "correct": correct,
                "correct_option": str(question.correct_option),
            })
        if request.user.is_authenticated and questions:
            active_session.status = PracticeSession.Status.COMPLETED
            active_session.completed_at = timezone.now()
            active_session.score = sum(item["correct"] for item in results)
            active_session.saved_answers = {}
            active_session.save(update_fields=["status", "completed_at", "score", "saved_answers", "target_minutes"])
            active_session.attempts.all().delete()
            for item in results:
                if item["selected"] is not None:
                    question = item["question"]
                    QuestionAttempt.objects.create(
                        session=active_session, question=question,
                        selected_option=item["selected"], is_correct=item["correct"],
                        question_snapshot={
                            "prompt": question.prompt,
                            "options": list(question.options),
                            "correct_option": question.correct_option,
                            "explanation": question.explanation,
                            "source_title": question.source_title,
                            "source_url": question.source_url,
                            "origin": question.origin,
                            "origin_details": question.origin_details,
                            "exam_year": question.exam_year,
                            "exam_session": question.exam_session,
                            "source_page": question.source_page,
                            "updated_at": question.updated_at.isoformat(),
                        },
                    )
            saved_session = active_session
    else:
        saved_answers = active_session.saved_answers if active_session else {}
        for question in questions:
            question.saved_selected = saved_answers.get(str(question.pk))
        return render(request, "questions/topic_quiz.html", {
            "track": track, "topic": topic, "questions": questions,
            "saved_question_ids": list(request.user.saved_questions.values_list("pk", flat=True)) if request.user.is_authenticated else [],
            "results": None, "score": None, "saved_session": None,
            "active_session": active_session, "target_minutes": target_minutes,
            "saved_answers": saved_answers, "retry_session": retry_session,
        })
    return render(request, "questions/topic_quiz.html", {
        "track": track, "topic": topic, "questions": questions,
        "saved_question_ids": list(request.user.saved_questions.values_list("pk", flat=True)) if request.user.is_authenticated else [],
        "results": results,
        "score": sum(item["correct"] for item in results) if results is not None else None,
        "saved_session": saved_session, "active_session": active_session,
        "target_minutes": target_minutes, "saved_answers": {},
        "retry_session": retry_session,
    })
