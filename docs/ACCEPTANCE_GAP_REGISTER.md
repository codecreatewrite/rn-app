# RN Collective — Acceptance Gap Register (2026-12-19)

This register reconciles the handoff package v0.1 with the current main branch. It is a working audit, not a declaration that the pilot is ready. Each item needs code evidence plus end-to-end acceptance where applicable.

## Current implementation baseline

- Repository: `codecreatewrite/rn-app`, branch `main`.
- Last previously confirmed green baseline was discussion acceptance SHA `2b824b7`. Registration lifecycle tests then exposed one test setup issue (the test posted to registration while still authenticated, and registration correctly redirected existing users to dashboard). Fixed at `d259ecf` by logging out before testing closed enrollment. Later reviewer tests and question-review audit changes are committed; CI for the newest commits is running and must be confirmed before declaring green.
- Learner flows include tracks/subjects/topics, published-question practice, saved/resumable sessions, answer review, personal progress, missed-question retry, saved revision items and topic progress markers.
- Question/resource/student-discussion submissions are review-gated; reviewer group is least privilege, superusers retain review access. Resource publication blocks missing, unclear or restricted rights status. Question review decisions now retain reviewer identity, decision and timestamp in an audit record.
- Account setup includes safe `bootstrap_admin`, invite-code/cohort enrollment, owner-only cohort administration, learner password reset routes, and account suspension through Django Admin Active status.
- Study Focus supports Normal, Light and Pause Extras guidance; pausing extras does not block self-directed learning.
- Render Blueprint includes invite-code secret prompt and HTTPS/session/CSRF secure flags.

## High-priority acceptance gaps

| Area | Current state | Required before pilot |
|---|---|---|
| Registration / eligibility | Shared invite code assigns the sole active cohort; learner areas guarded server-side; tests cover invalid/rotated codes, closed enrollment, active cohort and staff bypass boundaries. | Confirm CI after latest changes; manually test deployed registration, invite rotation and existing-member access. Code is a cohort gate, not identity proof; no email verification. |
| Password recovery | Django token reset flow, neutral unknown-email response and templates/tests exist. | Configure and verify actual production email, sender identity and free-tier delivery reliability. |
| Role separation | Content Reviewers group can review without staff/admin access; learners denied review actions; superuser-only cohort administration. | Confirm named reviewer onboarding/removal and test full admin/reviewer/member journeys. |
| Reviewer audit | Discussion decisions record reviewer/time; resource rights review records reviewer/time; question decision log now records reviewer, outcome and timestamp. | Latest audit tests must pass CI. Reviewers can record an optional decision note; actor, outcome and timestamp are retained across question/resource/discussion moderation. |
| Curriculum / NMCN | Track/subject/topic browsing and shared topic model are present; no invented official scope or weighting. | Owner-approved current-class teaching sequence and authoritative NMCN scope/source are still needed before official content population. |
| Workload controls | Owner Study Focus supports Normal, Light and Pause Extras; optional dashboard suggestions hide during pause. | Verify on deployed/mobile learner view; retain no quotas, streaks, guilt or forced backlog. |
| Discussion / Q&A | Topic questions and replies pending moderation; published posts can be reported and hidden for re-review; server-side cohort access and reviewer actions tested. | Run full student→reviewer→classmate journey; owner to confirm final moderation, attribution and correction policy. |
| Resource rights | Source/access and rights declaration captured; review queue shows it; publication blocks unclear/restricted/missing provenance. Link-only does not authorize copying. | Review legacy resources; independently verify rights/source; contributor declaration alone is not proof. |
| Database schema evolution | Initial tracked migrations generated for accounts, curriculum, questions, practice and review. CI checks drift, applies migrations to a fresh DB and runs tests. | For any pre-migration DB, take a verified backup and inspect schema; use `migrate --fake-initial` only for verified matching existing tables, then return to normal migrations. Validate restore before production use. |
| Production resilience | Render config and HTTPS security flags documented; health endpoint exists. | Verify real deployment, migrations, HTTPS, backup/restore, database persistence and incident recovery. |
| Mobile acceptance | Automated page/permission tests exist; no real Android-sized journey evidence yet. | Manually test registration, dashboard, practice/resume/review, contribution forms and reviewer queue on small screens. |
| Pilot content / rights | Submission and moderation mechanisms exist. | Owner-approved initial topic, question batch, explanations, source provenance and redistribution permissions required; unreviewed content must never appear authoritative. |

## Owner decisions still open

1. Reviewer powers and named academic reviewers: review queue is least privilege, but confirm who may publish/reject and whether decision notes are required.
2. Resource storage: current pilot is link-only; uploads require explicit approval, rights controls and persistent/external storage.
3. Password reset provider and reliable free-tier email delivery.
4. Approved class teaching sequence, current NMCN blueprint/source, question provenance and redistribution permissions.
5. Final discussion moderation, attribution and report/correction policy.

Class invite code and cohort gating were approved by the owner; production secret setup and deployed acceptance remain outstanding.

## Acceptance runbook

- Manual cross-role and deployment checklist: `docs/PILOT_ACCEPTANCE_RUNBOOK.md`.
- Run it against the deployed candidate and record evidence before calling the pilot ready.
- No feature is complete solely because a model, route or template exists. Require server-side permission tests and a working end-to-end journey.

## Working order

1. Confirm latest CI and close any reviewer/auth/access regressions.
2. Establish tracked migration strategy before production database use.
3. Complete cross-role acceptance from registration through practice, contribution, moderation and admin.
4. Confirm official content sources and resource rights; populate a small reviewed starter library.
5. Verify production configuration, backup/restore, email, Android usability and pilot onboarding.
