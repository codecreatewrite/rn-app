from django.urls import path

from . import profile_views, saved_views, registration_views

app_name = "accounts"
urlpatterns = [
    path("register/", registration_views.register, name="register"),
    path("eligibility-required/", registration_views.eligibility_required, name="eligibility_required"),
    path("profile/", profile_views.profile, name="profile"),
    path("members/", profile_views.member_directory, name="member_directory"),
    path("saved/", saved_views.saved_items, name="saved_items"),
    path("saved/question/<int:question_id>/", saved_views.toggle_saved_question, name="toggle_saved_question"),
    path("saved/resource/<int:resource_id>/", saved_views.toggle_saved_resource, name="toggle_saved_resource"),
    path("saved/topic/<int:topic_id>/", saved_views.toggle_saved_topic, name="toggle_saved_topic"),
]
