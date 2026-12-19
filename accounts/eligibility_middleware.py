from django.contrib.auth import logout
from django.shortcuts import redirect
from django.urls import reverse


class CohortEligibilityMiddleware:
    """Require active class membership for learner areas; keep public/info/auth routes open."""

    protected_prefixes = (
        "/dashboard/", "/study/", "/practice/",
        "/accounts/profile/", "/accounts/members/", "/accounts/saved/",
        "/questions/quality-feedback/",
    )

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith(self.protected_prefixes):
            if request.user.is_authenticated and not request.user.is_active:
                # A suspended account may still have a valid browser session.
                # Clear it here so suspension takes effect without waiting for expiry.
                logout(request)
                return redirect(reverse('login'))
            if not request.user.is_authenticated:
                return redirect(f"{reverse('login')}?next={request.path}")
            if not request.user.is_superuser:
                cohort = getattr(request.user, "cohort", None)
                if cohort is None or not cohort.is_active:
                    return redirect(reverse("accounts:eligibility_required"))
        return self.get_response(request)
