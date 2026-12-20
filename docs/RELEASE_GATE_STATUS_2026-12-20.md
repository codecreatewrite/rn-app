# RN Collective release gate status — 2026-12-20

This is a factual checkpoint, not a declaration of pilot readiness. The handoff ZIP remains the acceptance authority. Automated tests are evidence for code behavior, not a substitute for owner and role-based end-to-end acceptance.

## Live application / infrastructure
- Render service: `rn-collective-app`, Free plan, Frankfurt, linked to GitHub `main`, auto-deploy on commit.
- Current live deploy: commit `b803dbe68ce3cd9e58e96835bbfe288c8fe71825`, status `live`.
- Render service state: not suspended, one instance, health path `/health/`.
- Render MCP returned no recent service error-level logs in the inspected window.
- Free tier sleeps after 15 minutes idle and cold starts; UptimeRobot is monitoring, not an uptime guarantee.
- No production deploy was triggered by the open draft PRs in this work session.

## Production database / users
- Supabase production project is ACTIVE_HEALTHY.
- Live read-only query: **0 accounts, 0 superusers, 0 staff users, 0 active users**. Owner bootstrap remains an owner/operator step; no account was created.
- No production cohort, course catalogue, approved questions/resources, announcements or learner records seeded.
- Critical Supabase access audit: 33 public tables have RLS disabled; anon and authenticated have broad privileges. Supabase security advisory warns these tables may be fully exposed to anon-key client roles. Data API dashboard state and actual HTTP reachability still need direct verification.
- Prepared public-schema RLS lockdown SQL is review-only and not executed. Confirm Render's exact Django DB role and rehearse in staging before any production database change.

## Current code-bearing work (draft, unmerged, undeployed)
- PR #37 curriculum heading extractor/reconciliation/source-readiness: latest head `02441e780e61ee92b2bfdaac61a488ede51525a1`; Django CI 263 tests passed, Django checks and CodeQL green.
- PR #39 privacy-aware database-backed login IP rate limiter: latest head `17b96bbfb0917e4a6ecb536ae1e6ca0f591a5015`; Django CI 272 tests passed, Django checks and CodeQL green. Feature and forwarded-header trust are disabled by default; controlled staging verification remains mandatory.
- PR #38 Render free-tier login protection evidence: Django CI, checks and CodeQL green; documentation only.
- PR #36 production Supabase access audit and prepared RLS SQL: current draft; Django checks and CodeQL green; Django CI still in progress at time of report.
- PR #35 content pipeline/schema/extractor baseline and PR #34 owner decision/content acceleration record remain open draft/review work.
- No new PR has been merged or deployed during this work.

## Curriculum / content
- Expanded provisional source inventory: 108 heading/table occurrences, 91 normalized course codes; 18 4XX-numbered codes.
- Reconciliation findings: 17 repeated codes, 8 codes with differing title variants, one DELSU-qualified heading, one blank-title heading.
- This is transcription inventory only; no verified current 400L semester/course scope, sequence, NMCN equivalence, exam weighting or official syllabus claim.
- The supplied NMCN compilation is a transcription with cut-off photographed text and explicitly omits DELSU 400-level course materials NSC 403, 404, 405 and 408.
- AI-assisted notes/questions may be drafted under owner-approved acceleration plan but must stay source-transparent, marked draft and awaiting academic review; no automatic publication or verified-content claim.

## Pilot-blocking gates
1. Verify Data API is off (or reviewed exposure model) and harden public DB access; confirm actual Render Django DB role, test direct app access, anonymous API denial, backup/restore and rollback.
2. Owner bootstrap the first production superuser using exact deployed code and a private verified Supabase connection; sign in to live Admin and confirm role boundaries.
3. Confirm current 400L official course list/outlines/semester and academic approvers; reconcile 4XX codes and source variants.
4. Obtain approved reference list and rights/provenance evidence for any past questions or excerpts.
5. Configure and test actual production password-reset email delivery through the approved provider; no successful delivery has been claimed.
6. Verify stronger login protection in controlled staging, especially Render XFF spoofing/chain handling, shared NAT fairness, threshold/expiry, DB outage and recovery. Do not enable production trust flags yet.
7. Complete manual owner/reviewer/eligible learner journeys, real small-screen Android visual/accessibility review, backup/restore rehearsal, moderation/feedback tests and pilot acceptance runbook.
8. Record owner acceptance and only then proceed to a closed pilot. Keep learner invitations and production content seeding blocked until gates pass.

## Current status
**Stable live release candidate; not pilot-ready.** Code changes are being developed and tested in drafts. Critical production DB access, first owner account, academic source/rights, email delivery, proxy trust and full end-to-end acceptance remain open.
