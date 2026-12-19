from django.urls import path
from . import views
app_name = "review"
urlpatterns = [
    path("", views.review_dashboard, name="dashboard"),
    path("question-re-review/<int:question_id>/queue/", views.queue_question_for_re_review, name="queue_question_for_re_review"),
    path("quality-feedback/<int:feedback_id>/<str:decision>/", views.review_quality_feedback, name="quality_feedback_action"),
    path("<str:item_type>/<int:item_id>/<str:decision>/", views.review_submission, name="submission_action"),
]
