# RN Collective Pilot Acceptance Runbook

This manual runbook supplements automated Django tests and the acceptance criteria in the v0.1 project handoff. It is an execution checklist, not a claim that production has been accepted. Record environment, date, tester role, result and evidence for each journey.

## 0. Preconditions and safety

- Deploy a staging instance first where possible; do not use real student data in staging.
- Confirm Render environment includes a unique DJANGO_SECRET_KEY, DJANGO_DEBUG=False, correct DJANGO_ALLOWED_HOSTS, Supabase DATABASE_URL, private RN_CLASS_INVITE_CODE, DJANGO_SECURE_SSL_REDIRECT=True, DJANGO_SECURE_COOKIES=True and DJANGO_SECURE_HSTS_SECONDS=31536000 (one year; include-subdomains/preload stay off until domain configuration is verified). For password recovery on Render Free, configure `RESEND_API_KEY` plus a verified `DJANGO_DEFAULT_FROM_EMAIL` sender/domain; the app uses Django Anymail's Resend REST API backend when this key is present. SMTP on ports 465/587 is blocked on Render Free. Paid Render may use SMTP on 465/587; port 25 is blocked on all plans.
- Verify migrations complete and /health/ returns healthy.
- Create exactly one active Cohort for the intended class.
- Use approved, non-copyright-infringing sample questions and resources only.
- After production migrations, provision the owner against the deployed database/environment using the documented interactive `python manage.py bootstrap_admin --username OWNER_USERNAME --email OWNER_EMAIL` command. Render Free has no Shell/SSH/one-off jobs, so run this command from a trusted local terminal using the exact deployed commit and a private environment file with the Supabase production `DATABASE_URL` and matching Django settings. Follow `README.md` → **Creating the production owner on Render Free**; verify the connection host/database/user before creating the account. Do not accidentally create the account against local SQLite or another database.
- Use a unique owner email address so password recovery is not ambiguous. Bootstrap rejects an email already assigned to a different account, including case-only variants.
- If the intended owner account already exists, verify account ownership and active status first; use `--promote-existing` only as a deliberate one-time elevation. The command does not reactivate inactive accounts or change the existing password.
- Password entry and confirmation are hidden interactive prompts. Run in a terminal that supports secure prompts; do not pass the password as a command-line argument, environment variable, or chat message.
- Create one named Content Reviewer account. Reviewers should not receive staff/superuser privileges unless separately justified.
- Keep invite secrets, SMTP passwords, database credentials and reset links out of screenshots, chat logs and public issue reports.

## 1. Owner / superuser setup

- [ ] Owner can sign in at Django Admin.
- [ ] Owner can create/edit the pilot Cohort and Study Focus setting.
- [ ] Owner can set Normal, Light and Pause Extras guidance and see it reflected on learner dashboard.
- [ ] Owner can create tracks, subjects, topics, announcements and approved learning content.
- [ ] Owner can suspend a test account by disabling Active, and reactivate it without changing its password.
- [ ] Confirm owner-only admin functions are unavailable to an ordinary staff account and a Content Reviewer.
- [ ] Confirm failed-login audit data is visible only to the site superuser.

## 2. Invite registration and eligibility

- [ ] Public landing page and health endpoint are available without login.
- [ ] Registration with the current private invite code creates an account, assigns the active Cohort and logs the learner in.
- [ ] Registration with an invalid code does not create an account and does not echo the code.
- [ ] Duplicate email addresses are rejected case-insensitively, with no duplicate account created.
- [ ] Registration fails closed if the invite secret is blank or there is not exactly one active Cohort.
- [ ] Change RN_CLASS_INVITE_CODE in Render and redeploy/restart; confirm old code fails and new code works for new registration.
- [ ] Existing enrolled members remain assigned and retain access after invite-code rotation or enrollment closure.
- [ ] Unassigned, inactive-cohort and suspended accounts cannot access dashboard, study, practice, saved items, profile, directory or discussion actions.
- [ ] Confirm access restriction on direct URLs, not only by hiding navigation links.
- [ ] Document the limitation: a shared code is an enrollment gate, not identity verification; no email verification is implemented.

