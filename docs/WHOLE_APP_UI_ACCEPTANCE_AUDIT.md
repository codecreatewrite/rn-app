# RN Collective — Whole-App Acceptance and Release Audit

Last refreshed: 2026-12-20  
Status: **draft candidate stack; not merged, not deployed, not pilot-ready.**  
Controlling scope: handoff ZIP v0.1 (PROJECT_BRIEF, MVP_SPEC, BUILD_PLAN, ACCEPTANCE_TESTS, CONTENT_MODEL, AI_GUARDRAILS, CLAUDE_INSTRUCTIONS).

## Candidate stack and exact validation

| PR | Purpose | Exact code head | CI / checks / CodeQL | State |
|---|---|---|---|---|
| #23 | Whole-app UI refinement, learner/reviewer/admin workflows, owner Current Class focus, current-class DB invariants, Dependabot Django-major guard, audit/decision docs | Base code head `668833d2e205963172488a337d180e8f619703ba`; latest docs head `8f0e61f92928a48debceec0e843b4cd4eb9ce155` | Code head: 248 tests, Django checks/fresh migration validation, CodeQL green. Latest docs head: Django CI, Django checks and CodeQL green (runs `50607890400`, `50607890414`, `50607890420`) | Draft, open |
| #30 | Production owner bootstrap docs + Resend recovery route + SQLite fail-closed admin bootstrap | `b161316f72df29c6547488641aee3ee4d807b06d` | 249 tests, Django checks/fresh migrations, CodeQL green (runs `50605708542`, `50605708602`, `50605708543`) | Draft, stacked on #23 |
| #31 | Seven compatible dependency updates on full candidate, Django remains 5.2 | `4b52cd0e0e6df5a3a00a28b445e1ee83b9d0af26` | 249 tests, Django checks/fresh migrations, CodeQL green (runs `50605879525`, `50605879510`, `50605879595`) | Draft, stacked on #30 |
| #32 | Canonical Topic↔Track membership so one topic can be shared across tracks without duplication | `68f0f70b86be19b21c52b2c5996c767d01f995fb` | 254 tests and CodeQL green (runs `50607501057`, `50607501100`); Django checks run `50607501123` still pending | Draft, stacked on #31 |
| #33 | Topic source provenance, review states, reviewer-only publish gate, correction/rejection/self-review denial, seed guide | `0dd8d27b555aec8012e3b18a98d08ef4c0d20c65` | Django checks/fresh migrations green (run `50608244812`); Django CI run `50608244764` in progress; CodeQL run `50608244744` pending | Draft, stacked on #32 |

PRs #24–#29 and #25–#28 predecessor variants were closed as superseded, not merged/deployed. Original Dependabot PR #5 included Django 6.1.4 and failed on the removed `CheckConstraint(check=...)` API; it must remain closed/superseded. The current dependency candidate keeps Django `>=5.2,<6.0` and upgrades seven compatible packages separately.

## Implemented candidate workflows

