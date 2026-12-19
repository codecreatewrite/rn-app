# RN Collective — Acceptance Gap Register (2026-12-19)

This register reconciles the handoff ZIP v0.1 with the current `main` branch. It is an implementation and acceptance audit, not a declaration that the pilot is ready. Features require server-side tests and end-to-end role acceptance.

## Implemented baseline

- Repository: `codecreatewrite/rn-app`, branch `main`.
- Django modular monolith, tracked migrations, fresh-database migration checks, Render Blueprint and health endpoint.
- Eligible cohort registration uses a shared invite code; learner areas are guarded server-side. Cohort administration is owner-only. The code is a cohort gate, not proof of identity.
- Safe `bootstrap_admin` command, Django auth/password recovery routes, account suspension, and documented production SMTP setup.
- Two learning tracks, track/subject/topic management, shared topic structure, published question practice, answer rationale, saved/resumable sessions, review/history, personal progress, missed-question retry and saved revision items.
- Optional Quick/Standard/Deep practice, owner-controlled Normal/Light/Pause Extras study focus; no mandatory streak, quota, guilt reminder or forced backlog.
- Student question, resource and discussion contributions are review-gated. Reviewers are least-privilege group members and can approve, reject or request correction. Correction requires feedback; contributors can edit/resubmit their own correction-requested item. Review decisions retain reviewer, outcome, timestamp and note.
- Question origin/provenance categories and source details are captured and displayed. Actual past RN-question labeling requires provenance fields; the app does not independently verify claims. Question attempt snapshots preserve the question and provenance as seen during practice.
- Resource source/access and rights status are captured; publication blocks missing, unclear or restricted rights. Pilot resource model is link/catalogue-based; no uploads. A contributor declaration is not proof of permission.
- Topic discussion/replies are moderated; published posts can be reported and hidden for re-review.
- Eligible learners have a private feedback form for bugs, academic concerns, resource access issues and suggestions. Feedback is not exposed to classmates; the owner has a searchable, superuser-only Django Admin inbox where submitted content is read-only and status can be managed. Learners now see their own private feedback history and owner-managed status; automated tests cover ownership/privacy. No patient-identifiable details, passwords or private medical data should be submitted.
- Shared responsive base styling has been applied to core learner/reviewer screens and private correction/recovery/eligibility screens; shared mobile navigation now uses a horizontally scrollable link rail, and a malformed CSS shadow token was corrected; focus states, reduced-motion handling and primary touch-target sizing are in the base stylesheet. This is a progressive design pass, not whole-app or real-device acceptance.
- Django Admin user, cohort, curriculum, content, private learner records and Axes failed-login/access logs are superuser-only. Question publication through Admin is routed through a review action with audit; question/resource status fields are read-only to prevent direct publication bypass. Ordinary reviewers use the dedicated review queue.
- Authentication security includes Django Axes database-backed lockout after five failed attempts for username, one-hour cooloff, rolling attempt expiration, no successful-login audit logging and no client IP retention because forwarded headers are not trusted for rate limiting. Owner recovery is documented via the `axes_reset_username` management command. Broad tests use `config.test_settings` because Django's requestless `Client.login()` helper is incompatible with Axes request-required authentication; dedicated login-view tests explicitly re-enable and exercise Axes. Security headers include nosniff, clickjacking protection, same-origin referrer/opener and Render HTTPS redirect, secure cookies and one-year HSTS. HSTS subdomain/preload are intentionally off pending domain verification.
- GitHub CodeQL security-extended workflow and weekly Dependabot dependency/Actions update PRs are enabled. Updates are reviewed, not auto-merged.
- Registration rejects duplicate email case-insensitively. Opt-in class directory is filtered to active users in the signed-in learner's cohort.
- Learner dashboard received a responsive card/section redesign and an escaped-newline artifact and duplicate Feedback nav item were removed; template tests cover major sections and reviewer-only link visibility. Practice quiz uses accessible question cards/option controls and rationale sections; reviewer queue has separate responsive approve/correction/reject forms and source/rights context. Direct topic discussion URLs enforce active track/subject visibility; a stored-XSS regression test confirms member HTML is escaped.
- Practice quiz supports saving partial answers despite required answer controls, then resuming with saved selections and the selected optional time guide. The Save and resume action bypasses browser required-answer validation while final Check answers remains validated.
- Learner practice history and Study Library have clearer private-history guidance, search/filter/source/access/rights information, save-for-revision controls and explicit empty states. Dashboard shortcuts and reviewer queue shortcuts point to actual page sections and work queues.
- Learner quality feedback screen groups its rating choices under a visible fieldset/legend and keeps the non-verdict and privacy boundaries visible. Automated screen acceptance checks verify labeled fields and exclude other learners' report content.
- Django Admin owner operations panel is now rendered only for superusers. Ordinary staff can still reach Django Admin's generic index where Django permits it, but do not receive the RN Collective owner operations links; underlying sensitive model admins remain superuser-only.
- `docs/PILOT_ACCEPTANCE_RUNBOOK.md` and `docs/DATABASE_MIGRATION_RUNBOOK.md` document role setup, pilot flows, migration adoption, backup and recovery.

