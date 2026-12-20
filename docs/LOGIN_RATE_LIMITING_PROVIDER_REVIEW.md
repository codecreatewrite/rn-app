# Login Rate-Limiting — Provider Review & Implementation Recommendation

Date: 2026-12-20
Status: Research update; implementation still requires a reviewed change and tests.

## Findings
- Render states its edge DDoS protection does not cover application-layer credential stuffing or brute-force login abuse; applications need their own rate limiting.
- Render's own security article says requests pass through Cloudflare and Render load balancers and that the app sees proxy IPs by default; it recommends reading `X-Forwarded-For` to resolve the client IP. This is useful platform guidance, but it is not by itself proof of the exact header overwrite/append behavior for this service, nor proof that an attacker cannot reach an alternate origin path.
- The app currently configures Django Axes to lock by username and deliberately returns no client IP from its Axes IP callable. This avoids IP retention but preserves the documented username lockout denial-of-service risk.
- Render Free has no SSH/shell or one-off job feature; free web services are single-instance and can sleep. Any proposed limiter must not depend on in-memory counters or a shell cleanup job.
- Django Axes supports combinations of username, IP and user-agent parameters. A lockout on IP alone or username OR IP can create shared-campus/mobile-network collateral lockouts. A username+IP pair can be bypassed by distributed sources and still needs trustworthy IP extraction.

## Recommended design direction
Use **layered short-window throttling**, not a permanent or hour-long account lockout driven by unverified IP headers:

1. Keep Axes as the account-level failed-login signal for now, but replace the one-hour hard account lock with a short, bounded cooldown only after the UI provides clear recovery and the exact behavior is tested.
2. Add a separate login-endpoint rate limiter with concurrent-safe shared storage (database-backed or a verified managed cache), not process-local memory. Apply:
   - a modest per-username failure threshold with escalating short delays rather than a long hard lock;
   - an additional source/IP bucket only after a controlled production proxy-header/origin test confirms trusted extraction;
   - global endpoint request ceiling to protect resource use;
   - success reset semantics and safe handling for username enumeration.
3. If client IP is used, store a keyed HMAC of normalized IP in the limiter record rather than raw IP; keep only short-lived counters, define retention, and never expose it to ordinary admins or learners. HMAC is pseudonymous, not anonymous, and still needs privacy notice/access controls.
4. Ensure password reset/recovery does not become a brute-force or account-enumeration bypass; provide a clear, generic “try again / recover access” path.
5. Use Django database transactions/atomic updates and test simultaneous requests, multiple Gunicorn workers, stale-counter cleanup, Redis/database outage behavior, and shared-network users. Fail safely without silently disabling protection.
6. Before enabling IP logic, validate the service's actual request headers, whether Render overwrites/normalizes them, and whether the service origin is only reachable through Render's proxy. Never blindly take the first user-supplied `X-Forwarded-For` value.

## Release gate
Do not mark stronger login protection complete until:
- owner/operator records accepted privacy and lockout policy;
- proxy/origin trust is validated or IP-based protection is explicitly excluded;
- automated tests cover distributed identifiers, shared-IP users, lockout reset/recovery, parallel requests and storage failure;
- UI offers non-enumerating recovery guidance;
- production configuration and retention are documented.

## References
- Render: [How Render handles DDoS attacks](https://render.com/articles/how-render-handles-ddos-attacks)
- Render Free limitations: [Deploy for Free](https://render.com/docs/free)
- Django Axes: [Configuration](https://django-axes.readthedocs.io/en/stable/4_configuration.html), [Usage and privacy](https://django-axes.readthedocs.io/en/stable/3_usage.html)

No production security configuration was changed as part of this research update.
