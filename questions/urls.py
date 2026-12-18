from django.urls import path

from . import views

app_name = "questions"
urlpatterns = [
    path("<slug:track_slug>/<slug:subject_slug>/<slug:topic_slug>/", views.topic_quiz, name="topic_quiz"),
]
