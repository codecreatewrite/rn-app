# RN Collective — Acceptance Gap Register (2026-12-19)

This register reconciles the handoff package v0.1 with the current main branch. It is a working audit, not a declaration that the pilot is ready. Recheck each item as implementation and end-to-end evidence evolve.

## Current verified baseline

- Repository: `codecreatewrite/rn-app`, branch `main`.
- Latest reviewed application commit before this register: `733e9cbc20d76fb67698cd125ce41be0c9593516`.
- Django CI and Django checks both passed for that commit.
- Implemented learner features include curriculum browsing, published-question practice, saved/resumable sessions, personal review/progress, moderated question/resource submissions, announcements, profiles, opt-in directory, saved revision items, missed-question retry and topic progress markers.
- README was refreshed to accurately reflect this baseline and the handoff scope.
- Admin account provisioning now has a documented `bootstrap_admin` management command with hidden password entry, Django password validation, explicit existing-account promotion and tests. Latest commits' CI status must be confirmed before treating this as verified.

## High-priority gaps to close before pilot

| Requirement from handoff | Current finding | Next action / gate |
|---|---|---|
| Eligible-member registration and class access restriction | User model supports an optional cohort, but current URL surface has login/logout and no self-registration or eligibility verification flow. Content access is not yet shown to be cohort-gated. | Owner must choose the eligibility policy; then implement and test server-side enforcement. |
| Password recovery | Django auth validators are configured; password-reset route/email flow is not currently wired in project URLs. Local/deployment admin password reset is documented through `changepassword`, but this is not a learner self-service recovery flow. | Configure safe reset flow and email provider/limits, or explicitly decide pilot fallback. |
| Admin account creation/recovery | Stock `createsuperuser` is supported; the project now includes a secure bootstrap command and setup/recovery instructions. | Verify command tests in CI and demonstrate provisioning against the intended production database before pilot. Never elevate an account without verifying ownership. |
| Student / reviewer / admin separation | Review tools use Django staff/admin access; dedicated reviewer permissions/assignment workflow is not established in the reviewed surface. | Implement least-privilege reviewer role and tests; keep admin-only operations separate. |
| Current Class focus and NMCN preparation tracks | Track/subject/topic browsing exists, but owner-approved live class-focus controls and syllabus-backed NMCN content need end-to-end confirmation. | Do not populate official topics/weights without approved sources; implement focus controls after content/role model is settled. |
| Weekly activity reduction/pause during school exams | No weekly-focus model or pause/reduce controls found in the reviewed curriculum model/views. | Add configurable activity guidance and admin controls without quotas or guilt mechanics. |
| Discussion / topic Q&A | No dedicated discussion/Q&A workflow found in current project URL/module inventory. | Build a small moderated topic discussion workflow as P0, or table scope adjustment for owner approval. |
| Resource provenance and rights | Current resource submission captures topic, type, URL, description and moderation status; source/author/edition/rights/access fields are not comprehensive. | Extend resource metadata and review screens; block publishing or distribution where rights are unclear. |
| Account suspension | Cohort/user model reviewed does not include a clear account active/suspended workflow beyond Django's standard user active flag. | Add an admin-supported suspension path and verify access is blocked. |
| Production resilience | Deployment blueprint exists; persistent upload storage and a documented, tested backup/restore path remain unverified. | Validate production config, health check, migrations, backup/restore and external/persistent storage before pilot. |
| Mobile-first end-to-end acceptance | Templates and feature tests exist, but a real small-screen user journey has not been demonstrated by CI. | Manual responsive testing on Android-sized viewport and fix navigation, forms, empty/error states and usability. |

## Owner decisions still open (do not silently assume)

1. **Class eligibility:** shared class code, admin verification, or another approved mechanism. Avoid open public enrollment to class content until decided.
2. **Reviewer powers:** which named academic reviewers can publish/return/reject content, and whether they may manage users or curriculum.
3. **Resource storage:** link-only for pilot, or permitted file uploads with external/persistent storage and rights controls.
4. **Email/password reset:** provider and acceptable free-tier constraints; never imply reliable email if not configured.
5. **Official content:** owner-approved class teaching sequence, current NMCN blueprint/source, question provenance and redistribution permissions.
6. **Discussion policy:** moderation, attribution, report/correction flow and what content can be public to the class.

## Working order

1. Resolve the eligibility and reviewer permission gates.
2. Finish auth/access and security boundaries.
3. Complete weekly focus/workload controls and resource provenance.
4. Implement moderated topic Q&A/contributions.
5. Run the acceptance journeys from registration through practice/review/progress, contribution/review/publication and admin operations.
6. Validate deployment, backups/restore, Android usability and pilot onboarding.

No feature is considered complete solely because its model, route or template exists. Require server-side permission tests and an end-to-end workflow.
