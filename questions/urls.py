from django.urls import path

from . import views, contribution_views

app_name = "questions"
urlpatterns = [
    path("contribute/", contribution_views.contribute_question, name="contribute_question"),
    path("my-submissions/", contribution_views.my_submissions, name="my_submissions"),
    path("my-submissions/<int:question_id>/revise/", contribution_views.revise_question, name="revise_question"),
    path("<slug:track_slug>/<slug:subject_slug>/<slug:topic_slug>/", views.topic_quiz, name="topic_quiz"),
]
