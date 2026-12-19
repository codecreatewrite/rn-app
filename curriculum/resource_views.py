from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render

from .resource_forms import StudyResourceContributionForm
from .models import ResourceProvenance
from .resources import StudyResource


@login_required
def contribute_resource(request):
    if request.method == "POST":
        form = StudyResourceContributionForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                resource = form.save(commit=False)
                resource.submitted_by = request.user
                resource.status = StudyResource.Status.REVIEW
                resource.save()
                ResourceProvenance.objects.create(
                    resource=resource,
                    author_or_organisation=form.cleaned_data["author_or_organisation"],
                    edition=form.cleaned_data["edition"],
                    publication_date=form.cleaned_data["publication_date"],
                    source_access_notes=form.cleaned_data["source_access_notes"],
                    rights_status=form.cleaned_data["rights_status"],
                    rights_notes=form.cleaned_data["rights_notes"],
                )
            messages.success(request, "Thanks! Your resource and source/rights details are queued for review. It won't be shared publicly until approved.")
            return redirect("curriculum:my_resources")
    else:
        form = StudyResourceContributionForm()
    return render(request, "curriculum/contribute_resource.html", {"form": form})


@login_required
def revise_resource(request, resource_id):
    resource = get_object_or_404(StudyResource, pk=resource_id, submitted_by=request.user, status=StudyResource.Status.CORRECTION)
    provenance = get_object_or_404(ResourceProvenance, resource=resource)
    initial = {
        "author_or_organisation": provenance.author_or_organisation,
        "edition": provenance.edition,
        "publication_date": provenance.publication_date,
        "source_access_notes": provenance.source_access_notes,
        "rights_status": provenance.rights_status,
        "rights_notes": provenance.rights_notes,
    }
    if request.method == "POST":
        form = StudyResourceContributionForm(request.POST, instance=resource)
        if form.is_valid():
            with transaction.atomic():
                updated = form.save(commit=False)
                updated.status = StudyResource.Status.REVIEW
                updated.reviewed_by = None
                updated.reviewed_at = None
                updated.save()
                provenance.author_or_organisation = form.cleaned_data["author_or_organisation"]
                provenance.edition = form.cleaned_data["edition"]
                provenance.publication_date = form.cleaned_data["publication_date"]
                provenance.source_access_notes = form.cleaned_data["source_access_notes"]
                provenance.rights_status = form.cleaned_data["rights_status"]
                provenance.rights_notes = form.cleaned_data["rights_notes"]
                provenance.rights_checked = False
                provenance.reviewed_by = None
                provenance.reviewed_at = None
                provenance.save(update_fields=["author_or_organisation", "edition", "publication_date", "source_access_notes", "rights_status", "rights_notes", "rights_checked", "reviewed_by", "reviewed_at"])
            messages.success(request, "Your revised resource and rights details have been resubmitted for review. It remains unpublished until approved.")
            return redirect("curriculum:my_resources")
    else:
        form = StudyResourceContributionForm(instance=resource, initial=initial)
    return render(request, "curriculum/contribute_resource.html", {"form": form, "revising": True, "resource": resource})


@login_required
def my_resources(request):
    resources = StudyResource.objects.filter(submitted_by=request.user).select_related("topic", "topic__subject", "topic__subject__track", "provenance")
    return render(request, "curriculum/my_resources.html", {"resources": resources})
