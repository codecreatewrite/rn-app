# RN Collective Content Batch — Schema Contract v1

A batch record represents a topic note, coherent question set, resource record, study guide or educational scenario. This is a workflow contract; it does not imply the app currently supports bulk import.

## Required fields
- `record_id`: stable unique identifier
- `track_tags`: one or both of `current_class_learning`, `nmcn_exam_preparation`
- `subject`, `topic`, optional `subtopic`
- `learning_objectives`: one or more observable objectives
- `content_type`: `topic_note | question_set | resource_record | study_guide | educational_scenario`
- `origin`: `reviewer_authored | ai_assisted_draft | student_submitted | other_verified_source`
- `source_basis`: source name, basis type, exact locator if available, and whether verified
- `rights_status`: `owner_provided | permission_confirmed | catalogue_only | unknown | restricted_no_redistribution`
- `review_status`: `draft | submitted | under_review | approved | needs_correction | rejected | archived`
- `version`: positive integer

## Question object
- `stem`, `options` (2+), `correct_option` (zero-based valid option index)
- `rationale`, `distractor_explanations`, `difficulty`
- `clinical_safety_flag`

## Optional governance fields
`course_code` (only after academic mapping), `reviewer_id`, `review_date`, `clinical_safety_flag`, `uncertainty_notes`, `learner_feedback_enabled`, `supersedes_record_id`.

## Validation and release
1. Reject missing required metadata, invalid answer index, empty objective, missing rationale or unverifiable source locator.
2. Flag duplicates, contradictory answers, claims of official/past exam provenance without evidence, and redistribution of restricted materials.
3. Safety-critical content is quarantined until reference-grounded and qualified human-reviewed.
4. AI-assisted material is always draft until an authorized reviewer approves it.
5. Preserve version, reviewer and correction history; do not overwrite previously attempted question versions.
6. Feedback reports route to a human queue and never automatically rewrite or publish content.

The detailed project requirements remain in the ZIP handoff's `CONTENT_MODEL.md` and `AI_GUARDRAILS.md`.
