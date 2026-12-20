# RN Collective — Curriculum Content Pipeline & Review Workflow (v1)

## Source basis and limits
This pipeline operationalizes the project's `CONTENT_MODEL.md` and `AI_GUARDRAILS.md`: two learning tracks (Current Class Learning and NMCN Examination Preparation), reusable topics, source/provenance and rights tracking, version history, review states, and no AI auto-publication.

The DELSU source supplied to the project is a transcription of curriculum images, not an independently verified official curriculum. The NMCN compilation is a reproduced study reference and explicitly omits DELSU 400-level course materials NSC 403, 404, 405 and 408. Machine-readable inventories must therefore remain **provisional catalogues**, not validated course maps.

## Pipeline
1. **Inventory:** capture exact course codes/titles and source location; retain repeated/conflicting title variants instead of silently reconciling.
2. **Academic mapping:** approver confirms active class, semester, course list, objectives, topic sequence and links to NMCN track. No code-only or AI-inferred equivalence.
3. **Batch drafting:** create original topic notes and original practice questions using the batch schema. AI-origin records stay `ai_assisted_draft` + `draft`; include objectives, answer rationale, distractor explanations, source basis and uncertainty.
4. **Automated quality checks:** validate required fields, option count, answer index, source locator integrity, prohibited provenance claims, duplication, rights and safety flags.
5. **Human review:** academic reviewer checks accuracy, alignment, completeness, clarity, exam relevance, citations/locators and clinical safety. A separate reviewer is strongly preferred for safety-critical items.
6. **Publish:** only approved records are visible as reviewed learning content. Preserve version and reviewer/date; corrections create a new version or superseding record.
7. **Learner feedback:** allow inaccurate/unclear/outdated/unsafe reporting; route to moderation queue. Reports never auto-change approved content.
8. **Maintenance:** track stale sources, unanswered feedback, reviewer backlog and coverage gaps; re-review on source or curriculum changes.

## Review rules
- Never invent textbook editions, page numbers, source quotations, exam rules, course sequencing or question provenance.
- Never label content as actual past NMCN/RN exam material unless its source and redistribution rights are documented.
- Clinical/procedure/medication/emergency content is safety-critical: no fabricated doses, protocols, contraindications or procedural steps. Use approved references and qualified review; unsupported details must be withheld or flagged.
- A resource may be catalogued with access instructions without uploading copyrighted scans.
- Student performance stays private; learner feedback is separated from score history.
- Batch size is flexible: smaller batches for high-risk content; larger batches for low-risk foundational topics, with item-level review before approval.

## Batch conventions
- One record per topic note or coherent question set.
- Keep shared topic content single-source; tag both tracks where approved instead of copying.
- IDs stable and human-readable, e.g. `DELSU-NSC-401-topic-<slug>-v1`; IDs do not assert academic mapping.
- Source locator is exact, such as source filename plus page/line, only when present.
- `source_basis` distinguishes owner curriculum from supplementary/general knowledge.
- Use `catalogue_only` rights when a record points to a book/site but does not redistribute its content.
- Create original notes/questions; avoid long reproductions of protected source material.

## Content release gates
| Gate | Required evidence | Owner/reviewer |
|---|---|---|
| Curriculum mapping | Confirmed course/semester/topic/outcome map | Owner or delegated academic approver |
| Source & rights | Source basis recorded; redistribution status resolved | Submitter + reviewer |
| Quality | Clear objective, correct answer, rationale, distractor review, no fabricated citations | Academic reviewer |
| Clinical safety | Approved reference grounding + qualified review for safety-critical claims | Qualified academic/clinical reviewer |
| Publication | Approved status, reviewer identity/date, version | Authorized reviewer |
| Feedback response | Reports triaged; unsafe report can promptly quarantine item | Moderator/owner |

## Current gap
The inventory does not establish which DELSU course/topics are the owner's current 400-level semester priorities. Keep mapping provisional until an academic approver validates exact scope. This is a governance gap, not a reason to stop creating low-risk, clearly labelled draft content outside the unconfirmed semester map.
