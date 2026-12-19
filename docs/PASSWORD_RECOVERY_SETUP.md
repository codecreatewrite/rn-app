# RN Collective — Password Recovery Setup

The app uses Django's built-in password reset flow at `/accounts/password-reset/`. It sends a time-limited reset link only to an active account with a registered email address. The response page intentionally does not reveal whether an email is registered.

## Local development

No SMTP service is needed. When SMTP environment variables are absent, Django's console email backend prints reset messages in the local server terminal. This is useful for development only; it does not deliver real mail.

## Production email

Configure these environment variables in Render (or the chosen hosting environment) with credentials from an approved email provider:

- `DJANGO_EMAIL_HOST`
- `DJANGO_EMAIL_PORT` (defaults to 587)
- `DJANGO_EMAIL_HOST_USER`
- `DJANGO_EMAIL_HOST_PASSWORD`
- `DJANGO_EMAIL_USE_TLS` (defaults to true)
- `DJANGO_DEFAULT_FROM_EMAIL` (defaults to a placeholder sender; set a verified sender)

The app selects Django SMTP backend only when host, username and password are all configured. Otherwise it uses console backend, which is not production delivery. Verify provider free-tier limits, sender-domain verification, delivery and spam placement before pilot onboarding. Do not commit secrets.

## Test

GitHub Actions runs the password-reset tests with Django's in-memory email backend. Tests cover request delivery, non-disclosure for unknown emails, token use, password change and sign-in with the new password.
