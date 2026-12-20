# RN Collective — Pilot Owner Decision Register

Date: 2026-12-20  
Status: preparation for owner acceptance; not a launch approval. Routine implementation decisions are already taken by the build partner. Items below need named owner/operator decisions or real-world setup.

## Settled by owner
- Free-first hosting route: Render Free + Supabase Free, with an external uptime monitor.
- No Telegram integration; use the existing WhatsApp group where community communication is needed.
- Class eligibility follows the approved cohort/invite recommendation; do not silently widen access.
- Current Class track/focus is owner-designated, never inferred from track name or a presumed curriculum sequence.
- No unsupported official RN exam labels, question weights or curriculum sequencing.

## Decisions / setup still required

| Gate | Recommended default | Owner action needed | Blocks |
|---|---|---|---|
| Trusted reviewer roster and authority | Start with a small, named set of trusted academic reviewers; grant only the Content Reviewers group, not staff/superuser | Provide reviewer names/accounts and confirm what they may approve; name a backup/revocation owner | Real learner content publication/pilot |
| Academic source and curriculum approval | Owner-designated academic approver confirms source and mapping for each topic; mark uncertainty; keep source/rights metadata and revision trail. Treat the uploaded NMCN PDF as a compiled reference transcription and school curriculum text as extracted material—not automatic proof of current official course sequence or equivalence | Name the person who validates NMCN/manual/DELSU curriculum alignment and question quality; confirm which 400L courses apply and approve initial seed scope | Sourced content acceptance / first learner experience |
| Community moderation | Named primary + backup moderator; reports handled promptly, harmful posts hidden while reviewed, appeal/re-review route documented | Confirm moderation owners and acceptable-use/report handling policy | Discussions/contributions pilot |
| Password recovery email | Resend HTTPS API on Render Free, verified sender/domain, private API key, then end-to-end delivery/expiry/unknown-address test; SMTP only if hosting permits | Owner creates/verifies provider account and sender, sets secret in Render, authorizes actual test mail | Learner self-service recovery / pilot |
| Supabase client API / table grants | Keep Data API disabled while Django uses direct PostgreSQL; before any re-enable, design least-privilege access and row-level policies or revoke unused anon/auth grants | Reconfirm Data API is disabled in Dashboard; choose whether to harden grants now or retain current disabled API gate; never run blanket RLS without matching policies | Security / privacy pilot gate |
| Login brute-force protection | Prefer stronger protection before pilot after trusted proxy/rate-limit review; do not blindly trust forwarded IP | Decide whether to require stronger protection now or accept current username-only residual risk for a strictly limited invite-only test. See OWNER_DECISION_LOGIN_THROTTLING.md | Security pilot gate |
| Production ownership and domain | Owner controls GitHub, Render, Supabase, email provider, domain/DNS and recovery contacts; least-privilege access for helpers | Confirm account ownership, MFA/recovery contacts, custom domain or retain Render URL, and who handles incidents | Long-term operation/handover |
| Backup/restore | Documented periodic DB backup with protected storage and a tested restore to a separate target; do not rely only on provider defaults | Choose backup cadence, storage/access owner and restore-test schedule; provide restore evidence | Pilot data safety |
| Monitoring / uptime | External UptimeRobot or equivalent checks the HTTPS app and /health/, with alert destination and clear cold-start expectations for Free plan. The current /health/ endpoint runs a read-only SELECT 1 against the configured database, so it checks DB connectivity as well as Django; verify monitoring reaches it reliably, but don't treat pings as guaranteed backup or pause-prevention service | Configure monitor, alert channel, who receives/acts on incidents, and expected response time | Operational readiness |
| Pilot scope and acceptance | Small, invite-only pilot with known limitations, feedback/report route, and no public scoreboards | Confirm cohort size, pilot dates, responsible support/moderation contacts, exit/rollback criteria and explicit go/no-go | Launch approval |

## Current environment observations

- Render service rn-collective-app is Free and auto-deploys the GitHub main branch on commit. Merging to main is a production deployment action.
- Latest Render deploy is live at baseline commit 7b73c7449ab9133d26d1cde22f11173f7c549e53; no candidate PR has been deployed.
- Read-only Render environment key-name audit found Django/database/security/invite variables but no Resend API key, verified sender setting or SMTP variables. Production recovery email is not configured.
- Read-only Supabase SQL confirms `anon` and `authenticated` each have SELECT/INSERT/UPDATE/DELETE and other table privileges on all 32 Django public tables while RLS is off. The prior mitigation was to disable Supabase Data API, and the current Supabase Security Issues check reports zero findings, but the Dashboard setting was not independently read in this turn. Reconfirm it is still disabled. If Data API is reenabled, this privilege posture could expose learner/admin data and permit writes; do not auto-run blanket RLS SQL or expose this app through Supabase client APIs without policy design.
- Render metrics returned only sparse CPU/memory samples and no HTTP request count/latency series in the checked range; this is not proof of sustained uptime or real user traffic.
- Read-only production DB check confirms zero tracks, subjects, topics, questions, cohorts, user accounts, published resources or announcements. The current production app is a deployed shell, not yet an academic content pilot. Initial curriculum seed and first owner account still need controlled creation.
- Candidate CI is green where stated in the acceptance audit, but visual/mobile accessibility, real role journeys, provider setup, backup restore, content rights and pilot governance still require hands-on evidence.

## Go-live rule

No merge to main, production migration, invite-code distribution or learner onboarding until the owner explicitly accepts the open decisions and the pilot runbook evidence is complete. This register is a working checklist, not an implied approval.
