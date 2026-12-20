# Login protection — Render free-tier evidence and proposed implementation

Date: 2026-12-20
Status: Research / design record only. No production setting or database change.

## Owner requirement
The owner requires stronger brute-force and credential-stuffing protection before pilot. Current production candidate configuration remains Django Axes, five failed attempts and a one-hour cooloff keyed by username, with client IP deliberately omitted. Axes W006 is a real warning and remains visible.

## Verified hosting facts
- Render states all public web services receive automatic Cloudflare-backed DDoS protection. It protects network-level floods and filters some broad HTTP floods, but targeted Layer 7 attacks such as credential stuffing and login endpoint abuse still require application-level defenses.
- Render's DDoS guidance says requests pass through Cloudflare and Render load balancers; the app sees proxy IPs by default and Render advises reading `X-Forwarded-For` for the client IP.
- Render's free Key Value tier is $0, 25 MB and 50 connections, but is in-memory only. Restarts or maintenance clear counters. It can be a supplementary cache, not the sole authoritative security throttle unless a reset is explicitly treated as fail-open and accepted.
- Render's inbound IP rules for web services are available to Scale and Enterprise workspaces, not the free/Hobby plan. They cannot be our free-tier login defense.
- Render Free web services sleep after 15 minutes of idle, and a wake-up takes about a minute; UptimeRobot does not eliminate all cold starts or make the service production-grade.

## Source references
- Render DDoS protection: https://render.com/docs/ddos-protection
- Render explanation of application-level attacks and X-Forwarded-For: https://render.com/articles/how-render-handles-ddos-attacks
- Render free tier limits: https://render.com/docs/free
- Render Key Value: https://render.com/docs/key-value
- Render inbound IP rules: https://render.com/docs/inbound-ip-rules
- MDN X-Forwarded-For trust guidance: https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/X-Forwarded-For
- Django Axes configuration: https://django-axes.readthedocs.io/en/stable/4_configuration.html

## Security and privacy constraints
1. Never trust the first X-Forwarded-For address or any client-supplied proxy header by itself.
2. Do not turn on IP-based Axes account lockout without understanding shared-campus/mobile NAT collateral and the denial-of-service risk.
3. Do not retain raw client IPs in Django/Axes failure rows or application logs.
4. Avoid a free in-memory cache as the only counter store because restart/eviction can silently erase protection.
5. Do not hide or silence the Axes warning merely to make CI appear green.
6. Do not expose a public lockout-reset route. Owner reset remains a trusted operator task.
7. Rate-limit responses must not reveal whether a username exists; login and password recovery remain neutral.
8. Keep successful login access logging disabled unless the owner separately approves a privacy rationale and retention period.

## Proposed free-tier architecture (for implementation and staging validation)
- Retain Django Axes' username-level defense as a backstop, but review its failure limit/cooloff to reduce account-lockout abuse. Any change needs regression tests and owner-facing documentation.
- Add an application-level, shared-database rate limiter to the login POST path. It should use short fixed time windows, atomic counter updates, bounded rows and a scheduled/opportunistic expiry policy; do not depend on per-process memory.
- Use HMAC-SHA-256 pseudonymous keys for account and source-IP buckets, keyed by a dedicated environment secret or derived with a purpose-separated key. Never persist raw IP or raw username in limiter rows. HMAC is pseudonymization, not anonymization; restrict table access and expire counters promptly.
- Source IP parsing must be behind a small, unit-tested trusted-proxy boundary. Before production use, verify Render's live header behavior with a controlled staging request (normal header, spoofed header, multiple-address chain, absent/invalid header). If trust cannot be established, do not use IP as an authorization or lockout identity; fall back to account-side throttling and keep the unresolved risk explicit.
- IP throttling should reject excessive requests from a source without globally locking unrelated accounts. Account-side counters should trigger graduated delay or a challenge/recovery path rather than indefinite hard lockout where feasible.
- On limiter-store failure, fail closed for login with a brief retryable 503 (no auth attempt) rather than silently bypassing the control; test database outage and recovery behavior. Health checks must not depend on limiter storage.
- Use generic user-facing copy, 429 + Retry-After where supported, and safe server logs with no raw identifiers or passwords.
- Include tests for distributed/concurrent increments, threshold boundaries, window rollover, expiry, invalid/spoofed proxy headers, shared-NAT fairness, known-user lockout abuse, valid login after rate-limit expiry, neutral recovery responses and limiter DB outage.
- Add a manual pilot runbook and inspect metrics/records for retention and cleanup. Run the complete learner/reviewer/owner acceptance journeys after changes.

## Gate / next implementation
This evidence supports the owner-approved requirement for stronger login protection, but it does not prove the app's live proxy-header trust boundary. Implement the shared DB limiter and unit tests in a draft PR; keep IP extraction disabled until controlled staging verification. Do not deploy the change, alter production Axes thresholds, or onboard learners until staging and owner acceptance pass.
