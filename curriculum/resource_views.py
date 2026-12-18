from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .resource_forms import StudyResourceContributionForm
from .resources import StudyResource


@login_required
def contribute_resource(request):
    if request.method == "POST":
        form = StudyResourceContributionForm(request.POST)
        if form.is_valid():
            resource = form.save(commit=False)
            resource.submitted_by = request.user
            resource.status = StudyResource.Status.REVIEW
            resource.save()
            messages.success(request, "Thanks! Your resource has been sent for review and won't be shared publicly until approved.")
            return redirect("curriculum:my_resources")
    else:
        form = StudyResourceContributionForm()
    return render(request, "curriculum/contribute_resource.html", {"form": form})


@login_required
def my_resources(request):
    resources = StudyResource.objects.filter(submitted_by=request.user).select_related(
        "topic", "topic__subject", "topic__subject__track",
    )
    return render(request, "curriculum/my_resources.html", {"resources": resources})
