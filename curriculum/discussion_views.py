from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Topic, TopicDiscussionPost, Track


@login_required
def topic_discussion(request, track_slug, subject_slug, topic_slug):
    track = get_object_or_404(Track, slug=track_slug, is_active=True)
    topic = get_object_or_404(Topic.objects.select_related("subject", "subject__track").prefetch_related("tracks"), tracks=track, subject__slug=subject_slug, slug=topic_slug, subject__is_active=True, is_published=True)
    published = topic.discussion_posts.filter(status=TopicDiscussionPost.Status.PUBLISHED, parent__isnull=True).select_related("submitted_by")
    posts = list(published)
    replies = list(TopicDiscussionPost.objects.filter(parent__in=posts, status=TopicDiscussionPost.Status.PUBLISHED).select_related("submitted_by"))
    replies_by_parent = {}
    for reply in replies:
        replies_by_parent.setdefault(reply.parent_id, []).append(reply)
    for post in posts:
        post.visible_replies = replies_by_parent.get(post.pk, [])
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
            TopicDiscussionPost.objects.create(topic=topic, parent=parent, submitted_by=request.user, title=title, body=body)
            messages.success(request, "Submitted for class review. It will appear to classmates only after a reviewer approves it.")
            return redirect("curriculum:topic_discussion", track_slug, subject_slug, topic_slug)
    return render(request, "curriculum/topic_discussion.html", {"track": track, "topic": topic, "posts": posts})


@login_required
def my_discussions(request):
    posts = TopicDiscussionPost.objects.filter(submitted_by=request.user).select_related("topic", "topic__subject", "topic__subject__track", "parent")
    return render(request, "curriculum/my_discussions.html", {"posts": posts})



@login_required
def revise_discussion(request, post_id):
    post = get_object_or_404(TopicDiscussionPost, pk=post_id, submitted_by=request.user, status=TopicDiscussionPost.Status.CORRECTION)
    if request.method == "POST":
        title = request.POST.get("title", "").strip() if post.parent_id is None else ""
        body = request.POST.get("body", "").strip()
        if (post.parent_id is None and not title) or not body or len(title) > 180 or len(body) > 5000:
            messages.error(request, "Please provide a valid title and message within the length limits.")
        else:
            post.title = title
            post.body = body
            post.status = TopicDiscussionPost.Status.REVIEW
            post.reviewed_by = None
            post.reviewed_at = None
            post.save(update_fields=["title", "body", "status", "reviewed_by", "reviewed_at"])
            messages.success(request, "Your revised contribution has been resubmitted for review and remains hidden until approval.")
            return redirect("curriculum:my_discussions")
    return render(request, "curriculum/revise_discussion.html", {"post": post})


@login_required
@require_POST
def report_discussion_post(request, post_id):
    post = get_object_or_404(TopicDiscussionPost, pk=post_id, status=TopicDiscussionPost.Status.PUBLISHED)
    post.status = TopicDiscussionPost.Status.REVIEW
    post.reviewed_by = None
    post.reviewed_at = None
    post.review_note = f"Reported by member {request.user.pk}; check for correction/moderation."
    post.save(update_fields=["status", "reviewed_by", "reviewed_at", "review_note"])
    messages.success(request, "Thanks. This post has been returned to review and is hidden from the shared discussion while checked.")
    track = post.topic.tracks.filter(is_active=True).order_by("display_order", "name").first()
    if track:
        return redirect("curriculum:topic_discussion", track.slug, post.topic.subject.slug, post.topic.slug)
    return redirect("curriculum:my_discussions")
