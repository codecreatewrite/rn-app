# RN Collective — Whole-App UI and Accessibility Acceptance Audit

Status: audit plan and evidence checklist; not a claim of completed real-device acceptance.
Source basis: handoff `ACCEPTANCE_TESTS.md`, `MVP_SPEC.md`, and `BUILD_PLAN.md`; current repo template inventory and shared design layer.

## Non-negotiable acceptance
- Android-first narrow-screen layout; no horizontal page overflow (intentional nav/table scrollers are acceptable).
- A learner can identify class focus, NMCN preparation, a useful optional action, saved/resumable practice and progress without a crowded or coercive dashboard.
- Clear loading, empty, success, validation-error and unavailable-content states.
- Readable body text, headings and controls; touch targets comfortably usable; keyboard/focus order visible and logical.
- Labels and help text are associated with inputs; errors are understandable and announced; links/buttons have distinct purposes.
- Learner private data stays private; reviewer-only controls are not exposed to learners; Admin remains owner-only.
- No unreviewed question/resource/contribution is styled or described as authoritative.
- Reduced-motion preference is respected; color alone does not convey correctness/status.
- Real content length, long titles, translated/large text and small Android viewport do not break layouts.

## Recent UI implementation and automated evidence (not manual acceptance)

- Dashboard section shortcuts target actual dashboard content anchors; reviewer dashboard shortcuts target the real moderation/re-review queues. Automated tests cover their routes and empty-state visibility.
- Practice History describes the record as private, offers resume paths and communicates the optional/no-countdown time guide. Automated history UX tests cover core layout and guidance.
- Study Library search/filter and saved revision flows expose source/access/rights details and no-results states. Automated template checks cover core library controls.
- Partial quiz answers can be saved and resumed without triggering required-radio browser validation; the final answer-check action remains validated. Automated tests cover partial save, retained selections and retained time guide.
- Learner feedback form/history has privacy and sensitive-data guidance, ownership checks and status display. Question-quality feedback uses a rating fieldset/legend and describes ratings as clarity/usefulness rather than correctness.
- Django Admin includes an RN owner operations panel only for superusers; automated tests verify ordinary staff do not see owner controls. This does not mean real device/admin usability has been accepted.


- Study-track browsing, subject outline and topic study-guide screens received a dedicated visual hierarchy pass: connected-track framing, active-subject-only browsing and empty states, topic cards/actions, private practice-activity language with a clear no-mastery caveat, and more legible topic objectives/resources/contribution/navigation sections. Tests cover active-subject filtering, empty track state and the revised practice indicator. This remains template/CSS-level evidence; actual Android and accessibility acceptance is still open.

## Screen inventory — mark only after hands-on test
### Public and account
- [ ] Home/landing: purpose, cohort restriction and login/register actions are clear.
- [ ] Registration: invite/eligibility, validation and error recovery are understandable.
- [ ] Login: keyboard/mobile usability, throttling message and successful route.
- [ ] Password reset request, email delivery, token confirmation and completion.
- [ ] Eligibility-required / closed invite / suspended account screens are clear and non-leaky.

### Learner
- [ ] Dashboard: visually prioritized, concise, useful empty states; optional workload message never shames.
- [ ] Track list: two track identities and navigation clear; no invented official syllabus claims.
- [ ] Subject/topic details: objectives, resources and published questions easy to find.
- [ ] Practice: readable stem/options, radio selection, submit/next/resume controls, rationale timing, progress and exit behavior.
- [ ] Session review/history: snapshot, score, rationale and unfinished/completed state understandable.
- [ ] Progress: own data only; sample-size caveat and no mastery overclaim.
- [ ] Library/search/saved items: filters, no results, rights/access status and link behavior clear.
- [ ] Question/resource contribution and “my submissions”: pending/revision/rejected/approved status visible without suggesting pending content is published.
- [ ] Quality feedback: rating/report/correction/source fields usable; privacy and non-verdict warning visible.
- [ ] Discussion, replies, revision, report and my discussions: clear academic disagreement vs misconduct; safe empty/error states.
- [ ] Announcements, member directory and profile: opt-in/privacy settings and cohort boundary clear.
- [ ] Feedback form and feedback history: privacy, sensitive-data warning, status and validation.
- [ ] Logout and saved-state behavior.

