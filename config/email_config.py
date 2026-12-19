def email_backend_for_configuration(debug, host, username, password, resend_api_key=""):
    """Choose a provider without sending reset tokens to production logs."""
    # Render Free blocks SMTP ports 465/587. Resend's REST API uses HTTPS and
    # remains compatible with the free web-service plan when configured.
    if resend_api_key:
        return "anymail.backends.resend.EmailBackend"
    if host and username and password:
        return "django.core.mail.backends.smtp.EmailBackend"
    if debug:
        return "django.core.mail.backends.console.EmailBackend"
    return "django.core.mail.backends.dummy.EmailBackend"
