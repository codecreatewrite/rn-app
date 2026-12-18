from django.urls import path

from . import views

app_name = "practice"
urlpatterns = [
    path("history/", views.practice_history, name="history"),
    path("history/<int:session_id>/review/", views.session_review, name="session_review"),
]
