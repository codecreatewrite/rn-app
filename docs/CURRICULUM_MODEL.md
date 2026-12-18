# Curriculum structure

The first curriculum feature introduces three nested levels:

- **Track**: learner pathway, e.g. class coursework or RN qualifying exam preparation.
- **Subject**: a discipline/module within that track.
- **Topic**: a focused unit of study inside a subject.

Tracks and subjects can be reused/organized independently, while each subject belongs to one track for the initial MVP. Topic records include a short summary, objectives, estimated time, ordering, and an explicit publication flag. New topics default to unpublished so draft material isn't automatically visible to learners.

Content is entered and maintained through Django admin in this milestone. A learner-facing browse/search experience and cross-track shared-topic mapping will follow once the structure is validated. This avoids prematurely locking in a many-to-many curriculum arrangement before real class and NMCN syllabus data is curated.

## Editorial rule
Do not populate authoritative nursing content with invented syllabus entries. Curriculum records should be added from approved class material and/or verifiable NMCN references, reviewed before publishing.
