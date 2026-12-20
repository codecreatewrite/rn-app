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

## Render Free: Resend HTTPS API

Render Free blocks outbound SMTP on ports 465 and 587, so use the app's optional Django Anymail Resend backend instead of SMTP on this plan.

1. Create/verify a sender domain or sender identity with Resend and confirm it is allowed for transactional password recovery.
2. In Render service Environment, set `RESEND_API_KEY` to the private provider key and `DJANGO_DEFAULT_FROM_EMAIL` to the verified sender address (for example, a verified sender display name and email).
3. Save the environment changes and allow the service to restart/redeploy. The settings select `anymail.backends.resend.EmailBackend` when `RESEND_API_KEY` is present; it sends through the provider HTTPS API rather than blocked SMTP ports.
4. Test reset requests with a known staging account and verify message arrival, sender identity, link validity/expiry, password change, and successful login. Also test an unknown address and confirm the neutral response remains.
5. Review current provider free-tier quotas, sender verification and deliverability before pilot. Do not assume free limits or delivery guarantees remain unchanged.

Do not put the API key in source control, a command argument, a screenshot, or a learner-visible setting. Without a production provider credential, the app uses Django's dummy backend and intentionally does not emit reset tokens to logs.

## SMTP alternative

On a hosting plan that permits outbound SMTP, configure `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD`, `DJANGO_EMAIL_USE_TLS`, and a verified `DJANGO_DEFAULT_FROM_EMAIL`. The app selects SMTP only when host, username and password are all configured. Render Free cannot use its outbound SMTP ports; use the Resend HTTPS path there.

## Test

GitHub Actions runs the password-reset tests with Django's in-memory email backend. Tests cover request delivery, non-disclosure for unknown emails, token use, password change and sign-in with the new password.