- Cohort/invite-gated learner registration and safe login/logout/recovery, inactive-account denial and admin account bootstrap.
- Track → subject → topic navigation, publication-aware topic and question practice, server-side correctness, rationale/source, session resume/history/retry, saved items and private progress.
- Owner-designated Current Class focus, constrained Admin selector, safe hide when unpublished/inactive, and database invariant allowing only one active Current Class track.
- Reviewer group is narrow; reviewer dashboard and review decisions, correction/rejection, audit, no self-review, publication gates for questions/resources/discussions and (in PR #33) topics.
- Topic source/origin metadata and source/objective gate; no unverified topic is auto-published.
- Resources are link/catalogue records with provenance and rights; unknown/restricted material stays unpublished, no unpermitted scans.
- Contributions, feedback, discussion/reporting, moderation, opt-in same-cohort directory, noticeboard, saved revision shelf, owner-only feedback inbox.
- Study focus Quick/Standard/Deep/Light/Pause; optional/no-guilt workload guidance, no public rankings.
- Login throttling (Axes) and secure production Django settings; Django uses direct Supabase PostgreSQL, not Supabase client APIs.
- Render Free production-owner provisioning documented from trusted local terminal, exact code and database target preflight; bootstrap command refuses SQLite unless explicit local-development flag.
- Resend HTTPS password recovery documented for Render Free; actual provider key/sender/delivery is not configured or tested yet.
- Shared-topic M2M and topic provenance/reviewer workflow remain stacked draft additions; include them before curriculum seed/import.

## Production hosting and database snapshot (read-only)

- Render service `rn-collective-app`: Free plan, Frankfurt, connected to `codecreatewrite/rn-app` branch `main`, auto-deploy on commit, health path `/health/`. Latest deployment reports live at baseline commit `7b73c7449ab9133d26d1cde22f11173f7c549e53`. No candidate PR has been deployed. Merging to main triggers a production deploy.
- Render environment key-name audit (values not read/exposed) shows Django/database/security/invite variables; no `RESEND_API_KEY`, `DJANGO_DEFAULT_FROM_EMAIL`, or SMTP variables. Production password-recovery email is unconfigured.
- Supabase project `dpcwukhetuosxmfuljaq`: `ACTIVE_HEALTHY`, PostgreSQL 17.12.0.010, eu-central-1.
- Read-only counts show zero rows in user, cohort, track, subject, topic, question, resource, announcement and discussion tables. No production owner account, curriculum or learner content exists. The deployed app is a functioning shell, not yet an academic pilot.
- Current deployed track table has no Current Class field; candidate migration adds it. Track table is empty, so no existing duplicate/inactive Current Class rows were found. Verify target, take a backup/export and inspect migration plan before live migration.

## Supabase API grants — security release gate

- Supabase `list_tables` reports 32 public Django tables with RLS disabled. Read-only SQL confirms `anon` and `authenticated` each have SELECT/INSERT/UPDATE/DELETE plus other privileges on all 32.
- Supabase Security Issues currently returns zero; prior review disabled Data API as mitigation, but the current Dashboard setting was not independently read in this turn. Reconfirm Data API remains disabled before pilot.
- If Data API is reenabled, this grant/RLS posture could expose learner/admin data and permit writes. No RLS or grants were changed. Do not blanket-enable RLS or run generated SQL without a designed/tested policy set; Django uses privileged direct Postgres and policies can break app access.
- Owner decision and unexecuted generated SQL are recorded in `docs/SUPABASE_API_GRANTS_RLS_DECISION.md`.

## Security and operational gates still open

- Axes W006: username-only lockout can be bypassed by rotating User-Agent/Cookie and can be abused to lock out a known username. Do not blindly trust the first `X-Forwarded-For`. Owner/operator must choose stronger protection or explicitly accept residual risk for a strictly limited invite-only test after proxy-boundary review. Options/recommendation in `docs/OWNER_DECISION_LOGIN_THROTTLING.md`.
- Reconfirm Supabase Data API disabled and decide defense-in-depth grant/RLS approach before any API exposure.
- Production email provider/sender setup and real end-to-end reset delivery/expiry/unknown-address test.
- Backup cadence, protected offsite copy and tested restore evidence. Supabase Free provider defaults are not a restore test.
- UptimeRobot/equivalent configured for HTTPS and `/health/` with alert recipient and incident owner. The health endpoint performs a read-only DB connectivity check; monitoring is not backup or guaranteed pause prevention.
- Named reviewer roster, academic source approver, initial curriculum scope/current 400L mapping, moderation primary/backup, domain/account ownership, incident responsibilities and pilot cohort/date/go-no-go.
- Secure first superuser creation against verified production Supabase PostgreSQL, then owner live sign-in and Admin journey.

## Academic content readiness

- Source docs inspected: handoff Content Model says do not invent subject list/sequence and avoid duplicate topics; `school_curriculum.txt` is extracted DELSU nursing curriculum including 400L/500L sections; the 122-page NMCN PDF is a compiled transcription/reference that notes omissions/cutoffs and excludes some DELSU 400-level material. Neither alone proves current official course sequence or mapping.
- A named academic approver must confirm course applicability, source edition/rights and initial seed scope. Topic source/reviewer gate and seed guide are in PR #33 (`docs/CONTENT_SEEDING_GUIDE.md`).
- No initial track/subject/topic/question/resource seed is imported into production. Content must be created as draft, sourced, reviewed and published through the reviewer workflow. Do not label content actual past RN exam questions without evidence.

## Owner hands-on acceptance still required

- Actual rendered Android/mobile visual review at 320–360 and 390–430 CSS px, landscape, keyboard, screen reader/focus, contrast/reduced motion, long text and loading/empty/error states. Candidate is not deployed; current live site is baseline.
- Full learner, reviewer and owner/admin role journeys, invite eligibility, password recovery email, practice/resume/review, save/history, contribution/resource/discussion moderation, privacy and permission denial.
- Verify migration/backup/restore, monitoring alerts, source/rights, reviewer/moderation ownership, initial content, production account and explicit pilot approval.

## Go-live rule

Do not merge the stack to `main`, deploy candidate migrations, distribute invite codes or onboard learners until owner decisions are settled and acceptance evidence is recorded. CI green is necessary, not sufficient.
