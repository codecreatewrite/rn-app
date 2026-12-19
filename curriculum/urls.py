from django.urls import path

from . import views, resource_views, announcement_views, library_views, discussion_views, feedback_views

app_name = "curriculum"
urlpatterns = [
    path("announcements/", announcement_views.announcement_list, name="announcements"),
    path("feedback/", feedback_views.learner_feedback, name="feedback"),
    path("library/", library_views.study_library, name="study_library"),
    path("resources/contribute/", resource_views.contribute_resource, name="contribute_resource"),
    path("resources/mine/", resource_views.my_resources, name="my_resources"),
    path("resources/mine/<int:resource_id>/revise/", resource_views.revise_resource, name="revise_resource"),
    path("discussion/mine/", discussion_views.my_discussions, name="my_discussions"),
    path("discussion/mine/<int:post_id>/revise/", discussion_views.revise_discussion, name="revise_discussion"),
    path("discussion/report/<int:post_id>/", discussion_views.report_discussion_post, name="report_discussion_post"),
    path("<slug:track_slug>/<slug:subject_slug>/<slug:topic_slug>/discussion/", discussion_views.topic_discussion, name="topic_discussion"),
    path("", views.track_list, name="track_list"),
    path("<slug:track_slug>/<slug:subject_slug>/", views.subject_detail, name="subject_detail"),
    path("<slug:track_slug>/<slug:subject_slug>/<slug:topic_slug>/", views.topic_detail, name="topic_detail"),
]
