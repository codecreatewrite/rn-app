from django.conf import settings
from django.contrib.auth import login
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods

from .forms import MemberRegistrationForm


@require_http_methods(["GET", "POST"])
def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = MemberRegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        # Axes is a standalone monitoring backend; ModelBackend performs the
        # actual authentication and must be recorded explicitly at signup.
        login(request, user, backend=settings.AUTHENTICATION_BACKENDS[-1])
        return redirect("dashboard")
    return render(request, "registration/register.html", {"form": form})


def eligibility_required(request):
    return render(request, "accounts/eligibility_required.html")
