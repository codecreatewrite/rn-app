# RN Collective — Acceptance Gap Register (2026-12-19)

This register reconciles the handoff package v0.1 with the current main branch. It is a working audit, not a declaration that the pilot is ready. Each item needs code evidence plus end-to-end acceptance where applicable.

## Current implementation baseline

- Repository: `codecreatewrite/rn-app`, branch `main`.
- Review audit changes are implemented at `c7d4822`; tracked initial migrations and fresh-database migration checks are in place. Immutable question snapshots were added in `3955a03` with regression coverage and full CI green; current main `ca1aa0a` has both Django checks and full test suite green.
- Learner flows include tracks/subjects/topics, published-question practice, saved/resumable sessions, answer review, personal progress, missed-question retry, saved revision items and topic progress markers.
- Question/resource/student-discussion submissions are review-gated; reviewer group is least privilege, superusers retain review access. Resource publication blocks missing, unclear or restricted rights status. Moderation records reviewer identity, decision and timestamp. Distinct approve/reject/needs-correction outcomes now exist for all contribution types; correction notes are required, visible only to the submitter, and contributors can edit/resubmit the same owned item back to review. Correction requests keep content unpublished; previous decisions remain in the generic audit trail. Latest CI at `e5e4494` failed one test because `templates/questions/my_submissions.html` shadowed the app template and omitted correction feedback; root template has now been fixed and visually polished in `a1c6cea`. Await CI confirmation.
- Account setup includes safe `bootstrap_admin`, invite-code/cohort enrollment, owner-only cohort administration, learner password reset routes, and account suspension through Django Admin Active status.
- Study Focus supports Normal, Light and Pause Extras guidance; pausing extras does not block self-directed learning.
- Render Blueprint includes invite-code secret prompt and HTTPS/session/CSRF secure flags.
- Tracked initial migration files exist for accounts (split into two initial steps for dependencies), curriculum, questions, practice and review. `docs/DATABASE_MIGRATION_RUNBOOK.md` documents safe fresh setup, one-time adoption of a pre-migration database, backup and recovery.

## Newly raised priority: visual design and usability\n\nThe owner reports that the live UI currently looks poor. Treat visual polish and usability as a first-class P0 acceptance stream, not a cosmetic afterthought. The handoff requires a responsive, lightweight Android-first experience with uncluttered dashboard, clear Current Class / NMCN tracks, readable practice and rationale screens, understandable progress, and useful loading/error/empty states. Current templates have inconsistent inline styling and duplicated template paths; the latest correction-feedback fix also addressed root-template shadowing. Before pilot, audit every learner and reviewer screen for consistent design tokens, spacing, typography, cards, status indicators, navigation, touch targets, responsive behavior and accessibility; test the whole journey on narrow mobile widths. Do not declare visual acceptance based on a single page. Initial shared design-system rollout is now in `templates/base.html`, and home, dashboard, login/registration, track list, subject/topic detail, member profile/directory, practice quiz/session review/history, saved revision items, question contribution/submissions and reviewer queue have been migrated to it. A first responsive rollout now covers core learner/reviewer journeys. This pass also migrated resource contribution, private resource submissions, discussion correction and private discussion submissions, password reset request/confirmation, and cohort eligibility-denial screens to the shared base layout. Keyboard focus, 44px primary touch targets and reduced-motion handling are in the base stylesheet. Topic resource listing and study library now expose expandable source/access and sharing-rights context for published resources; regression tests cover these learner-visible details. The Django Admin publication controls are being tightened so question/resource status cannot be changed directly to published outside the review workflow. Question admin approval now records reviewer identity, timestamp and generic audit decision; latest CI is pending. Django Admin still uses its standard interface and needs owner-flow/mobile acceptance rather than a separate custom admin skin. Narrow-screen and assistive-technology usability testing remains a manual acceptance step.\n\n## Newly implemented: question origin and provenance

Question records now distinguish documented actual past RN questions, lecturer/school mocks, reviewer-authored items, student submissions, AI-assisted drafts (not authoritative until independently verified), and other verified sources. Origin details, documented year/session/page and reference fields are captured, shown in the reviewer queue and practice, and preserved in immutable attempt snapshots. Model/form validation blocks the “actual past RN question” label without a source title and provenance details. This is a provenance guard, not a claim that the app independently verifies sources; reviewers must still inspect evidence and never invent missing details. Migration `questions.0003_question_origin_provenance` and regression tests are added. CI passed at `34abfe8` after updating legacy test fixtures to supply required origin fields.

## High-priority acceptance gaps