### Reviewer and owner
- [ ] Reviewer queue: question/source/rights context readable; decision forms distinct and reason capture clear.
- [ ] Paused editorial re-review queue: why item is paused, return-to-review action and unpublished status clear.
- [ ] Resource/contribution/discussion review and audit trail: pending vs approved distinction consistent.
- [ ] Reviewer cannot reach owner-only user, cohort, invite or sensitive Admin records.
- [ ] Owner bootstrap, user suspension/reactivation, cohort code rotate/disable and content management are usable.
- [ ] Admin tables/forms and private feedback inbox usable at narrow widths; owner-only access verified.

## Device and journey evidence
Record candidate commit, browser/device, viewport, test account role, screenshots or issue links, observed result, severity and retest result.
- [ ] 320–360 CSS px narrow viewport; 390–430 px common Android viewport; landscape.
- [ ] Android Chrome with touch, soft keyboard, back navigation and slow network.
- [ ] Keyboard-only and visible focus; screen reader spot-check on key forms and quiz controls.
- [ ] Full eligible learner journey: register → login → dashboard → track/topic → practice → rationale/review → progress → contribute/report → logout.
- [ ] Full reviewer journey: login → submission/report → inspect source → request correction/resolve/pause → audit → learner-visible status.
- [ ] Owner journey: bootstrap/sign-in → invite configuration → reviewer/user management → publish reviewed content → suspend/reactivate → verify audit and access.
- [ ] Verify private data by attempting direct URL access as another learner, reviewer and suspended account.
- [ ] Confirm every error/empty/success state and long-content layout.

## Defect severity
- P0: access/privacy/security breach, data loss, impossible core journey, misleading answer/correctness.
- P1: key journey blocked, mobile layout prevents action, reviewer/admin workflow can strand or publish content incorrectly, major accessibility barrier.
- P2: confusing hierarchy, awkward responsive behavior, inconsistent styling, minor accessibility/usability friction.
- P3: cosmetic refinement that does not obstruct use.

## Dashboard visual refinement — PR #6 (2026-12-19)

- Dashboard hierarchy emphasizes the personal learning-space hero, primary track/library/history actions, optional next-step guidance, class-workload focus, private practice totals, subject progress, resumable sessions, recent activity and contribution/community pathways.
- Dedicated visual hooks style feature/guidance panels, stat cards, progress cards, resume cards and contribution cards. Narrow-screen styles stack card actions and reduce crowded multi-column layouts.
- Template retains non-coercive language: activity is private, study suggestions are optional, workload focus can pause extra study, progress is a guide rather than mastery, and no streak/compulsory target framing is introduced.
- PR branch: `ui-dashboard-acceptance-pass-2026-12-19`; CI at commit `0e40896176462c9163923d7318a61bc84b87d6a2`: Django CI **success**, Django checks **success**, CodeQL Security Analysis **success**. PR remains draft/unmerged pending rendered and hands-on inspection.
- Automated workflow evidence validates repository checks/security analysis only. It does not prove rendered-template visual quality, actual mobile usability, accessibility, or full learner/reviewer/owner journeys.


## UI implementation review stack — 19 Dec 2026

These are separate draft PRs, intentionally kept unmerged and undeployed while CI and review proceed. Automated checks are evidence for the branch commit only; none substitutes for hands-on visual, Android, accessibility or end-to-end acceptance.

