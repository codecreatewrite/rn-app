from django.db.models import Q
from django.shortcuts import render

from .models import StudyResource, Topic


def study_library(request):
    query = request.GET.get("q", "").strip()
    resource_type = request.GET.get("type", "").strip()

    topics = Topic.objects.filter(
        is_published=True,
        subject__is_active=True,
        tracks__is_active=True,
    ).select_related("subject", "subject__track").prefetch_related("tracks").distinct()

    resources = StudyResource.objects.filter(
        status=StudyResource.Status.PUBLISHED,
        topic__is_published=True,
        topic__subject__is_active=True,
        topic__tracks__is_active=True,
    ).select_related("topic", "topic__subject", "topic__subject__track").prefetch_related("topic__tracks").distinct()

    if query:
        topic_match = (
            Q(title__icontains=query)
            | Q(summary__icontains=query)
            | Q(learning_objectives__icontains=query)
            | Q(subject__name__icontains=query)
            | Q(tracks__name__icontains=query)
        )
        resource_match = (
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(topic__title__icontains=query)
            | Q(topic__subject__name__icontains=query)
            | Q(topic__tracks__name__icontains=query)
        )
        topics = topics.filter(topic_match)
        resources = resources.filter(resource_match)

    valid_types = {choice[0] for choice in StudyResource.ResourceType.choices}
    if resource_type in valid_types:
        resources = resources.filter(resource_type=resource_type)

    saved_resource_ids = (
        list(request.user.saved_study_resources.values_list("pk", flat=True))
        if request.user.is_authenticated
        else []
    )

    return render(request, "curriculum/study_library.html", {
        "query": query,
        "resource_type": resource_type,
        "resource_types": StudyResource.ResourceType.choices,
        "topics": topics,
        "resources": resources,
        "saved_resource_ids": saved_resource_ids,
    })
