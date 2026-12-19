# RN Collective — Acceptance Gap Register (2026-12-19)

This register reconciles the handoff package v0.1 with the current main branch. It is a working audit, not a declaration that the pilot is ready. Recheck each item as implementation and end-to-end evidence evolve.

## Current verified baseline

- Repository: `codecreatewrite/rn-app`, branch `main`.
- Latest confirmed CI success: discussion report hardening commit `e77769d` and discussion acceptance test commit `2b824b7` both passed Django CI and Django checks. Registration/invite lifecycle acceptance tests and Render Blueprint invite-secret wiring are now committed after that green baseline; their CI is pending at this register revision.
- Learner features include curriculum browsing, published-question practice, saved/resumable sessions, personal review/progress, moderated question/resource submissions, announcements, profiles, opt-in directory, saved revision items, missed-question retry and topic progress markers.
- Admin provisioning includes a documented `bootstrap_admin` command with hidden password entry, Django password validation, explicit existing-account promotion and regression tests.
- Submission review uses a least-privilege `Content Reviewers` group. Reviewers can moderate without staff/admin status; superusers retain access. Assignment is documented in `docs/REVIEWER_SETUP.md` and covered by tests.
- Learner password reset is wired using Django's built-in time-limited token flow, neutral responses for unknown emails, login-page link and end-to-end tests. Local email is console-only; production delivery requires configured SMTP credentials and verified sender.

## High-priority gaps to close before pilot

| Requirement from handoff | Current finding | Next action / gate |
|---|---|---|
| Eligible-member registration and class access restriction | Shared invite-code registration assigns a single active cohort; learner area routes are guarded server-side; only superusers bypass cohort checks and cohort administration is superuser-only. Registration and access tests exist. | Registration tests cover invite rotation (old code rejected/new accepted), closed enrollment while existing members retain access, fail-closed cohort conditions, and staff without cohort being denied learner-area bypass. Render Blueprint prompts for RN_CLASS_INVITE_CODE. Verify latest CI and manually test deployed registration/code rotation. The shared code is a gate, not identity proof; no email verification yet. |
| Password recovery | Reset routes, templates, token flow and tests now exist. Real email delivery remains provider/configuration dependent. | Configure and verify production email, sender identity, free-tier limits and delivery before pilot. |
| Student / reviewer / admin separation | Dedicated `Content Reviewers` group gates moderation; site superusers retain access. Reviewers need not have staff/admin status. | Verify reviewer onboarding/removal and production role assignment; add broader admin-operation boundaries as needed. |
| Current Class focus and NMCN preparation tracks | Track/subject/topic browsing exists; Study Focus guidance control is implemented. Owner-approved live class-focus controls and syllabus-backed NMCN content need end-to-end confirmation. | Do not populate official topics/weights without approved sources; implement focus controls after content/role model is settled. |
| Weekly activity reduction/pause during school exams | Owner-only Study Focus admin setting supports Normal, Light, and Pause Extras guidance. Learner dashboard displays supportive guidance; Pause Extras hides optional topic suggestions but does not block self-directed learning. | Confirm tests/CI; test owner changes guidance and learners see it on mobile; ensure no compulsory targets or guilt language. |
| Discussion / topic Q&A | Topic-specific class discussion now supports new questions and replies, held in review until approved; reviewer queue records reviewer/time, and member report/correction hides published posts for re-review. | Automated coverage now includes question-to-approval, pending replies, reply-to-pending-parent rejection, report hide/review state, POST-only report and ineligible-user restriction. Latest discussion test SHA `2b824b7` passed both workflows. Deployed pilot journey and final attribution/moderation policy still require owner acceptance. |
| Resource provenance and rights | Added a separate source/rights record for resource author/organisation, edition/date where known, source/access notes, declared rights status, reviewer and review timestamp. Submission captures these details; reviewer queue displays them; publish action blocks missing, unclear or restricted rights. Link-only remains a link and does not authorize copying. | CI pending for this change. Review existing legacy resources and add provenance before approving/publishing them. Verify source and rights assertions individually; do not treat a contributor's declaration as proof. |
| Account suspension | Django Admin's Active flag is documented for suspend/reactivate; regression tests verify inactive accounts cannot sign in or access protected dashboard routes, and reactivation restores access without password reset. | Verify admin permission boundary and perform the same journey on deployed pilot environment; no dedicated suspension audit log yet. |
| Production resilience | Render Blueprint now prompts for the private class invite secret and enables HTTPS redirect plus secure session/CSRF cookies. Persistent upload storage and documented, tested backup/restore remain unverified. | Validate production config (including HTTPS/cookie settings), health check, migrations, backup/restore and external/persistent storage before pilot. |
| Mobile-first end-to-end acceptance | Templates and feature tests exist, but a real small-screen user journey has not been demonstrated by CI. | Manual responsive testing on Android-sized viewport and fix navigation, forms, empty/error states and usability. |

## Owner decisions still open (do not silently assume)

1. **Class eligibility:** owner approved shared class code and cohort gating; production invite secret and manual deployed registration/code rotation acceptance remain required.
2. **Reviewer powers:** dedicated review queue role is implemented; confirm which named academic reviewers may publish/return/reject content, and whether any need broader permissions.
3. **Resource storage:** link-only for pilot, or permitted file uploads with external/persistent storage and rights controls.
4. **Email/password reset:** route and tests are implemented; choose/configure provider and acceptable free-tier constraints. Never imply reliable email if SMTP is not configured and verified.
5. **Official content:** owner-approved class teaching sequence, current NMCN blueprint/source, question provenance and redistribution permissions.
6. **Discussion policy:** baseline is cohort-gated, pre-publication moderation, student attribution, and a report/correction path; owner should confirm this remains the final policy before pilot.

## Acceptance execution reference\n\n- Manual cross-role and deployment journey checklist: `docs/PILOT_ACCEPTANCE_RUNBOOK.md`. It includes owner setup, invite lifecycle, student practice/review, question/resource moderation, Q&A, password recovery, mobile usability, HTTPS configuration and backup/restore. Run it against the deployed candidate and record evidence before calling pilot-ready.\n\n## Working order

1. Finish end-to-end auth/access and Study Focus acceptance, including deployed invite-code setup.
2. Verify resource provenance and rights workflow against CI and reviewer journey; remediate legacy resource records.
3. Implement moderated topic Q&A/contributions with the still-open discussion policy.
4. Run acceptance journeys from registration through practice/review/progress, contribution/review/publication and admin operations.
5. Validate deployment, backups/restore, Android usability and pilot onboarding.

No feature is considered complete solely because its model, route or template exists. Require server-side permission tests and an end-to-end workflow.
