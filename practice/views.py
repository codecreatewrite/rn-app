from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import PracticeSession


@login_required
def practice_history(request):
    sessions = PracticeSession.objects.filter(user=request.user).select_related(
        "topic", "topic__subject", "topic__subject__track"
    ).prefetch_related("attempts")
    return render(request, "practice/history.html", {"sessions": sessions})