## Latest CI evidence (2026-12-19)

- Exact latest documentation commit `487b6d2` (`Record green CI evidence for reviewer workflow candidate`) has all three GitHub Actions workflows completed successfully: Django CI run `50521549207`, CodeQL Security Analysis run `50521549192`, and Django checks run `50521549126`.
- Its parent implementation commit `ff94a05` also passed all three workflows: Django checks run `50520723015`, CodeQL run `50520722650`, Django CI run `50520722572`. The reviewer status-transition fix and question/resource/discussion self-review regression tests are validated.
- Green CI confirms automated checks on this commit only. It does not replace deployment, real Android, SMTP delivery, backup/restore, content-rights verification or cross-role manual acceptance. Do not call the app pilot-ready yet.

## Login throttling and proxy-IP trust note (2026-12-19)\n\n- The current Axes username-only lockout deliberately avoids retaining/trusting forwarded client IPs. This protects against repeated guessing per account and reduces IP retention, but creates a potential account-specific lockout/availability abuse path. Axes emits W006 because username-only attempts can be evaded by rotating request identifiers.\n- Do not blindly switch to the first `X-Forwarded-For` value: the proxy trust chain must be verified first. Render's current guidance and MDN's forwarded-header security warning are captured in `docs/LOGIN_THROTTLING_AND_TRUSTED_CLIENT_IP_REVIEW.md`.\n- This is a documented risk/tradeoff, not a claim of mitigation. Pilot gate remains open until trusted-IP/edge/application rate limiting and account lockout abuse are tested and the owner accepts or mitigates the residual risk.\n\n## Acceptance gaps before pilot

