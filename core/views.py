from django.db import connection
from django.http import JsonResponse
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
def home(request): return render(request,"home.html")
@login_required
def dashboard(request): return render(request,"dashboard.html")
def health(request):
    try:
        with connection.cursor() as cursor: cursor.execute("SELECT 1")
        return JsonResponse({"status":"ok","database":"ok"})
    except Exception:
        return JsonResponse({"status":"degraded","database":"unavailable"},status=503)
