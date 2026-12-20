import hashlib
import hmac
import ipaddress
import math
from datetime import timedelta

from django.conf import settings
from django.db import DatabaseError
from django.db.models import F
from django.http import HttpResponse
from django.utils import timezone

from .models import LoginRateLimitBucket


def _client_ip_from_render_header(request):
    """Parse XFF only when the deployment explicitly enables trusted-proxy mode.

    This deliberately does not run by default. The owner/operator must verify
    the live Render proxy chain in a controlled staging environment first.
    """
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if not forwarded:
        return None
    candidate = forwarded.split(",", 1)[0].strip()
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return None


def _bucket_digest(client_ip, window_number):
    # Purpose-separated HMAC means the raw IP never enters the limiter table.
    key = settings.SECRET_KEY.encode("utf-8")
    message = f"rn-login-ip-rate-limit:v1:{client_ip}:{window_number}".encode("utf-8")
    return hmac.new(key, message, hashlib.sha256).hexdigest()


class LoginIPRateLimitMiddleware:
    """Database-backed, short-window login request limit; disabled by default."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if (
            not getattr(settings, "RN_LOGIN_RATE_LIMIT_ENABLED", False)
            or request.path_info != "/accounts/login/"
            or request.method != "POST"
        ):
            return self.get_response(request)

        # Fail closed if someone enables the feature without first validating
        # the Render forwarded-header trust boundary. Never silently bypass it.
        if not getattr(settings, "RN_LOGIN_RATE_LIMIT_TRUST_X_FORWARDED_FOR", False):
            return self._unavailable()
        client_ip = _client_ip_from_render_header(request)
        if client_ip is None:
            return self._unavailable()

        window_seconds = int(getattr(settings, "RN_LOGIN_RATE_LIMIT_WINDOW_SECONDS", 600))
        max_hits = int(getattr(settings, "RN_LOGIN_RATE_LIMIT_IP_MAX_HITS", 20))
        # Bad operator configuration must not cause division errors or silently
        # turn every login into a rate-limit response.
        if window_seconds < 60 or max_hits < 1:
            return self._unavailable()

        now = timezone.now()
        window_number = math.floor(now.timestamp() / window_seconds)
        window_start = timezone.datetime.fromtimestamp(
            window_number * window_seconds, tz=now.tzinfo
        )
        window_end = window_start + timedelta(seconds=window_seconds)
        bucket_key = _bucket_digest(client_ip, window_number)

        try:
            # Expiry is indexed; counters are retained for at most two windows.
            LoginRateLimitBucket.objects.filter(expires_at__lt=now).delete()
            bucket, created = LoginRateLimitBucket.objects.get_or_create(
                bucket_key=bucket_key,
                defaults={
                    "scope": "ip",
                    "window_started_at": window_start,
                    "expires_at": window_end + timedelta(seconds=window_seconds),
                    "hit_count": 1,
                },
            )
            if not created:
                LoginRateLimitBucket.objects.filter(pk=bucket.pk).update(
                    hit_count=F("hit_count") + 1
                )
                bucket.refresh_from_db(fields=["hit_count"])
            if bucket.hit_count > max_hits:
                retry_after = max(1, math.ceil((window_end - now).total_seconds()))
                response = HttpResponse(
                    "Too many login requests. Please wait briefly and try again.",
                    status=429,
                    content_type="text/plain; charset=utf-8",
                )
                response["Retry-After"] = str(retry_after)
                response["Cache-Control"] = "no-store"
                return response
        except DatabaseError:
            # A security control must not quietly fail open when its store is down.
            return self._unavailable()

        return self.get_response(request)

    @staticmethod
    def _unavailable():
        response = HttpResponse(
            "Login protection is temporarily unavailable. Please try again shortly.",
            status=503,
            content_type="text/plain; charset=utf-8",
        )
        response["Retry-After"] = "30"
        response["Cache-Control"] = "no-store"
        return response