## 3. Student learning journey

Use one eligible test learner and a topic containing several published sample questions.

- [ ] Learner signs in and opens the class learning track, subject and topic.
- [ ] Unpublished topics/questions/resources are not exposed to learner routes.
- [ ] Learner starts a practice session, answers some questions and leaves before completion.
- [ ] Learner returns from dashboard/history and resumes the same in-progress session with answers retained.
- [ ] Learner completes the session and sees score and explanations.
- [ ] Learner opens review from completion/history/dashboard and can retry missed questions.
- [ ] Saved questions and progress markers persist for that learner only.
- [ ] A second learner cannot see the first learner's sessions, attempts, saved items or personal dashboard statistics.
- [ ] Progress language reflects actual sample size and avoids implying mastery from a small number of attempts.
- [ ] Pause Extras hides optional suggestions only; it must not prevent self-directed access to topics or create penalty language.

## 4. Question contribution and moderation

- [ ] Learner submits a question with source/provenance details; it remains pending and is not visible in practice.
- [ ] Learner can see their own submission status privately.
- [ ] Reviewer sees it in the review queue and can approve or reject via POST action.
- [ ] Approved question appears in the appropriate learner practice flow; rejected/pending question does not.
- [ ] Non-reviewer learner and ordinary staff account cannot access the review dashboard or moderation action.
- [ ] Reviewer identity/time is recorded where the model supports it.

## 5. Resource provenance and rights review

- [ ] Learner submits a resource link with author/organisation, source/access notes and declared rights status.
- [ ] Missing provenance, unknown/unclear rights and restricted status cannot be approved.
- [ ] Reviewer verifies the original source and actual license/permission; a contributor declaration alone is not treated as proof.
- [ ] Link-only resource remains an external link; no copyrighted content is copied or reuploaded.
- [ ] Approved resource shows provenance/access details in the learner library.
- [ ] Review action records reviewer and time.
- [ ] Audit any legacy resource records and add provenance before approving them.

## 6. Topic discussion / Q&A

- [ ] Eligible learner submits a topic question; it is pending and invisible to classmates.
- [ ] Reviewer approves it; published question is visible on that topic only.
- [ ] Learner submits a reply; reply remains pending until reviewed.
- [ ] A reply cannot be attached to an unpublished, rejected or cross-topic parent.
- [ ] Member report uses POST, hides the post and returns it to the review queue.
- [ ] Reviewer can re-approve after correction or reject; review metadata is updated correctly.
- [ ] Confirm the visible notice says student discussion is not official clinical guidance.
- [ ] Owner confirms attribution, moderation and escalation policy before inviting the full class.

## 7. Learner feedback and owner triage

- [ ] Eligible learner opens Feedback from member navigation and submits a bug, academic concern, resource/access issue or suggestion.
- [ ] Submission confirms success and remains private; another learner cannot read it or discover it through learner pages.
- [ ] Owner can open the owner-only Django Admin feedback inbox, search/filter feedback and update its status to Open, In progress or Resolved.
- [ ] Ordinary staff and Content Reviewers cannot access feedback records through Django Admin.
- [ ] Feedback form reminds learners not to include patient-identifiable information, passwords or private medical details.

## 8. Learner question-quality feedback and editorial re-review

- [ ] Learner completes a published question and opens its quality-feedback screen.
- [ ] Rating is clearly described as clarity/usefulness, not correctness or a popularity score.
- [ ] Learner can report wording, answer-choice, possible answer-key, rationale, source or outdated-content concerns and add details, optional correction and supporting source.
- [ ] Sensitive-data reminder is visible; report is private to the learner and authorized reviewers.
- [ ] Learner can view and update only their own report/status; another learner cannot discover it or see reviewer notes.
- [ ] Reviewer sees the report, investigates it, and either resolves with a reason or pauses the question for editorial re-review.
- [ ] Paused question is removed from practice and appears in the dedicated re-review queue; reviewer can return it to the standard review queue for final decision.
- [ ] Review action records reviewer, time and note. No report automatically changes the answer key or publishes a correction.
- [ ] Previously saved attempt/session snapshots remain unchanged when the question is paused or later edited.