| Area | Current state | Required evidence / owner input |
|---|---|---|
| Registration and eligibility | Invite-code cohort enrollment, closed/rotated code handling, server-side cohort gates, duplicate-email rejection and same-cohort directory privacy have automated coverage. | Manually test deployed registration, invite rotation, existing-member access and profile opt-in. Decide whether additional identity/email verification is needed; current code is not identity proof. |
| Password recovery | Token reset flow, neutral unknown-email response, automated tests and optional Django Anymail/Resend REST API backend. | Render Free blocks outbound SMTP ports 465/587; configure a verified sender/domain and API key for HTTPS email API (or choose a paid hosting/SMTP route). Verify actual delivery and recovery end-to-end. |
| Role separation | Learner/reviewer boundaries and superuser-only Admin access, including Axes login records, have automated tests. | Confirmed green through commit `95a4c36`; manually test owner, ordinary reviewer and eligible student workflows, including direct Admin URLs and private records. |
| Question review/provenance | Review queue, decision audit, origin categories and immutable attempt snapshots. | Validate source evidence and reviewer UX with a small real batch; never invent past-paper provenance. |
| Resources and rights | Source/access and rights metadata; restricted/unknown content blocked from publication. | Owner/reviewer must independently verify rights, access restrictions and source attribution. Physical items can be catalogued without scans. |
| Discussion moderation | Pending questions/replies, review/correction and report-to-re-review flow. | Owner to settle named moderators, attribution, report/correction policy; test student→reviewer→classmate journey. |
| Learner feedback | Private form, learner-owned history/status and owner-only Admin inbox; automated privacy/ownership tests. | Owner to review and triage feedback routinely; remind learners not to submit patient-identifiable or other sensitive information. |
| Curriculum / NMCN | Connected tracks and shared topics without unverified official sequencing or weighting. | Owner-approved current-class teaching sequence and authoritative NMCN scope/source needed before official content population. |
| Workload controls | Normal, Light and Pause Extras modes; pause does not block self-directed study. | Verify deployed/mobile behavior and retain the no-pressure design. |
| Admin usability | Standard Django Admin with owner-only data access and controlled publication actions. | Test owner bootstrap, cohort/invite configuration, content entry, moderation/audit and suspension; narrow-screen Admin usability remains unverified. |
| Visual and Android acceptance | Shared design system applied progressively; dashboard has a new section/card layout and automated template/navigation checks. | Audit every learner/reviewer screen, then manually test narrow Android widths, keyboard/focus, readability, empty/error states and complete registration→practice→review→contribution journey. |
| Database and resilience | Tracked migrations, migration checks, health route and documented recovery procedure. | Supabase Free is 500 MB, may pause after a week of low activity, and has no automatic daily backups. Set up off-platform CLI exports and test restore; verify Render deployment and DB persistence. For an existing unmigrated DB, inspect/backup first; use `--fake-initial` only if schema exactly matches. |
| Pilot content and rights | Workflow supports owner/reviewer-approved content; no unreviewed item should appear authoritative. | Owner-approved starter topic, question batch, explanations, source details and redistribution permissions required. |
| Security / abuse protection | Django Axes login throttling, sensitive log owner-only access, rolling failure expiry, secure cookies, HTTPS redirect, one-year HSTS, security headers, CodeQL and Dependabot are configured. | CI and CodeQL must pass; staging must verify five-failure lockout, username-only lockout and owner unlock/recovery, headers, HTTPS and HSTS. Production startup now refuses missing or development-fallback SECRET_KEY. Review Dependabot PRs before merging. |\n| Production configuration | Render Blueprint and HTTPS/session/CSRF/HSTS security flags documented. | Set production invite secret, confirm HTTPS and environment values, run Axes and app migrations safely, verify SMTP and monitoring. |

## Curriculum source update (2026-12-19)

- Owner supplied `school_curriculum.txt` and `NMCN_Curriculum_Logbook_and_Manual_Compilation.pdf` as working references. See `docs/CURRICULUM_SOURCE_INVENTORY_AND_MAPPING.md` for ingestion rules.
- School curriculum text appears to cover multiple programme levels; it is not yet confirmed as the exact current 400L sequence. Do not populate the active cohort syllabus from all extracted entries automatically.
- Keep school and NMCN/general nursing sources separate. Confirm programme, edition, current 400L courses and semester order; retain OCR uncertainty and source/rights metadata.
- Next content milestone: draft course catalogue and source-to-topic crosswalk, with uncertain entries held for verification. No question, answer or rationale becomes authoritative merely by appearing in a curriculum source.

## Owner decisions still open

1. Named academic reviewers and final reviewer powers/roster.
2. Resource uploads remain out of pilot scope unless storage, rights and persistence are explicitly approved.
3. Production email sender/domain and API key; Resend REST API is supported for Render Free, but owner must configure sender/domain verification and actual delivery.
4. Approved teaching sequence, NMCN source, question provenance and redistribution rights.
5. Final discussion moderation, attribution and report/correction policy.

The owner approved the cohort invite-code approach, no Telegram integration (WhatsApp group instead), and an entirely free-tier deployment approach. Production deployment, backup/restore and real Android acceptance remain outstanding.

## Acceptance runbooks

- Cross-role and deployment checklist: `docs/PILOT_ACCEPTANCE_RUNBOOK.md`.
- Database migration, backup and recovery: `docs/DATABASE_MIGRATION_RUNBOOK.md`.
- Use the checklists against the deployed candidate and record evidence before calling the pilot ready.

## Working order

1. Confirm feedback-history checks and full CI green; fix any failures.
2. Continue cross-role acceptance and audit private-data access and moderation paths.
3. Complete whole-app mobile/accessibility audit and real Android journey.
4. Obtain owner-approved content and rights; publish a small reviewed starter library.
5. Verify production email, Render deployment, HTTPS, backup/restore and pilot onboarding.

