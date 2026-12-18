from django.urls import path

from . import views

app_name = "questions"
urlpatterns = [
    path("contribute/", views.contribute_question, name="contribute_question"),
    path("my-submissions/", views.my_submissions, name="my_submissions"),
    path("<slug:track_slug>/<slug:subject_slug>/<slug:topic_slug>/", views.topic_quiz, name="topic_quiz"),
]
