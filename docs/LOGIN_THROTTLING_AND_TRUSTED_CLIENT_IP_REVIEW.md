# RN Collective — Login Throttling and Trusted Client-IP Review

Date: 2026-12-19  
Status: documented security/availability tradeoff; not a pilot-readiness sign-off.

## Current behavior

The application configures Django Axes with:
- Five failed authentication attempts.
- One-hour cooloff and rolling attempt expiry.
- Lockout keyed by username only.
- A custom client-IP callable that returns `None`, intentionally avoiding storing or trusting proxy-forwarded client IP values in Axes records.
- Owner-only access to Axes logs/reset controls; no successful-login access log.

This protects a named account against repeated password guessing while minimizing retained IP data. It also means someone who knows a member's username can deliberately trigger the username lockout and temporarily deny that member login. The Django Axes system check warns that username-only tracking can be bypassed by rotating other request identifiers; the warning is not suppressed.

## Trusted proxy caution

Render documents that requests pass through Cloudflare and Render load balancers and that the app may see a proxy address by default; its guidance points to forwarded client-IP headers for rate limiting. However, forwarded headers are security-sensitive: MDN warns that X-Forwarded-For is only safe for security use when the relevant proxy chain is trusted and correctly configured. A client-supplied value can be spoofed if the origin accepts it without a validated trust boundary.

References:
- Render: https://render.com/articles/how-render-handles-ddos-attacks
- MDN X-Forwarded-For security guidance: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For
- Django Axes usage and privacy guidance: https://django-axes.readthedocs.io/en/stable/3_usage.html
- Django Axes lockout configuration: https://django-axes.readthedocs.io/en/stable/4_configuration.html

## Required before pilot

1. Keep current username-only configuration until a trusted client-IP strategy is verified; do not simply read the first X-Forwarded-For value.
2. Verify the deployment origin cannot be reached in a way that bypasses the trusted proxy layer, and confirm which header Render/Cloudflare overwrites or appends.
3. Evaluate a combined username + validated client IP lockout or another application-level rate limiter with privacy-aware retention and a clear reset path.
4. Test brute-force resistance, account-specific lockout abuse, shared-network false lockouts, username variation, user-agent variation and owner recovery/reset.
5. Record the final decision and retention rationale in the release register. This tradeoff must be accepted or mitigated before onboarding a real cohort.

## Current release status

Automated tests cover the configured username-only Axes lockout and owner recovery/reset path. That verifies the current behavior, not the absence of account lockout abuse or a fully trusted proxy-IP implementation. Keep security/availability acceptance open until the above checks are performed.
