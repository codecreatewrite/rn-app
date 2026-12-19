# RN Collective — Acceptance Gap Register (2026-12-19)

This register reconciles the handoff package v0.1 with the current main branch. It is a working audit, not a declaration that the pilot is ready. Recheck each item as implementation and end-to-end evidence evolve.

## Current verified baseline

- Repository: `codecreatewrite/rn-app`, branch `main`.
- Django CI and Django checks have passed through the admin bootstrap and dedicated reviewer-role changes; recheck latest commit runs before release.
- Implemented learner features include curriculum browsing, published-question practice, saved/resumable sessions, personal review/progress, moderated question/resource submissions, announcements, profiles, opt-in directory, saved revision items, missed-question retry and topic progress markers.
- Admin account provisioning includes a documented `bootstrap_admin` management command with hidden password entry, Django password validation, explicit existing-account promotion and regression tests.
- Submission review now supports a least-privilege `Content Reviewers` Django group: group members can review without staff/admin status; superusers retain review access. Role assignment is documented in `docs/REVIEWER_SETUP.md` and covered by access tests.

## High-priority gaps to close before pilot

| Requirement from handoff | Current finding | Next action / gate |
|---|---|---|
| Eligible-member registration and class access restriction | User model supports an optional cohort, but current URL surface has no self-registration or eligibility verification flow. Content access is not yet shown to be cohort-gated. | Owner must choose eligibility policy; then implement and test server-side enforcement. |
| Password recovery | Django auth validators are configured; learner password-reset route/email flow is not wired. Admin password reset is documented via `changepassword`, but this is not learner self-service recovery. | Configure safe reset flow and email provider/limits, or explicitly decide pilot fallback. |
| Student / reviewer / admin separation | Dedicated `Content Reviewers` group now gates the review queue, while site superusers retain access. Reviewers do not need Django staff/admin status. | Verify reviewer onboarding/removal and audit production role assignment; add broader admin-operation boundaries as needed. |
| Current Class focus and NMCN preparation tracks | Track/subject/topic browsing exists, but owner-approved live class-focus controls and syllabus-backed NMCN content need end-to-end confirmation. | Do not populate official topics/weights without approved sources; implement focus controls after content/role model is settled. |
| Weekly activity reduction/pause during school exams | No weekly-focus model or pause/reduce controls found in current curriculum model/views. | Add configurable activity guidance and admin controls without quotas or guilt mechanics. |
| Discussion / topic Q&A | No dedicated discussion/Q&A workflow found in current project URL/module inventory. | Build a small moderated topic discussion workflow as P0, or table scope adjustment for owner approval. |
| Resource provenance and rights | Current resource submission captures topic, type, URL, description and moderation status; source/author/edition/rights/access fields are not comprehensive. | Extend resource metadata and review screens; block publishing or distribution where rights are unclear. |
| Account suspension | Django's standard user active flag exists, but a clear admin-supported suspension workflow and acceptance journey remain unverified. | Add/document suspension and verify learner access is blocked while preserving account data. |
| Production resilience | Deployment blueprint exists; persistent upload storage and a documented, tested backup/restore path remain unverified. | Validate production config, health check, migrations, backup/restore and external/persistent storage before pilot. |
| Mobile-first end-to-end acceptance | Templates and feature tests exist, but a real small-screen user journey has not been demonstrated by CI. | Manual responsive testing on Android-sized viewport and fix navigation, forms, empty/error states and usability. |

## Owner decisions still open (do not silently assume)

1. **Class eligibility:** shared class code, admin verification, or another approved mechanism. Avoid open public enrollment to class content until decided.
2. **Reviewer powers:** dedicated review queue role is now implemented; confirm which named academic reviewers may publish/return/reject content, and whether any need broader permissions.
3. **Resource storage:** link-only for pilot, or permitted file uploads with external/persistent storage and rights controls.
4. **Email/password reset:** provider and acceptable free-tier constraints; never imply reliable email if not configured.
5. **Official content:** owner-approved class teaching sequence, current NMCN blueprint/source, question provenance and redistribution permissions.
6. **Discussion policy:** moderation, attribution, report/correction flow and what content can be public to the class.

## Working order

1. Resolve eligibility policy and finish auth/access security boundaries.
2. Complete weekly focus/workload controls and resource provenance.
3. Implement moderated topic Q&A/contributions.
4. Run acceptance journeys from registration through practice/review/progress, contribution/review/publication and admin operations.
5. Validate deployment, backups/restore, Android usability and pilot onboarding.

No feature is considered complete solely because its model, route or template exists. Require server-side permission tests and an end-to-end workflow.
