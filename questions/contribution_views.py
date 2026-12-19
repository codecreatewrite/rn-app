from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages

from .forms import QuestionContributionForm
from .models import Question


@login_required
def contribute_question(request):
    if request.method == "POST":
        form = QuestionContributionForm(request.POST)
        if form.is_valid():
            form.save(request.user)
            messages.success(request, "Thanks! Your question has been sent for review and won't appear in quizzes until approved.")
            return redirect("questions:my_submissions")
    else:
        form = QuestionContributionForm()
    return render(request, "questions/contribute_question.html", {"form": form})


@login_required
def revise_question(request, question_id):
    question = get_object_or_404(Question, pk=question_id, submitted_by=request.user, status=Question.Status.CORRECTION)
    initial = {
        "topic": question.topic_id, "prompt": question.prompt,
        "options_text": "\\n".join(question.options),
        "correct_answer_number": question.correct_option + 1,
        "explanation": question.explanation, "source_title": question.source_title,
        "source_url": question.source_url,
    }
    if request.method == "POST":
        form = QuestionContributionForm(request.POST)
        if form.is_valid():
            form.save(request.user, instance=question)
            messages.success(request, "Your revised question has been resubmitted for review. It remains unpublished until approved.")
            return redirect("questions:my_submissions")
    else:
        form = QuestionContributionForm(initial=initial)
    return render(request, "questions/contribute_question.html", {"form": form, "revising": True, "question": question})


@login_required
def my_submissions(request):
    submissions = Question.objects.filter(submitted_by=request.user).select_related(
        "topic", "topic__subject", "topic__subject__track",
    )
    return render(request, "questions/my_submissions.html", {"submissions": submissions})
