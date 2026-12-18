from django.urls import path
from . import profile_views
app_name = "accounts"
urlpatterns = [
    path("profile/", profile_views.profile, name="profile"),
    path("members/", profile_views.member_directory, name="member_directory"),
]
