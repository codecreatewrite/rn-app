from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Topic, TopicDiscussionPost


@login_required
def topic_discussion(request, track_slug, subject_slug, topic_slug):
    topic = get_object_or_404(
        Topic,
        subject__track__slug=track_slug,
        subject__slug=subject_slug,
        slug=topic_slug,
        is_published=True,
    )
    published = topic.discussion_posts.filter(
        status=TopicDiscussionPost.Status.PUBLISHED,
        parent__isnull=True,
    ).select_related("submitted_by")
    replies = TopicDiscussionPost.objects.filter(
        parent__in=published,
        status=TopicDiscussionPost.Status.PUBLISHED,
    ).select_related("submitted_by")

    if request.method == "POST":
        parent_id = request.POST.get("parent_id")
        parent = get_object_or_404(published, pk=parent_id) if parent_id else None
        title = request.POST.get("title", "").strip() if parent is None else ""
        body = request.POST.get("body", "").strip()
        if (parent is None and not title) or not body:
            messages.error(request, "Add a question title and message, or a reply message.")
        elif len(body) > 5000 or len(title) > 180:
            messages.error(request, "Your post is longer than the allowed limit.")
        else:
            TopicDiscussionPost.objects.create(
                topic=topic,
                parent=parent,
                submitted_by=request.user,
                title=title,
                body=body,
            )
            messages.success(
                request,
                "Submitted for class review. It will appear to classmates only after a reviewer approves it.",
            )
            return redirect("curriculum:topic_discussion", track_slug, subject_slug, topic_slug)

    return render(
        request,
        "curriculum/topic_discussion.html",
        {"topic": topic, "posts": published, "replies": replies},
    )


@login_required
@require_POST
def report_discussion_post(request, post_id):
    post = get_object_or_404(
        TopicDiscussionPost,
        pk=post_id,
        status=TopicDiscussionPost.Status.PUBLISHED,
    )
    post.status = TopicDiscussionPost.Status.REVIEW
    post.reviewed_by = None
    post.reviewed_at = None
    post.review_note = f"Reported by member {request.user.pk}; check for correction/moderation."
    post.save(update_fields=["status", "reviewed_by", "reviewed_at", "review_note"])
    messages.success(
        request,
        "Thanks. This post has been returned to review and is hidden from the shared discussion while checked.",
    )
    return redirect(
        "curriculum:topic_discussion",
        post.topic.subject.track.slug,
        post.topic.subject.slug,
        post.topic.slug,
    )
