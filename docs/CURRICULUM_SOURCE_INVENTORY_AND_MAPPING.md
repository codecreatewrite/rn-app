# RN Collective — Curriculum Source Inventory and Mapping Cautions

Updated: 2026-12-19

This is a working source inventory. It supplements the original RN Collective handoff ZIP, MVP specification, content model, AI guardrails, acceptance tests, and owner-decision records. It does not replace them.

## Sources received from the owner

### 1. `school_curriculum.txt` — extracted school curriculum compilation
- Owner-provided text compilation derived from curriculum images/materials.
- Includes course codes, course titles, level/year groupings, units, lecture/practical hours, learning outcomes, and course contents across the nursing programme.
- Contains upper-level nursing courses and practicum content, including examples such as NSC 401–418, NSC 411–416, NSC 500–517 and related D/NSC courses. These examples are source-derived, not a final 400L course map.
- Text extraction may contain OCR/transcription errors, formatting inconsistencies, incomplete tables, ambiguous course levels/semester placement, and source image omissions.
- Before loading content, confirm the institution, programme, curriculum edition/date, exact current 400L course list, semester sequence, and which portions are applicable to the owner’s class.

### 2. `NMCN_Curriculum_Logbook_and_Manual_Compilation.pdf` — national curriculum/logbook/practical manual compilation
- Includes general nursing programme information, course outlines and units across multiple years, clinical experience/logbook material, and practical manual content.
- It is a useful broad nursing curriculum and practical reference, but is not automatically the same programme, course coding, academic level, current school sequence, or approved teaching plan as the owner’s school curriculum.
- The document contains extracted/compiled material and identified transcription/cut-off limitations. Treat as a reference requiring verification, not a flawless or complete official source.

## Content ingestion rules

1. Keep school curriculum and NMCN curriculum references as separate source records; do not merge them into one supposedly authoritative syllabus.
2. Map the owner’s exact current 400L courses and semester order only after confirmation from the school curriculum and/or owner. Do not infer that a course belongs to the current cohort from course-code patterns alone.
3. Preserve course code, course title, year/level, semester, unit/topic hierarchy, learning outcomes, hours/units (where source states them), original page/image reference, source file, extraction method, and verification status.
4. Mark uncertain or OCR-derived entries as `needs verification`; do not publish them as confirmed syllabus content.
5. Keep curriculum topic mapping distinct from question-bank publication. A curriculum entry can guide topic organization without authorizing a question, answer key, or clinical claim to be treated as verified.
6. Questions, answers, rationales and clinical explanations require independent academic review and traceable source evidence. Where clinical guidance is current-sensitive, verify against an appropriate current professional source before publication.
7. Do not invent official NMCN examination weights, question distributions, or guaranteed examination coverage from these materials.
8. Do not reproduce copyrighted textbooks, past papers, or school documents wholesale without checking permission and distribution rights. Record source and rights status for any excerpts or derived material.
9. When owner later supplies past questions, school notes, lecture slides or additional sources, preserve provenance and assess rights, extraction quality, relevance, and verification needs before importing or publishing.

## Recommended next content milestone

Create a provisional curriculum catalogue and a source-to-topic mapping review for the current 400L cohort. First identify which entries in the school curriculum actually belong to the current class and semester; then map relevant NMCN/general nursing topics as a separate examination-preparation crosswalk. Keep all mappings draft/unverified until reviewed.

## Owner input still needed before official course population

- Institution/programme and curriculum edition/date if known.
- Exact current 400L courses for this cohort and their semester order.
- Any lecturer-approved scheme of work or course outline that supersedes the extracted compilation.
- Confirmation of which curriculum items are in scope now versus future levels or previous programme structures.
- Later: past questions and school materials, with source/provenance and permission context where available.

## Release discipline

Source receipt alone does not make content approved. Automated extraction, topic mapping, question drafting and publication are separate stages. Keep content clearly labelled as draft, source-extracted, needs verification, reviewed, or published. Only reviewed material should be available as authoritative learning content.