from django.urls import path

from . import views

app_name = "practice"
urlpatterns = [
    path("history/", views.practice_history, name="history"),
]