| Pass | Scope | PR | Latest evidence | Status boundary |
|---|---|---:|---|---|
| Dashboard hierarchy and learning focus | Dashboard hero, key track/library/history actions, workload guidance, progress and private activity cards | [#6](https://github.com/codecreatewrite/rn-app/pull/6) | Django CI, Django checks and CodeQL were green on the recorded implementation commit | Draft; actual visual inspection still required |
| Practice quiz | Question readability, choice touch targets, optional time guide, result/empty/saved states and mobile submit actions | [#7](https://github.com/codecreatewrite/rn-app/pull/7) | Latest corrected head `b98eee820c54d35cba28b17dee4d0fd82c8968e0`: Django CI, Django checks and CodeQL green | Draft; real quiz/save/resume/review and Android acceptance still required |
| Account entry/profile | Login, class invite registration, recovery and profile form hierarchy | [#15](https://github.com/codecreatewrite/rn-app/pull/15) | Corrected current head `4bb3cf89926fd90e2c50cf4cb6005cba9a18c9ef`: Django CI, Django checks and CodeQL all **success**; earlier failed run was on stale head `302f7bd` | Draft; first-use journey, recovery delivery and Android inspection still required |
| Reviewer queue | Queue hierarchy, source/rights context, separated decision forms and empty states | [#9](https://github.com/codecreatewrite/rn-app/pull/9) | Corrected head `0bf2b8e01c176cacb7039acf6e46d4e026da58eb`: Django CI, Django checks and CodeQL green | Draft; reviewer workflow, stale actions, audit trail and narrow-screen review still required |
| Practice history, session review and saved revision | Private history cards, immutable answer/source review, saved topic/question/resource shelf | [#10](https://github.com/codecreatewrite/rn-app/pull/10) | Head `f8c27cddfa4e8fc8d2eed6fe6fc96760f6601cb4`: Django CI, Django checks and CodeQL green; added private-history regression test | Draft; long content, large saved lists, privacy and mobile acceptance still required |
| Contribution, reviewed library and feedback | Question/resource forms, correction/published/pending states, library search/filter/source disclosures, private feedback history | [#11](https://github.com/codecreatewrite/rn-app/pull/11) | Head `067320f329b50eca70be1fc7fd727ff829be261f`: Django CI, Django checks and CodeQL all **success** | Draft; contribution correction and rights acceptance still required |


| Cohort community, discussion and directory | Moderated topic discussion/replies, private submission tracker, noticeboard, opt-in directory and eligibility-help screen | [#16](https://github.com/codecreatewrite/rn-app/pull/16) | Head `56690ff524a9ee9cad012e389e5eced51280d872`: Django checks **success**; Django CI and CodeQL still running | Draft; discussion/report/revision and same-cohort opt-in acceptance still required |
| Study track, subject and topic navigation | Track cards, subject progress/activity, topic study hero/objectives/resource disclosures, previous-next flow | [#17](https://github.com/codecreatewrite/rn-app/pull/17) | Head `d7588cdf6b4f7dd3f13f3cdc74c0221d65b7b6d7`: workflows queued at audit update | Draft; full navigation and narrow-screen content acceptance required |

\n
| Global shell accessibility and responsive navigation | Skip-to-content link, stable focus target, notification region, keyboard nav focus, high contrast and mobile scroll affordance | [#19](https://github.com/codecreatewrite/rn-app/pull/19) | Head `6cebb303d24974f1820226ee332a07a7c906d9c6`; workflow run/check data not yet returned by GitHub at audit update | Draft; CI must be confirmed and keyboard/screen-reader/high-contrast/reduced-motion acceptance remains |


| Saved revision shelf | Private saved topics/questions/resources grouped with counts, empty states, open/remove actions and clear revision context | [#20](https://github.com/codecreatewrite/rn-app/pull/20) | Head `020614f0ac267debea59dc728e86aa404b134b50`: Django checks, Django CI and CodeQL in progress at audit time | Draft; verify private data, long question/resource text, mobile actions and save/remove end to end |
| Owner admin guide | Owner-only operations guide, management link hierarchy and responsive table in Django Admin | [#21](https://github.com/codecreatewrite/rn-app/pull/21) | Head `ffe5859bed65fc76620627c6b5df374d4649f1b4`; workflows pending | Draft; Django Admin responsive view and owner/admin operational journey need acceptance |

### Shared follow-up for every UI pass
- Review the full diff for accidental behavior changes, malformed markup, unsafe external-link behavior and class-hook/test coupling.
- Verify success, validation, empty, unavailable, denied and failure states.
- Inspect real Android Chrome at 320–360, 390–430 CSS px and landscape; test keyboard, back navigation, long content and slow network.
- Spot-check keyboard focus and screen-reader labels, errors, fieldsets, status and live feedback. Verify skip navigation and focus target; test high contrast and reduced motion.
- Run learner, reviewer and owner/admin journeys with role-specific accounts; attempt private URL access across roles.
- Keep each PR draft and do not deploy until code review, CI, owner approval and relevant acceptance evidence are satisfied.


## Consolidated whole-app UI candidate — PR #23 (2026-12-20)

- The screen-by-screen draft UI work is consolidated into [PR #23](https://github.com/codecreatewrite/rn-app/pull/23), based on main, to make owner review/merge manageable rather than requiring the full stack of separate draft branches.
- Integrated areas: dashboard, practice, account entry/profile/recovery, reviewer queue, history/review, contribution and library, private feedback/saved shelf, discussion/noticeboard/opt-in directory, track-subject-topic navigation, global skip navigation and owner Admin guide, plus public landing and eligibility boundary.
- Includes privacy protections for discussion attribution (opt-in display name or generic “Classmate,” never login username), access/privacy regression coverage, empty and pending moderation states, recovery privacy, global shell accessibility hooks and owner-configured current-class focus.
- Current consolidated head: `20e9f6fa72c5c2248332242f687c2301bb0d41dc`. Exact-head CI evidence: Django CI **success (246 tests; run 50588250723)**, Django checks and fresh migration validation **success (run 50588250710)**, CodeQL Security Analysis **success (run 50588250729)**.
- An earlier combined run exposed a duplicated test block, mismatched profile privacy assertion and missing focus-card insertion due to a template class-hook mismatch. These were corrected before the above exact-head green runs. This history is recorded to avoid treating an earlier red run as current status or hiding it.
- All component UI drafts (#6–#22) were closed as superseded by this integrated candidate; PR #23 is the single draft UI/current-focus review candidate. It remains unmerged and undeployed. Actual Android, keyboard/screen-reader, high-contrast/reduced-motion, rendered visual and role-based journey acceptance remain owner release gates.

## Current class focus feature — originally validated separately in PR #22, now integrated in PR #23

- [PR #22](https://github.com/codecreatewrite/rn-app/pull/22) first addressed the missing owner-configured current-class topic pointer independently of workload mode and optional suggestions; that validated implementation is now included in consolidated PR #23.
- It adds an explicit current-class track designation, owner-only published-topic selector, dashboard card, migration and regression/operational documentation. No topic is preselected or academic sequence inferred.
- Standalone head `79a5f5f829fb88757c672445167349d37c9fd9f9`: Django CI, Django checks and CodeQL all **success**. The feature is now part of #23 and is validated on the combined head above. Owner review, real visual acceptance, migration/deployment acceptance and class-topic/source confirmation remain open.

## New follow-up checks and operator safety — 2026-12-20

- Consolidated PR #23 audit record was refreshed on documentation head `bde528db2216aa9a92499df2155fb10c348f6081`. Exact-head Django CI (246 tests), Django checks/fresh migration validation and CodeQL all completed successfully: runs `50601183160`, `50601183284`, and `50601183167`. The code-bearing candidate remains the previously validated green head; this latest commit is documentation-only.
- PR #25 adds a database conditional unique constraint for the owner-designated Current Class track plus migration and regression test. Exact head `f0f9836145237811df710930dafd492d2df9ae16`: Django CI **247 tests passed**, Django checks/fresh migration validation and CodeQL green (runs `50603104850`, `50603104852`, `50603104861`). It remains draft and must be reviewed with PR #23, not independently merged/deployed. Before a live migration, check existing rows for multiple current-class designations.
- PR #26 clarifies first-owner provisioning on Render Free (no Shell/SSH/one-off jobs): run the interactive bootstrap command locally against the deployed Supabase PostgreSQL DB using the exact deployed code, a private environment file and preflight verification of host/database/user. It also aligns password recovery docs with Resend HTTPS API support on Render Free. Exact head `044c5dde1d57ac04c0ffd61dd77f300b5b304970`: Django CI, Django checks/fresh migration validation and CodeQL all green (runs `50603572292`, `50603572342`, `50603572283`). Docs do not create a production owner or prove real email delivery.
- PR #27 prevents accidental creation of the owner in local SQLite: `bootstrap_admin` now refuses SQLite by default unless `--allow-sqlite` is explicitly supplied for local development/tests. Regression test confirms refusal occurs before password prompt/account creation. Exact head `438046a5c4cf5de692d3075f77622807348c95a1`: Django CI **247 tests passed**, Django checks/fresh migration validation and CodeQL green (runs `50603526500`, `50603526484`, `50603526475`). Draft; review and merge as part of the candidate stack.
- PR #24 keeps Django major upgrades out of routine grouped Dependabot updates. Exact head `51b317c4118b60dc27da0aa484660608c3356377`: Django CI, Django checks and CodeQL all green (runs `50603148124`, `50603148152`, `50603148125`). The next generated Dependabot PR is still needed to confirm the policy behaves as intended.
- Login-throttling Axes warning W006 remains deliberately visible. Username-only lockout limits stored IP data but can be bypassed by rotating request identifiers and can be abused to temporarily lock out a known user. Do not trust the first `X-Forwarded-For` value for security without verifying proxy/origin trust. This remains a release gate requiring owner/operator risk decision and proxy-boundary validation; see `docs/LOGIN_THROTTLING_AND_TRUSTED_CLIENT_IP_REVIEW.md` and the decision brief `docs/OWNER_DECISION_LOGIN_THROTTLING.md` (options A–D, recommendation and explicit owner choice). No security configuration changed without that decision.
- All follow-up PRs remain open, draft, unmerged and undeployed. CI does not close the owner hands-on Android visual/accessibility, full role journeys, production email, backup/restore, content rights/source, reviewer/moderation ownership or pilot approval gates.

## Production bootstrap hardening and dependency review — updated 2026-12-20

- Consolidated draft PR #28 combines the Render Free/Supabase owner bootstrap runbook, Resend HTTPS recovery guidance and SQLite fail-closed bootstrap guard (PRs #26 and #27 were closed as superseded; neither merged/deployed). Exact head `a32aa971522d9f4cbaafad835f18d48e437ae86d`: Django CI **246 tests passed**, Django checks/fresh migration validation and CodeQL all green (runs `50604801277`, `50604801495`, `50604801275`). It does not create a live production owner or prove recovery email delivery.
- Draft PR #29 separates seven non-Django updates from Dependabot's failed Django 6.1.4 jump while keeping Django `>=5.2,<6.0`. It updates Gunicorn, WhiteNoise, psycopg, dj-database-url, python-dotenv, django-axes and django-anymail. Exact head `03eace5d29aa627df930fa2e9759ce20e48ff33d`: Django CI **223 tests passed**, Django checks/fresh migration validation and CodeQL all green (runs `50604922753`, `50604922709`, `50604922773`). PR #5 was closed as superseded, not merged/deployed. Review package release notes and obtain owner acceptance before merging.
- Dependabot PR #5 includes Django 6.1.4 and remains unmerged; its original Django check/test failure was due the removed `CheckConstraint(check=...)` API. PR #24 excludes Django major versions from grouped routine updates and passed all checks on its exact head. The next Dependabot-generated PR is still needed to verify the policy's real behavior.

## Dependency candidate validation — final status update

- Draft PR #29 (`03eace5d29aa627df930fa2e9759ce20e48ff33d`) now has exact-head checks all green: Django CI **223 tests passed** (run `50604922753`), Django checks/fresh migration validation success (run `50604922709`), and CodeQL success (run `50604922773`). It remains an unmerged main-based dependency-only candidate; package release-note/security review and owner merge acceptance are still needed.
- Draft PR #23 latest head `45b72736b7b200f406bba06745fb03c6b91f51c0` has exact-head Django CI, Django checks and CodeQL all green (runs `50605262647`, `50605262663`, `50605262671`). This remains the consolidated UI candidate, not a live release.
- PR #28 exact-head validation remains green (247 tests, checks/fresh migrations and CodeQL); the report's earlier 246-test note is the UI candidate baseline, not PR #28's 247-test bootstrap-guard candidate.
- The original handoff acceptance checklist is still the controlling end-to-end definition: role journeys, content/provenance/rights, privacy, workload settings, backup/restore, health checks and pilot evidence cannot be replaced by CI-only sign-off.

## Current consolidated stack — 2026-12-20 09:09 UTC

- PR #23 base candidate head `668833d2e205963172488a337d180e8f619703ba` includes UI/current-class focus plus the DB invariant migration and passed exact-head Django CI **248 tests**, Django checks/fresh migration validation and CodeQL (runs `50605638240`, `50605638186`, `50605638212`). Draft and unmerged.
- PR #30 stacks production owner bootstrap/SQLite guard and Render Free / Supabase runbooks onto PR #23. Exact head `b161316f72df29c6547488641aee3ee4d807b06d`: Django checks and CodeQL green (runs `50605708602`, `50605708543`); Django CI still running (run `50605708542`). Do not call integrated stack green until CI completes.
- PRs #25 and #28 are closed as superseded, neither merged nor deployed; their respective code/documentation is consolidated into #23/#30. PRs #26/#27 were also superseded earlier. Avoid merging any standalone predecessor.
- Owner login-throttling decision brief `docs/OWNER_DECISION_LOGIN_THROTTLING.md` now lays out four approaches and recommends stronger protection before pilot; no config change was made. The username-only Axes W006 risk remains open and requires an owner/operator choice plus proxy-boundary verification.
- Original handoff ZIP acceptance criteria still govern. Green automated checks do not close owner Android visual/accessibility, full learner/reviewer/admin journeys, production password-recovery email, backup/restore, content source/rights, moderation owner, reviewer roster or pilot approval.

## Validation update — integrated bootstrap stack

- PR #30 exact head `b161316f72df29c6547488641aee3ee4d807b06d` now fully green: Django CI **249 tests passed**, Django checks/fresh migration validation and CodeQL (runs `50605708542`, `50605708602`, `50605708543`). This remains a draft stack; no merge/deploy.
- PR #31 stacks the compatible non-Django dependency updates onto PR #30 so the full app is tested under the updated package set. Exact head `4b52cd0e0e6df5a3a00a28b445e1ee83b9d0af26`; checks are queued and not yet concluded.
- PR #29 was closed as superseded; its main-based dependency update had 223 tests green but did not validate all candidate UI/owner changes. PR #31 is the preferred full-stack check.
- The remaining visible Django Axes W006 warning and login-throttling owner choice remain open release gates. No change was made to current username-only lockout behavior. The consolidated owner decision register `docs/OWNER_PILOT_DECISION_REGISTER.md` captures reviewer roster, academic content authority, moderation, production email, security, ownership/domain, backup/restore, monitoring and pilot go/no-go decisions.

## Production hosting snapshot — 2026-12-20 09:11 UTC

- Read-only Render service inspection confirms service `rn-collective-app` is Free plan, Frankfurt, connected to `codecreatewrite/rn-app` branch `main`, auto-deploy on commit, health path configured as `/health/`. Latest deploy reports `live` at commit `7b73c7449ab9133d26d1cde22f11173f7c549e53`. This is the current baseline; no candidate PR has been deployed.
- Render environment key-name audit (values not read or exposed) shows `DATABASE_URL`, Django secret/host/debug/HTTPS cookie/HSTS settings and class invite key are present. No `RESEND_API_KEY`, `DJANGO_DEFAULT_FROM_EMAIL`, or SMTP variables were listed, so production password-recovery email is not configured yet. Keep this a pilot gate; the dummy backend avoids token leakage but cannot deliver mail.
- Render service auto-deploys main, so merging a PR into main triggers production deployment. Do not merge/deploy the candidate stack until the owner acceptance and release gates are deliberately closed.
- Public health endpoint could not be independently fetched through the available browser probe in this check; Render's deployment state is not a substitute for a real external HTTP/health probe.

## Production database content check — read-only, 2026-12-20

- Supabase project `dpcwukhetuosxmfuljaq` reports `ACTIVE_HEALTHY`, PostgreSQL 17.12.0.010 in eu-central-1.
- Read-only count query shows zero rows in `accounts_user`, `accounts_cohort`, `curriculum_track`, `curriculum_subject`, `curriculum_topic`, `questions_question`, `curriculum_studyresource`, `curriculum_announcement`, and `curriculum_topicdiscussionpost`. This confirms no production owner account, cohort, initial tracks/topics/questions or published learning content has been created. The current live deployment is a functioning app shell but not an academic-content pilot yet.
- Track table has no current-class designation field on the deployed baseline (as expected); candidate migration will add it. The track table is empty, so no duplicate/inactive current-class rows were found in the read-only check. Do not apply candidate migrations before owner acceptance and a verified backup/export.
- Source documents are now inspected: handoff Content Model says do not invent subject lists/sequences and avoid duplicated shared topics; school_curriculum.txt contains DELSU course outlines including 400L/500L; the 122-page NMCN PDF is a compiled transcription/reference that explicitly notes omissions/cutoffs and excludes some DELSU 400-level materials. These sources are not automatic validation that course mapping/current-year sequence is officially current. A named academic approver must confirm the initial seed and its provenance before publication.
- Supabase `list_tables` reports 32 public tables with RLS disabled. A read-only SQL grant check confirms `anon` and `authenticated` each have SELECT/INSERT/UPDATE/DELETE plus other table privileges on all 32 public tables. The project's Security Issues check currently returns zero; prior review disabled Supabase Data API to mitigate accidental client API exposure, but Dashboard setting was not independently read in this turn. Reconfirm Data API remains disabled before pilot. If API is reenabled, this privilege posture could expose learner/admin data and permit writes. Do not blanket-enable RLS or run the generated remediation SQL without a designed policy set; Django uses the privileged direct Postgres connection and RLS policies may break app access. Owner decision register captures this security gate.

## Shared-topic architecture follow-up — draft PR #32

- Handoff Content Model v0.1 explicitly requires that a topic can belong to both tracks without duplicating its canonical record. PR #23's base Subject→Track schema did not fully satisfy this.
- Draft PR #32 adds Topic↔Track M2M membership, backfills existing topics to their prior subject track, and updates track/subject/topic browse, practice, discussion, library, admin/current-class focus and progress queries to respect explicit memberships.
- PR #32 exact head `f64554a57b85f8a03802dadb7c41a59e0404849a`; Django CI is in progress (run `50607416617`); Django checks and CodeQL were queued/pending at last observation. Do not call it validated yet.
- Production curriculum tables were read-only checked and are empty, so no current production topic rows need backfill; still take a verified backup/export and inspect migration plan before any live migration.
- Include PR #32 before content seed/import so a shared learning unit is not copied into separate track records and split across progress/history/review.

## Curriculum content integrity follow-ups — draft PRs #32 and #33

- Draft PR #32 implements the handoff's canonical shared-topic rule with Topic↔Track membership and a data backfill. Exact head `68f0f70b86be19b21c52b2c5996c767d01f995fb`: Django CI **254 tests passed** (run `50607501057`), CodeQL green (run `50607501100`), Django checks/fresh migration validation still pending (run `50607501123`). Do not call full gate green until checks complete.
- Draft PR #33 adds Topic source metadata, explicit review states, owner/admin submission to queue, reviewer-only publication, source/objective gate, reviewer audit, correction/rejection and self-review denial. Exact head `aa5b0970e76a26435ecb3cd46dd72178e660dcfe`; exact-head CI checks are queued; no conclusion yet.
- These are necessary before importing the supplied school/NMCN content: do not create duplicate track copies or publish unverified curriculum outlines as learner content. Initial production content and first owner account are still absent.

## Current evidence boundary
Shared CSS and dashboard section/card redesign exist, with CI and template-level automated checks. This is not equivalent to a complete screen-by-screen audit or real Android, assistive-technology, production or cross-role acceptance. Keep those release gates open until evidence above is recorded.
