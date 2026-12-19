from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from core import views
from accounts import registration_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("review/", include("review.urls")),
    path("accounts/", include("accounts.urls")),
    path("accounts/register/", registration_views.register, name="register"),
    path("accounts/eligibility-required/", registration_views.eligibility_required, name="eligibility_required"),
    path("accounts/login/", auth_views.LoginView.as_view(template_name="registration/login.html"), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("accounts/password-reset/", auth_views.PasswordResetView.as_view(template_name="registration/password_reset_form.html", email_template_name="registration/password_reset_email.html", subject_template_name="registration/password_reset_subject.txt", success_url="/accounts/password-reset/done/"), name="password_reset"),
    path("accounts/password-reset/done/", auth_views.PasswordResetDoneView.as_view(template_name="registration/password_reset_done.html"), name="password_reset_done"),
    path("accounts/reset/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(template_name="registration/password_reset_confirm.html", success_url="/accounts/reset/complete/"), name="password_reset_confirm"),
    path("accounts/reset/complete/", auth_views.PasswordResetCompleteView.as_view(template_name="registration/password_reset_complete.html"), name="password_reset_complete"),
    path("", views.home, name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("health/", views.health, name="health"),
    path("study/", include("curriculum.urls")),
    path("practice/", include("practice.urls")),
    path("practice/", include("questions.urls")),
]
