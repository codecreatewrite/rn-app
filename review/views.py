from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from functools import wraps
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from curriculum.models import StudyResource
from questions.models import Question
def staff_only(view):
    @login_required
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_staff:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return wrapped
@staff_only
def review_dashboard(request):
    questions = Question.objects.filter(status=Question.Status.REVIEW).select_related("topic", "topic__subject", "submitted_by")
    resources = StudyResource.objects.filter(status=StudyResource.Status.REVIEW).select_related("topic", "topic__subject", "submitted_by")
    return render(request, "review/dashboard.html", {"questions": questions, "resources": resources, "question_count": questions.count(), "resource_count": resources.count()})
@staff_only
@require_POST
def review_submission(request, item_type, item_id, decision):
    if decision not in {"approve", "reject"} or item_type not in {"question", "resource"}:
        messages.error(request, "That review action is not valid.")
        return redirect("review:dashboard")
    if item_type == "question":
        item = get_object_or_404(Question, pk=item_id, status=Question.Status.REVIEW)
        item.status = Question.Status.PUBLISHED if decision == "approve" else Question.Status.REJECTED
    else:
        item = get_object_or_404(StudyResource, pk=item_id, status=StudyResource.Status.REVIEW)
        item.status = StudyResource.Status.PUBLISHED if decision == "approve" else StudyResource.Status.REJECTED
    item.save(update_fields=["status", "updated_at"])
    messages.success(request, f"Submission {'approved and published' if decision == 'approve' else 'rejected'}.")
    return redirect("review:dashboard")
