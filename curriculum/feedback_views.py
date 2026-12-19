from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .feedback_forms import LearnerFeedbackForm
from .models import LearnerFeedback


@login_required
def learner_feedback(request):
    if request.method == "POST":
        form = LearnerFeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.submitted_by = request.user
            feedback.save()
            messages.success(request, "Thanks — your feedback was sent to the RN Collective team.")
            return redirect("curriculum:feedback")
    else:
        form = LearnerFeedbackForm()
    my_feedback = LearnerFeedback.objects.filter(submitted_by=request.user)
    return render(request, "curriculum/feedback.html", {
        "form": form,
        "my_feedback": my_feedback,
    })
