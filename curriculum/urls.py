from django.urls import path

from . import views, resource_views

app_name = "curriculum"
urlpatterns = [
    path("resources/contribute/", resource_views.contribute_resource, name="contribute_resource"),
    path("resources/mine/", resource_views.my_resources, name="my_resources"),
    path("", views.track_list, name="track_list"),
    path("<slug:track_slug>/<slug:subject_slug>/", views.subject_detail, name="subject_detail"),
    path("<slug:track_slug>/<slug:subject_slug>/<slug:topic_slug>/", views.topic_detail, name="topic_detail"),
]