## Learner question-quality feedback workflow (2026-12-19)

- Learners can submit a 1–5 clarity/usefulness rating and a structured concern (wording, options, possible answer-key issue, rationale, source, currency or other), detail, optional suggested correction and supporting source for published questions. They can update one report per question; updates reopen the review queue. Reports are private to the learner and authorized reviewers.
- Reports do not automatically alter answer keys, publish edits, affect other learners' scores, or change past attempts. Reviewers can mark investigating, resolve with a reason (question remains as-is), or take the question out of practice for editorial re-review. That explicit action records reviewer/time/note and a ContentReviewDecision; historic attempt snapshots remain intact.
- Quality-feedback entry is protected by the cohort eligibility middleware; automated tests cover suspended-session and non-cohort access denial, as well as report ownership/privacy.
- Automated learner and reviewer tests are added. Awaiting latest CI validation and cross-role manual acceptance. Aggregate ratings are not presented as correctness or popularity rankings.

- Re-review lifecycle gap closed: a question escalated from learner quality feedback to `CORRECTION` now appears in a dedicated reviewer queue; an authorized reviewer can return it to the standard review queue, where it stays unpublished until final approval. This handoff has an audit entry and automated role/status tests.


## Whole-app UI/accessibility audit checklist (2026-12-19)

- Added `docs/WHOLE_APP_UI_ACCEPTANCE_AUDIT.md`, grounded in handoff acceptance tests, MVP specification and build plan. It inventories public/account, learner, reviewer and owner screens; defines P0–P3 UI defect severity; and records narrow Android, keyboard/screen-reader, full journey and cross-role privacy evidence requirements.
- This is a structured acceptance plan, not evidence that screens have passed. Existing shared CSS, dashboard redesign and template-level tests remain incremental design work only.
- Latest workflow evidence for commit `667174a`: Django checks run `50500482450` success and CodeQL run `50500482417` success. Django CI run `50500482458` is still in progress at this update; do not call this commit fully green until that run concludes successfully.
- New UI audit doc commit: `bb81865`. Its own workflow checks must be observed before recording it as verified green.


## Dashboard scroll usability improvement (2026-12-19)

- Learner dashboard now includes keyboard-accessible in-page shortcut links for personal progress, resumable practice, recent practice and contribution/community areas; target sections have stable IDs and scroll margin. This improves navigation through the long, information-rich dashboard without deleting acceptance-required features or forcing a new layout decision.
- Shared styling gives the shortcuts clear pill affordances and touch sizing; automated test asserts navigation labels and target IDs. Real Android/keyboard acceptance remains required.
- Commits: `d98f2fd` (template), `c9003e1` (styles), `e6a1778` (test).


## Account entry screen UI pass (2026-12-19)

- Registration and login templates were redesigned from compressed one-line markup into clear mobile-first intro/panel hierarchy, explicit account recovery and invite-code routes, and privacy/recovery guidance. Shared account-form styles improve field spacing, help/error readability and mobile submit behavior.
- Commits: `6fcc92e` registration content, `a673588` login content, `c08c075` account form styles, `8cca723` registration styling, `b6faee1` login styling.
- These are template/design improvements; live registration, login, error-state, keyboard and Android checks remain acceptance tasks. Latest workflow runs are pending/in progress and no claim of green is made for this commit series yet.


## Public landing and account entry UI pass (2026-12-19)

- Public landing page reorganized into a clearer hero, two-track cards, supportive-learning principles and educational-scope disclaimer. Wording follows handoff positioning and boundaries: not official NMCN, not clinical decision support, not a guarantee of exam success; no invented exam weights or official curriculum assertions.
- Added automated landing-page assertions for track names, invite/login paths, privacy/pressure principles, academic review and disclaimer. Registration/login received the previous mobile-first hierarchy and form spacing pass.
- Commits: `dbc810f` (landing page), `210ae7f` (styles), `baa9c38` (landing acceptance test).
- Automated workflows are currently queued/in progress for the newest commits; not yet certified green. Real public/account journey and Android screen testing remain required.

## Free-tier deployment constraints verified (2026-12-19)

