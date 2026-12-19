# Owner Decisions and Content Review Direction

Updated: 2026-12-19

This document supplements (and does not replace) the original RN Collective handoff ZIP and its project specifications. The handoff remains the baseline for product scope and acceptance.

## Owner decisions / direction confirmed

### Learner participation in question quality
The owner wants the eligible class community to participate in quality review. Learners should be able to:
- Flag a question, answer key, explanation, source, or wording as questionable or incorrect.
- Give a quality rating / useful feedback on questions they have practised or reviewed.
- Suggest a correction or provide a reason and supporting source where possible.

Recommended safeguards:
- Learner feedback is a signal, not an automatic verdict or publication approval.
- Prevent duplicate/spam reports and make the report form specific enough to understand the concern.
- Keep the reporter's identity and any private moderation notes appropriately restricted.
- Authorized reviewers/editorial owners investigate reports and make publication decisions.
- A credible report can move published content into a re-review / temporarily cautionary state, but should not silently rewrite it or alter past practice records.
- Preserve question versioning, attempt snapshots, source/provenance, reviewer decision and audit history.
- Use aggregated quality signals carefully; do not let popularity alone determine correctness or curriculum importance.
- No public learner score leaderboard. Question-quality signals are distinct from personal learner performance.

The exact reviewer roster and appointments remain undecided. Build the role/permission model so reviewers can be appointed later without granting ordinary students administrative privileges.

### Academic source materials
The owner has supplied NMCN_Curriculum_Logbook_and_Manual_Compilation.pdf as a curriculum/practical reference and may later provide past questions and school materials.

The supplied compilation includes curriculum front matter, course outlines, procedure glossary, logbook material, practical manual contents, and supervised industrial training task inventories. Its own notes identify cut-off/transcription limitations and intentionally omitted source materials. Treat it as a useful source document, not automatically a complete, current, institution-approved or error-free authority.

Content workflow must:
- Record document title, edition/date/issuer if known, page or section, URL or physical-source details, provenance, rights/access status, review status and reviewer.
- Never invent missing source details or official examination weighting.
- Distinguish verbatim/faithful curriculum extraction, paraphrased study notes, newly authored practice questions, documented past questions, school mocks, and student submissions.
- Independently verify educational and clinical claims before publication.
- Respect copyright and redistribution restrictions; a source being online does not automatically make it free to reproduce.
- Allow the owner to provide past questions and school materials later, then assess provenance, rights, extraction quality and review requirements before importing or publishing.

### Discussion and moderation
The owner has not yet set a bespoke policy and authorizes sensible, conventional defaults. Implement and document a safe baseline, including:
- Respectful, learning-focused discussion; no harassment, bullying, threats, discrimination, spam, impersonation or deliberate misinformation.
- No patient-identifiable details, private medical records, passwords, or sensitive personal information.
- Report, hide/review, correction, warning and suspension pathways proportionate to the issue.
- Clear distinction between educational disagreement, a content accuracy report, and misconduct.
- Least-privilege moderator access and auditable decisions.
- A way to review or appeal significant moderation actions where practical.
- Do not make discussion content or reports public by default when they contain sensitive details.
- The owner may provide additional class-specific rules later.

## Developer autonomy
Continue building and testing without waiting for a named reviewer roster or final bespoke moderation policy. Use the safeguards above as the working default. Pause for owner input only when a material governance, privacy, academic-authority, rights, cost, or irreversible product decision cannot safely be made independently.

## Still pending
- Named reviewer appointments and final powers.
- Owner-approved authoritative source list / current school sequence.
- Actual past-question and school-material batches for ingestion and review.
- Production email sender/provider and real recovery delivery.
- Production domain, account ownership and operational responsibilities.
- Pilot moderation owner and feedback triage routine.
- Deployment, real-device Android acceptance, backup/restore evidence and final pilot sign-off.

## Release principle
CI success is necessary but not sufficient. Learner, reviewer and administrator journeys, source/rights checks, mobile usability, security, production recovery and pilot acceptance must be evidenced before the app is called pilot-ready or production-ready.