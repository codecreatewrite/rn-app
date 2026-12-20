# Login IP rate limiter — draft implementation and staging gate

This branch adds a Django database-backed, HMAC-keyed request counter for the login POST endpoint. It is a draft control, not enabled in production.

## Default / production behavior
- `RN_LOGIN_RATE_LIMIT_ENABLED=False` by default.
- `RN_LOGIN_RATE_LIMIT_TRUST_X_FORWARDED_FOR=False` by default.
- No production environment variable has been changed.
- Existing Django Axes remains active (username lockout after five failures, one-hour cooloff).
- The new middleware returns a retryable 503 if explicitly enabled without the proxy-trust switch or if a request lacks a valid forwarded IP. It does not silently fail open.

## Draft limiter behavior
- Only POSTs to `/accounts/login/` are counted.
- Source-IP counters use a fixed 10-minute window and default limit of 120 requests per IP.
- The stored bucket identifier is a purpose-separated HMAC derived from the Django secret key, source IP and time-window number. Raw IP is not stored in the new table.
- Bucket rows expire after two windows and old rows are deleted opportunistically on login requests.
- Over-limit responses use 429, a Retry-After header, no-store caching and generic text that does not reveal the account name.
- If the database counter store errors, login is rejected with a retryable 503 instead of bypassing the protection.
- Counter storage is shared by all Render instances through the application database; it does not depend on per-process memory or a free volatile Render Key Value instance.

## Required staging verification before enabling
Render docs say the app is behind Cloudflare and Render proxies and recommend reading X-Forwarded-For, but the live chain and spoof-handling must be verified for this specific service before enabling trust. Use a staging copy and a test account only.

Test:
1. Normal request through the Render hostname with no client-supplied XFF.
2. Request with a deliberately forged XFF value from the test client; inspect which address the app receives in a safe test-only diagnostic (never log the raw address in production).
3. Requests with multiple XFF values and malformed/empty values.
4. Requests from separate network sources and from shared Wi-Fi/mobile NAT.
5. Repeated login posts from one source: threshold (default 120 per 10 minutes; override lower in isolated tests), 429, Retry-After and rollover.
6. A valid test login after the window expires.
7. Limiter database outage: login 503, no bypass; recovery after DB returns.
8. Confirm no raw IP, username or password appears in limiter rows, app logs or error logs.
9. Verify owner-only access to Axes and limiter data; ensure there is no public reset endpoint.
10. Run the full learner/reviewer/owner acceptance suite and security checks.

Do not set `RN_LOGIN_RATE_LIMIT_ENABLED=True` and `RN_LOGIN_RATE_LIMIT_TRUST_X_FORWARDED_FOR=True` on production until staging verifies the proxy boundary, shared-network fairness and owner acceptance. The feature is currently a code-bearing draft only.
