from django.urls import path
from . import views
app_name = "review"
urlpatterns = [path("", views.review_dashboard, name="dashboard"), path("<str:item_type>/<int:item_id>/<str:decision>/", views.review_submission, name="submission_action")]
