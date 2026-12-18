from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.contrib import messages

from .forms import QuestionContributionForm
from .models import Question


@login_required
def contribute_question(request):
    if request.method == "POST":
        form = QuestionContributionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.submitted_by = request.user
            question.save()
            messages.success(request, "Thanks! Your question has been sent for review and won't appear in quizzes until approved.")
            return redirect("questions:my_submissions")
    else:
        form = QuestionContributionForm()
    return render(request, "questions/contribute_question.html", {"form": form})


@login_required
def my_submissions(request):
    submissions = Question.objects.filter(submitted_by=request.user).select_related(
        "topic", "topic__subject", "topic__subject__track",
    )
    return render(request, "questions/my_submissions.html", {"submissions": submissions})