## 9. Password recovery and account operations

- [ ] Password reset form responds neutrally for known and unknown email addresses.
- [ ] In staging with configured email delivery, reset message arrives at the account's address and token expires/invalidates as expected.
- [ ] Learner resets password and signs in with the new password; old password fails.
- [ ] Confirm sender/domain verification, API key or SMTP credentials, deliverability, provider free-tier limits and actual reset email delivery before relying on production email. On Render Free, test the HTTPS API backend; SMTP ports 465/587 are blocked.
- [ ] Suspend test account; it cannot login or use protected learner pages. Reactivate; existing password and account data still work.

## 10. Mobile and accessibility acceptance

Test in an actual Android browser and browser responsive viewport around 360–390 CSS px wide.

- [ ] Registration/login/reset forms fit screen, labels and errors are readable, and keyboard does not obscure submit controls.
- [ ] Dashboard, track → subject → topic → practice → review flow works without horizontal scrolling.
- [ ] Discussion and resource forms are usable on mobile; long content wraps safely.
- [ ] Buttons/links are easy to tap; keyboard focus is visible; headings and form labels are meaningful.
- [ ] Empty states, invalid form submissions, success messages and 403/404/405 responses are understandable.
- [ ] Test slow mobile connection and a sleeping Render free instance; Render Free sleeps after 15 minutes idle and can take about a minute to wake. First-load delay is communicated/accepted for the pilot; UptimeRobot monitoring does not remove cold starts or guarantee uptime.

## 11. Production resilience and go-live gate

- [ ] Confirm Supabase project is free-tier suitable, connection string is private and database is reachable from Render. Free projects use 500 MB database storage and may pause after a week of low activity; verify current limits and recovery steps before pilot.
- [ ] Export a Supabase Free database backup using the Supabase CLI, store it off-platform with owner-only access, and test restore to a non-production environment before collecting real learner data. Supabase Free has no automatic daily backups; backup frequency and restore evidence are owner-operated.
- [ ] Confirm restore preserves users, cohort assignments, content, attempts, saved items and review history.
- [ ] Confirm static assets load, HTTPS redirect, secure session/CSRF cookies and one-year HSTS are active; inspect `Strict-Transport-Security`, `X-Content-Type-Options`, `X-Frame-Options`, Referrer-Policy and Cross-Origin-Opener-Policy headers.
- [ ] In staging, submit five failed logins for one test username and confirm Axes blocks further login for one hour; test owner recovery with `python manage.py axes_reset_username <username>` from a trusted console only. Do not expose lockout reset as a learner-facing route.
- [ ] Confirm login failure records are owner-only, successful login audit is disabled, client IP is not retained, admin is not publicly shared, and secrets are not present in repository or logs.
- [ ] Set up UptimeRobot for the health endpoint, understanding monitoring does not prevent free-tier sleep or guarantee availability.
- [ ] Run all GitHub Actions checks against the final candidate commit and record the SHA.
- [ ] Owner signs off only after the student, reviewer and owner journeys all pass on the deployed candidate.

## Acceptance record

| Journey | Tester / role | Environment | Commit SHA | Result | Evidence / notes |
|---|---|---|---|---|---|
| Owner setup | | | | Not run | |
| Invite / eligibility | | | | Not run | |
| Student practice / review | | | | Not run | |
| Question moderation | | | | Not run | |
| Resource rights review | | | | Not run | |
| Discussion Q&A | | | | Not run | |
| Learner feedback / owner triage | | | | Not run | |
| Password recovery | | | | Not run | |
| Mobile usability | | | | Not run | |
| Backup / restore | | | | Not run | |
