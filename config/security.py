def get_login_attempt_client_ip(request):
    """Avoid trusting spoofable forwarded-IP headers behind hosted proxy layers.

    Login throttling is keyed by username only; this callable deliberately
    avoids retaining visitor IP addresses in the Axes attempt records.
    """
    return None