- Render Free web services spin down after 15 minutes idle and can take about a minute to wake. They have no shell/SSH or one-off job support; UptimeRobot cannot remove cold starts or guarantee availability.
- Render Free blocks SMTP ports 465/587; port 25 is blocked for all plans. Production Django password recovery on Free hosting must use a provider HTTPS REST API, or the hosting/email plan must change.
- Django Anymail with Resend REST API support is now installed/configured as an optional path: setting RESEND_API_KEY selects anymail.backends.resend.EmailBackend; without it, configured SMTP remains supported, local development uses console email, and production without credentials uses a dummy backend to avoid leaking reset tokens in logs. Provider and sender verification are still owner/deployment tasks.
- Resend currently lists a free transactional allowance of 3,000 emails/month, capped at 100/day; verify current provider terms, sender/domain verification and actual delivery before launch.
- Supabase Free has 500 MB DB storage, may pause after a week of low activity, and does not include automatic daily backups. Backups must be manually exported off-platform and restore-tested.
- Official references are recorded in docs/DATABASE_MIGRATION_RUNBOOK.md. These constraints are operational release gates, not reasons to pretend free-tier hosting is production-grade.


## Dependency-upgrade CI evidence — 2026-12-19

- Dependabot commit `2d68f7900d` upgraded Django and exposed the removed `CheckConstraint(check=...)` keyword; Django checks run `50507890123` and Django CI run `50507889952` failed. CodeQL run `50507889964` passed.
- Compatibility was corrected in the model (`a946efca`) and migration (`eba3ad7040fda388ee3b6e1708be973fcece93c7`) using Django's `condition=` argument.
- Exact latest commit `eba3ad7040fda388ee3b6e1708be973fcece93c7` now has Django checks run `50508292678` success, Django CI run `50508292546` success (test job completed successfully), and CodeQL run `50508292534` success.
- This closes the dependency-upgrade CI gate for that commit only. Cross-role manual acceptance, real Android/mobile accessibility checks, production deployment/email/database backup-restore, and owner-approved pilot content/onboarding remain open. This is not pilot-readiness certification.

## Reviewer independence safeguard

- Reviewer self-review is a governance risk identified in the owner release-gate document. The submission review action now refuses a reviewer/admin's decision on their own question, resource, or discussion contribution; another reviewer must handle it. This guard is server-side and intended to preserve independent review. Automated regression tests currently cover own question/resource approval; full end-to-end reviewer roster, assignment, and owner governance acceptance remain pending.


## Case-insensitive registration email integrity — CI verified (2026-12-19)

- Added a database-level case-insensitive unique constraint on nonblank account email addresses, with a migration preflight that fails explicitly if existing duplicate emails are found rather than silently changing user records.
- Registration wraps creation in a transaction and catches a uniqueness race to return a safe field-level message instead of a server error. Tests cover case-insensitive database rejection, ordinary duplicate-email validation, and the IntegrityError race boundary.
- Regression test correction: the mocked race test now supplies a valid configured cohort invite code, so it reaches the save/IntegrityError branch rather than failing earlier on eligibility validation.
- Exact implementation commit `b92f7b3` has all three GitHub Actions workflows completed successfully on 2026-12-19: Django CI run `50524020255`, Django checks run `50524020261`, and CodeQL Security Analysis run `50524020287`.
- This verifies the automated code and migration checks on that commit only. It does not certify production migration execution, backup/restore, real email delivery, Android acceptance, approved starter content, or pilot readiness. Continue with whole-app cross-role acceptance and the release gates above.


## Render deployment source audit (2026-12-19) — release blocker

- The connected Render workspace contains a Free web service named `rn-collective` at `https://rn-collective.onrender.com`, configured for branch `main` with auto-deploy enabled and health check `/healthz`.
- Render's service configuration points to `https://github.com/codecreatewrite/rn-collective`, not this active build repository `https://github.com/codecreatewrite/rn-app`. The latest listed live Render deployment is commit `5d5d1a87b9ed8db12dea9bb1abf3201de8f0226e` from 2026-12-10, so it is not evidence that the current `rn-app/main` candidate is deployed.
- Do not silently repoint or replace a live service. Owner confirmation is required before changing Render's source repository or creating a replacement service. Until then, production deployment and deployed end-to-end acceptance remain open; the app must not be described as live on the latest build.


