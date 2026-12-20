from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .quality_forms import QuestionQualityFeedbackForm
from .quality_models import QuestionQualityFeedback
from .models import Question


@login_required
def question_quality_feedback(request, question_id):
    question = get_object_or_404(Question.objects.select_related("topic", "topic__subject", "topic__subject__track").prefetch_related("topic__tracks"), pk=question_id, status=Question.Status.PUBLISHED)
    feedback = QuestionQualityFeedback.objects.filter(question=question, learner=request.user).first()
    if request.method == "POST":
        form = QuestionQualityFeedbackForm(request.POST, instance=feedback)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.question, entry.learner = question, request.user
            entry.review_status = QuestionQualityFeedback.ReviewStatus.OPEN
            entry.reviewed_by, entry.reviewed_at, entry.reviewer_note = None, None, ""
            entry.save()
            messages.success(request, "Feedback sent for academic review. It will not change the answer key or past results automatically.")
            return redirect("questions:quality_feedback", question_id=question.pk)
    else:
        form = QuestionQualityFeedbackForm(instance=feedback)
    return render(request, "questions/quality_feedback.html", {"question": question, "form": form, "existing_feedback": feedback})
