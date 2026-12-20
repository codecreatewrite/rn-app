from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from curriculum.models import StudyResource
from questions.models import Question


def _safe_return_url(request):
    target = request.POST.get("next", "")
    if target and url_has_allowed_host_and_scheme(
        target, allowed_hosts={request.get_host()}
    ):
        return target
    return redirect("accounts:saved_items").url


@login_required
def saved_items(request):
    saved_questions = request.user.saved_questions.select_related(
        "topic", "topic__subject", "topic__subject__track"
    ).filter(status=Question.Status.PUBLISHED, topic__is_published=True)
    saved_resources = request.user.saved_study_resources.select_related(
        "topic", "topic__subject", "topic__subject__track"
    ).filter(status=StudyResource.Status.PUBLISHED, topic__is_published=True)
    saved_topics = request.user.saved_topics.select_related(
        "subject", "subject__track"
    ).prefetch_related("tracks").filter(
        is_published=True, subject__is_active=True, tracks__is_active=True
    ).distinct()
    return render(request, "accounts/saved_items.html", {
        "saved_questions": saved_questions,
        "saved_resources": saved_resources,
        "saved_topics": saved_topics,
    })


@login_required
def toggle_saved_question(request, question_id):
    if request.method != "POST":
        return redirect("accounts:saved_items")
    question = get_object_or_404(
        Question, pk=question_id, status=Question.Status.PUBLISHED,
        topic__is_published=True,
    )
    if request.user.saved_questions.filter(pk=question.pk).exists():
        request.user.saved_questions.remove(question)
        messages.info(request, "Question removed from your saved revision list.")
    else:
        request.user.saved_questions.add(question)
        messages.success(request, "Question saved for revision.")
    return redirect(_safe_return_url(request))


@login_required
def toggle_saved_resource(request, resource_id):
    if request.method != "POST":
        return redirect("accounts:saved_items")
    resource = get_object_or_404(
        StudyResource, pk=resource_id, status=StudyResource.Status.PUBLISHED,
        topic__is_published=True,
    )
    if request.user.saved_study_resources.filter(pk=resource.pk).exists():
        request.user.saved_study_resources.remove(resource)
        messages.info(request, "Resource removed from your saved revision list.")
    else:
        request.user.saved_study_resources.add(resource)
        messages.success(request, "Resource saved for revision.")
    return redirect(_safe_return_url(request))


@login_required
def toggle_saved_topic(request, topic_id):
    if request.method != "POST":
        return redirect("accounts:saved_items")
    from curriculum.models import Topic

    topic = get_object_or_404(
        Topic, pk=topic_id, is_published=True,
        subject__is_active=True, tracks__is_active=True,
    )
    if request.user.saved_topics.filter(pk=topic.pk).exists():
        request.user.saved_topics.remove(topic)
        messages.info(request, "Topic removed from your saved revision list.")
    else:
        request.user.saved_topics.add(topic)
        messages.success(request, "Topic saved for revision.")
    return redirect(_safe_return_url(request))