| Area | Current state | Required before pilot |
|---|---|---|
| Registration / eligibility | Shared invite code assigns the sole active cohort; learner areas guarded server-side; tests cover invalid/rotated codes, closed enrollment, active cohort and staff bypass boundaries. | Confirm CI after latest changes; manually test deployed registration, invite rotation and existing-member access. Code is a cohort gate, not identity proof; no email verification. |
| Password recovery | Django token reset flow, neutral unknown-email response and templates/tests exist. | Configure and verify actual production email, sender identity and free-tier delivery reliability. |
| Role separation | Content Reviewers group can review without staff/admin access; learners denied review actions; superuser-only cohort administration. | Confirm named reviewer onboarding/removal and test full admin/reviewer/member journeys. |
| Reviewer audit | Moderation records reviewer, outcome and timestamp across question/resource/discussion; optional decision note retained. | Latest audit tests must pass CI. Validate reviewer UX and keep reviewer roster limited to trusted academic members. |
| Curriculum / NMCN | Track/subject/topic browsing and shared topic model are present; no invented official scope or weighting. | Owner-approved current-class teaching sequence and authoritative NMCN scope/source are still needed before official content population. |
| Workload controls | Owner Study Focus supports Normal, Light and Pause Extras; optional dashboard suggestions hide during pause. | Verify on deployed/mobile learner view; retain no quotas, streaks, guilt or forced backlog. |
| Discussion / Q&A | Topic questions and replies pending moderation; published posts can be reported and hidden for re-review; server-side cohort access and reviewer actions tested. | Run full student→reviewer→classmate journey; owner to confirm final moderation, attribution and correction policy. |
| Resource rights | Source/access and rights declaration captured; review queue shows it; publication blocks unclear/restricted/missing provenance. Link-only does not authorize copying. | Review legacy resources; independently verify rights/source; contributor declaration alone is not proof. |
| Database schema evolution | Initial tracked migrations generated for accounts, curriculum, questions, practice and review. CI checks drift and applies migrations to a fresh DB. | For any pre-migration DB, take a verified backup and inspect schema; use `migrate --fake-initial` only for verified matching existing tables, then return to normal migrations. Validate restore before production use. |
| Production resilience | Render config and HTTPS security flags documented; health endpoint exists. | Verify real deployment, migrations, HTTPS, backup/restore, database persistence and incident recovery. |
| Visual design / usability | Existing templates use inconsistent minimal inline styles and duplicate template paths; owner explicitly reports UI looks poor. | Complete a coherent mobile-first design pass across dashboard, track/topic/library, practice/session review, progress, submissions and reviewer/admin journeys; validate accessibility and responsive behavior. Core screens and private correction/recovery journeys have received a coherent design pass, not whole-app acceptance. |\n| Mobile acceptance | Automated page/permission tests exist; no real Android-sized journey evidence yet. | Manually test registration, dashboard, practice/resume/review, contribution forms and reviewer queue on small screens. |
| Pilot content / rights | Submission and moderation mechanisms exist. | Owner-approved initial topic, question batch, explanations, source provenance and redistribution permissions required; unreviewed content must never appear authoritative. |

## Owner decisions still open

1. Reviewer powers and named academic reviewers: review queue is least privilege; confirm who may publish/reject and whether decision notes should remain optional.
2. Resource storage: current pilot is link-only; uploads require explicit approval, rights controls and persistent/external storage.
3. Password reset provider and reliable free-tier email delivery.
4. Approved class teaching sequence, current NMCN blueprint/source, question provenance and redistribution permissions.
5. Final discussion moderation, attribution and report/correction policy.

Class invite code and cohort gating were approved by the owner; production secret setup and deployed acceptance remain outstanding.

## Acceptance runbooks

- Manual cross-role and deployment checklist: `docs/PILOT_ACCEPTANCE_RUNBOOK.md`.
- Database migration/backup/restore procedure: `docs/DATABASE_MIGRATION_RUNBOOK.md`.
- Run these against the deployed candidate and record evidence before calling the pilot ready.
- No feature is complete solely because a model, route or template exists. Require server-side permission tests and a working end-to-end journey.

## Working order

1. Fix the latest correction feedback test and confirm CI green; continue cross-role acceptance and close reviewer/auth/access regressions.\n2. Treat whole-app visual redesign and mobile usability audit as P0 alongside end-to-end correctness.
2. Complete cross-role acceptance from registration through practice, contribution, moderation and admin.
3. Confirm official content sources and resource rights; populate a small reviewed starter library.
4. Verify production configuration, backup/restore, email, Android usability and pilot onboarding.
