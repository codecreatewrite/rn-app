from django.shortcuts import get_object_or_404, render
from django.utils import timezone

from curriculum.models import Topic
from practice.models import PracticeSession, QuestionAttempt
from .models import Question


def topic_quiz(request, track_slug, subject_slug, topic_slug):
    topic = get_object_or_404(
        Topic.objects.select_related("subject", "subject__track"),
        subject__track__slug=track_slug,
        subject__slug=subject_slug,
        slug=topic_slug,
        subject__track__is_active=True,
        subject__is_active=True,
        is_published=True,
    )
    questions = list(topic.questions.filter(status=Question.Status.PUBLISHED))
    results = None
    saved_session = None
    target_minutes = 10
    if request.method == "POST":
        try:
            requested_minutes = int(request.POST.get("target_minutes", "10"))
        except (TypeError, ValueError):
            requested_minutes = 10
        target_minutes = requested_minutes if requested_minutes in {5, 10, 15, 20, 30} else 10
        results = []
        for question in questions:
            submitted = request.POST.get(f"question_{question.pk}", "")
            try:
                selected = int(submitted)
            except (TypeError, ValueError):
                selected = -1
            valid_selection = 0 <= selected < len(question.options)
            correct = valid_selection and selected == question.correct_option
            results.append({
                "question": question,
                "selected": selected if valid_selection else None,
                "correct": correct,
                "correct_option": str(question.correct_option),
            })
        if request.user.is_authenticated and questions:
            saved_session = PracticeSession.objects.create(
                user=request.user, topic=topic, status=PracticeSession.Status.COMPLETED,
                completed_at=timezone.now(), question_count=len(questions), target_minutes=target_minutes,
                score=sum(item["correct"] for item in results),
            )
            for item in results:
                if item["selected"] is not None:
                    QuestionAttempt.objects.create(
                        session=saved_session, question=item["question"],
                        selected_option=item["selected"], is_correct=item["correct"],
                    )
    return render(request, "questions/topic_quiz.html", {
        "topic": topic, "questions": questions, "results": results,
        "score": sum(item["correct"] for item in results) if results is not None else None,
        "saved_session": saved_session, "target_minutes": target_minutes,
    })
