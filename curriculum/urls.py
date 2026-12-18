from django.urls import path

from . import views

app_name = "curriculum"
urlpatterns = [
    path("", views.track_list, name="track_list"),
    path("<slug:track_slug>/<slug:subject_slug>/", views.subject_detail, name="subject_detail"),
    path("<slug:track_slug>/<slug:subject_slug>/<slug:topic_slug>/", views.topic_detail, name="topic_detail"),
]