## Separate rn-app Supabase deployment and API exposure — 2026-12-19

- Owner approved a separate Supabase project named `rn-app`; project reference `dpcwukhetuosxmfuljaq`, Frankfurt region. Existing `rn-collective` project is left untouched.
- Render service `rn-collective-app` uses repository `codecreatewrite/rn-app`, and the owner reports adding its `DATABASE_URL` secret. Live app logs show recurring `GET /health/` responses with HTTP 200.
- Supabase inspection confirms Django's 32 public-schema tables exist and the project migration table contains 44 applied Django migrations. GitHub Actions on the current repo head `6720aa0`: Django CI `50524336686` success, Django checks `50524336680` success, CodeQL `50524336640` success.
- Critical security gate: Supabase security lint reports RLS disabled on all 32 public tables. Live SQL privilege inspection also confirms `anon` and `authenticated` have broad table privileges (including read/write/DDL-like grants) across Django's public schema, and `public` schema usage is granted to those roles. This is a serious Data API exposure risk for student records and application internals; no exploitation was attempted.
- Do not apply blanket RLS with no policies: Django is the sole app layer and uses a direct trusted database connection; Supabase Auth is not the app's user identity system. Enabling RLS alone could block API access but may produce confusing linter results and future access issues. Recommended owner-reviewed mitigation is to disable Supabase Data API for this project if it is not needed, or revoke Data API role privileges on the Django tables/schema, verify direct Django DB access and migrations still work, then audit all schemas and privileges. If API access is ever required, design table-specific RLS and grants first; do not expose Django learner data directly through Supabase client APIs.
- Owner approval is required before changing Supabase Data API settings or grants. Until mitigated and verified, do not onboard learners or store sensitive production records. Link: https://supabase.com/docs/guides/database/secure-data
- Render Free sleeps after inactivity; Supabase Free may pause and has no automatic daily backups. Off-platform backup/export and tested restore remain release gates.


## Whole-app UI implementation stack update (2026-12-19, draft review only)

- UI passes are open as draft PRs #6–#13: dashboard, practice quiz, account entry/profile, reviewer queue, practice history/session review/saved revision, contribution/library/feedback, cohort directory/noticeboard/discussion/recovery outcomes, and public landing/eligibility/owner Admin guide.
- The latest stacked implementation for contribution/library/feedback (PR #11 head `067320f`) passed Django CI (226 tests), Django checks and CodeQL. Practice #7 and reviewer #9 corrected heads also passed all three workflows; history/review/saved shelf #10 passed all three workflows.
- PR #12 community/privacy/recovery pass head `029c988b781711a583c3038f03302e542e1c0fea` passed Django CI (229 tests), Django checks and CodeQL. PR #13 public/eligibility/Admin implementation head `73e3ec2150dbc09776e6edaeb0917b0c11a658bc` passed Django CI (231 tests), Django checks and CodeQL after correcting an inherited test newline issue. The latest documentation-only audit commit has fresh workflows to observe before its own verification is recorded.
- All active candidates remain draft, unmerged and undeployed. PR #14 is the combined CI candidate on top of PR #12; verify its exact latest head before any acceptance. No real visual/Android, keyboard/screen-reader, SMTP recovery delivery, role-by-role or production acceptance is claimed. See `docs/WHOLE_APP_UI_ACCEPTANCE_AUDIT.md` for the screen inventory, exact PR evidence and manual checks.
- Owner's next acceptance work should begin only after the draft stack is stable: inspect current candidate screens on Android at 320–360 and 390–430 CSS px, test keyboard/focus/long content and empty/error states, then perform complete learner, reviewer and owner journeys with privacy/access-denial checks.

## Live deployment and release state

- The candidate is deployed at https://rn-collective-app.onrender.com and health endpoint returns 200; database persistence and migrations are verified by the live Supabase project inspection. This confirms deployment connectivity, not full pilot acceptance.
- Current remaining major gates: Supabase Data API/grant hardening (owner approval), off-platform backup + restore test, production password-recovery email delivery, full cross-role/manual mobile acceptance, reviewer roster, approved curriculum and source/rights-cleared starter content.
