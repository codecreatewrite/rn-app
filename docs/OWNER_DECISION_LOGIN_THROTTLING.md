# Owner Decision Brief — Login Brute-Force Protection vs. IP Privacy

Date: 2026-12-20  
Status: Open release-gate decision; current implementation unchanged.

## Why a decision is needed

The current Django Axes setup locks on username alone after five failed attempts for one hour. It avoids retaining IP addresses and avoids trusting unverified proxy headers, but has two weaknesses:
- An attacker can rotate User-Agent/Cookie identifiers to avoid the limit (Django Axes W006).
- Anyone who knows a member's username can intentionally lock that member out for up to an hour.

This is not a green pilot gate simply because the automated tests pass.

## Options

| Option | Protection | Privacy / operational risk | Work required |
|---|---|---|---|
| A. Keep username-only (current) | Stops repeated attempts tied to one username/request identity; weak against rotation | Low retained IP data; known-username lockout abuse remains | Lowest; owner explicitly accepts residual risk, plus monitoring and reset playbook |
| B. Username + verified client IP | Stronger against request-identity rotation; can limit same-source abuse | Stores IPs in security records; shared campus/mobile NAT can cause collateral lockouts; only safe if proxy/origin trust boundary is verified | Verify Render/Cloudflare header behavior and origin access, set trusted client IP extraction, test shared IPs, define retention/access/reset |
| C. Edge/service rate limit plus username lockout | Can limit broad request abuse without relying only on Django identity values; may reduce DB-held IP history | Depends on provider feature/plan and correct configuration; users behind shared networks may still be rate-limited | Verify supported service/plan, configure and test rules, preserve account-specific recovery |
| D. Dedicated app-level limiter with privacy-aware short-lived counters | Fine-grained limits by account/IP and separate lockout/recovery policy | More code and storage/monitoring complexity; IP still transiently processed if used | Design, abuse tests, migration/operational runbook, retention and reset controls |

## Recommended direction (not applied)

Prefer B or C before pilot, after validating the real Render/Cloudflare proxy and origin path. Do not blindly trust the first `X-Forwarded-For` value, and do not switch to IP lockout without considering shared-network false positives and documented retention. If the proxy/origin trust boundary cannot be proven, choose a provider-backed rate limiter or a dedicated tested strategy rather than pretending the header is trustworthy.

## Owner decision required

Please choose whether to:
1. **Accept current residual risk for a closed, small invite-only test only** with explicit limits and a follow-up gate, or
2. **Require stronger brute-force protection before pilot** (recommended), in which case the implementation partner should verify provider proxy/rate-limit behavior and propose the safest concrete configuration before changing code.

No choice has been implemented here. Existing configuration and automated tests remain unchanged.