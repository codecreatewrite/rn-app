# Initial Curriculum Content Seeding — Safe Onboarding Guide

## Current state
The live Supabase production database was read-only checked and currently has zero tracks, subjects, topics, questions, resources, cohorts or users. It is an app shell, not a seeded academic pilot.

## Source files available in this project
- `school_curriculum.txt`: extracted DELSU nursing curriculum/course outlines, including 400-level and 500-level sections.
- `NMCN_Curriculum_Logbook_and_Manual_Compilation.pdf`: 122-page compiled transcription/reference of General Nursing curriculum, logbook and procedure manual. Its own front matter records that it is a compilation of pasted source text, notes some cutoffs/omissions, and explicitly leaves out certain DELSU 400-level course materials.
- Handoff ZIP Content Model and Acceptance Tests remain the implementation authority.

## Required approval before import
1. Name the academic approver and trusted reviewer(s).
2. Confirm the exact current class/year and which DELSU course list is applicable (e.g. 400L courses) rather than assuming 500L or another level.
3. Confirm whether the NMCN reference is the right examination-preparation source and whether a more current official curriculum edition exists.
4. Confirm initial topic scope and course mapping; flag gaps and uncertainty instead of inventing a sequence.
5. Verify source title, issuing organisation, edition/date and page/course code wherever known. Do not guess missing metadata.

## Safe seed content

- Import only curriculum metadata and original/paraphrased topic outlines; do not bulk reproduce textbooks, procedure manual text, copyrighted question banks or scans.
- Each topic carries origin and source title/organisation/edition/year/page/URL/notes.
- New topics begin as draft and unpublished. Owner/admin sends them to academic review. A reviewer verifies source mapping, accuracy and at least one learning objective before publication.
- Shared learning units are one canonical Topic record with multiple Track memberships; never create a copy merely because a topic appears in both current-class learning and NMCN prep.
- Questions start as reviewer-authored or source-based drafts with provenance. Never label a question as an actual past RN exam item without documented evidence; unknown year/session stays unknown.
- Resources are link/catalogue records with access and rights metadata; no unpermitted scans or uploads. Unknown/restricted resources remain unpublished.
- Initial content should be small and useful: a confirmed current-class topic, a few reviewed NMCN topic outlines, a manageable set of documented practice questions and relevant permitted resource links.

## Publishing / pilot gate
A named academic approver and reviewer roster must be in place; source/rights and correction routes must be tested; all topics/questions/resources remain unpublished until reviewer approval. The first owner account must be securely created against the verified production Supabase PostgreSQL database before Admin content work is performed.

No seed data is currently imported into production. This guide does not imply source approval or launch readiness.
