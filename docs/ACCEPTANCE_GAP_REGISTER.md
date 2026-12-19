# RN Collective — Acceptance Gap Register (2026-12-19)

This register reconciles the handoff package v0.1 with the current main branch. It is a working audit, not a declaration that the pilot is ready. Recheck each item as implementation and end-to-end evidence evolve.

## Current verified baseline

- Repository: `codecreatewrite/rn-app`, branch `main`.
- CI must be checked against the latest commit; recent cohort-gating changes exposed failing legacy fixtures and reverse-URL issues, which are being corrected before treating the eligibility milestone as green.
- Learner features include curriculum browsing, published-question practice, saved/resumable sessions, personal review/progress, moderated question/resource submissions, announcements, profiles, opt-in directory, saved revision items, missed-question retry and topic progress markers.
- Admin provisioning includes a documented `bootstrap_admin` command with hidden password entry, Django password validation, explicit existing-account promotion and regression tests.
- Submission review uses a least-privilege `Content Reviewers` group. Reviewers can moderate without staff/admin status; superusers retain access. Assignment is documented in `docs/REVIEWER_SETUP.md` and covered by tests.
- Learner password reset is wired using Django's built-in time-limited token flow, neutral responses for unknown emails, login-page link and end-to-end tests. Local email is console-only; production delivery requires configured SMTP credentials and verified sender.

## High-priority gaps to close before pilot

| Requirement from handoff | Current finding | Next action / gate |
|---|---|---|
| Eligible-member registration and class access restriction | Shared invite-code registration assigns a single active cohort; learner area routes are guarded server-side; cohort administration is superuser-only. Registration and access tests exist. | Set production invite secret, confirm all CI passes, manually verify deployed registration and code rotation. The shared code is a gate, not identity proof; no email verification yet. |
| Password recovery | Reset routes, templates, token flow and tests now exist. Real email delivery remains provider/configuration dependent. | Configure and verify production email, sender identity, free-tier limits and delivery before pilot. |
| Student / reviewer / admin separation | Dedicated `Content Reviewers` group gates moderation; site superusers retain access. Reviewers need not have staff/admin status. | Verify reviewer onboarding/removal and production role assignment; add broader admin-operation boundaries as needed. |
| Current Class focus and NMCN preparation tracks | Track/subject/topic browsing exists, but owner-approved live class-focus controls and syllabus-backed NMCN content need end-to-end confirmation. | Do not populate official topics/weights without approved sources; implement focus controls after content/role model is settled. |
| Weekly activity reduction/pause during school exams | Owner-only Study Focus admin setting supports Normal, Light, and Pause Extras guidance. Learner dashboard displays supportive guidance; Pause Extras hides optional topic suggestions but does not block self-directed learning. | Confirm tests/CI; test owner changes guidance and learners see it on mobile; ensure no compulsory targets or guilt language. |
| Discussion / topic Q&A | No dedicated discussion/Q&A workflow found in current project URL/module inventory. | Build a small moderated topic discussion workflow as P0, or table scope adjustment for owner approval. |
| Resource provenance and rights | Current resource submission captures topic, type, URL, description and moderation status; source/author/edition/rights/access fields are not comprehensive. | Extend resource metadata and review screens; block publishing or distribution where rights are unclear. |
| Account suspension | Django Admin's Active flag is documented for suspend/reactivate; regression tests verify inactive accounts cannot sign in or access protected dashboard routes, and reactivation restores access without password reset. | Verify admin permission boundary and perform the same journey on deployed pilot environment; no dedicated suspension audit log yet. |
| Production resilience | Deployment blueprint exists; persistent upload storage and documented, tested backup/restore remain unverified. | Validate production config, health check, migrations, backup/restore and external/persistent storage before pilot. |
| Mobile-first end-to-end acceptance | Templates and feature tests exist, but a real small-screen user journey has not been demonstrated by CI. | Manual responsive testing on Android-sized viewport and fix navigation, forms, empty/error states and usability. |

## Owner decisions still open (do not silently assume)

1. **Class eligibility:** shared class code, admin verification, or another approved mechanism. Avoid open public enrollment to class content until decided.
2. **Reviewer powers:** dedicated review queue role is implemented; confirm which named academic reviewers may publish/return/reject content, and whether any need broader permissions.
3. **Resource storage:** link-only for pilot, or permitted file uploads with external/persistent storage and rights controls.
4. **Email/password reset:** route and tests are implemented; choose/configure provider and acceptable free-tier constraints. Never imply reliable email if SMTP is not configured and verified.
5. **Official content:** owner-approved class teaching sequence, current NMCN blueprint/source, question provenance and redistribution permissions.
6. **Discussion policy:** moderation, attribution, report/correction flow and what content can be public to the class.

## Working order

1. Resolve eligibility policy and finish auth/access security boundaries.
2. Complete weekly focus/workload controls and resource provenance.
3. Implement moderated topic Q&A/contributions.
4. Run acceptance journeys from registration through practice/review/progress, contribution/review/publication and admin operations.
5. Validate deployment, backups/restore, Android usability and pilot onboarding.

No feature is considered complete solely because its model, route or template exists. Require server-side permission tests and an end-to-end workflow.
