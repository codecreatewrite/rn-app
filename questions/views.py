from django.shortcuts import get_object_or_404, render

from curriculum.models import Topic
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
    if request.method == "POST":
        results = []
        for question in questions:
            submitted = request.POST.get(f"question_{question.pk}")
            correct = str(question.correct_option)
            results.append({
                "question": question,
                "selected": submitted,
                "correct": submitted == correct,
                "correct_option": correct,
            })
    return render(request, "questions/topic_quiz.html", {
        "topic": topic,
        "questions": questions,
        "results": results,
        "score": sum(item["correct"] for item in results) if results is not None else None,
    })
