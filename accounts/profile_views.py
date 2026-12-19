from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from .models import User


@login_required
def profile(request):
    if request.method == "POST":
        display_name = request.POST.get("display_name", "").strip()[:120]
        profile_bio = request.POST.get("profile_bio", "").strip()[:240]
        request.user.display_name = display_name
        request.user.profile_bio = profile_bio
        request.user.show_in_directory = request.POST.get("show_in_directory") == "on"
        request.user.save(update_fields=["display_name", "profile_bio", "show_in_directory"])
        messages.success(request, "Your profile was updated.")
        return redirect("accounts:profile")
    return render(request, "accounts/profile.html")


@login_required
def member_directory(request):
    # Directory visibility is limited to the signed-in learner's cohort and
    # active accounts. Opt-in is not permission to expose a profile to other classes.
    members = User.objects.filter(
        show_in_directory=True,
        is_active=True,
        cohort=request.user.cohort,
    ).exclude(display_name="").select_related("cohort")
    return render(request, "accounts/member_directory.html", {"members": members})
