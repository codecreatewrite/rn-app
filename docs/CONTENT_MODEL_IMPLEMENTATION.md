# Canonical Content Model — Implementation Notes

This document records how the build implements the authoritative handoff ZIP's Content Model v0.1.

## Structure

- Track is a learning path, e.g. Current Class Learning or NMCN Examination Preparation.
- Subject retains one canonical home track for authoring and organization.
- Topic is a single canonical learning unit under a subject and has a many-to-many set of track memberships.
- Questions, resources, discussions, learner saves, practice sessions, attempts and reviewer decisions attach to the canonical Topic/Question/Resource record, not per-track copies.
- A topic can therefore appear in both learning tracks while its content version, saved state, learner practice history and moderation/review lifecycle remain one record.

## Track assignment

- Creating a Topic defaults its membership to the Subject's canonical track.
- Authorized owner/admin can add a second or further Track membership in the Topic admin form when curriculum mapping confirms it is genuinely shared.
- Track browsing only lists subjects with a canonical subject association or a topic assigned to that track.
- Subject and topic routes require an active Track and explicit topic membership. A topic is not exposed in an unrelated track simply because its subject exists.
- Owner-designated Current Class focus is filtered by explicit topic membership in the one active track marked Current Class, not by the Subject's canonical track or guessed curriculum sequence.

## Migration

Migration 0007 adds Topic↔Track membership and backfills existing topics to their previous Subject.track. It does not duplicate or rewrite topic content. Production content tables were read-only checked and empty at the time of this draft, but production migration still requires a verified target, backup/export, migration-plan review and owner acceptance.

## Academic source/content gate

The handoff says not to invent subjects or curriculum sequence and to avoid duplicate topics. Supplied school curriculum and NMCN compilation can inform a draft mapping, but course list applicability, current sequence, source rights and initial topic/question content need a named academic approver. New content remains unpublished until review; no unsupported claim of actual past RN exam questions is allowed.
