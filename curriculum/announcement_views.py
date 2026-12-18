from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import Announcement

@login_required
def announcement_list(request):
    announcements = Announcement.objects.filter(is_published=True)
    return render(request, "curriculum/announcements.html", {"announcements": announcements})
