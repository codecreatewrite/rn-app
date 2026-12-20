# Owner Decisions and Accelerated Curriculum Content Plan

Updated: 2026-12-20

This records decisions confirmed by the project owner and the urgent content direction. It supplements, and does not replace, the authoritative RN Collective handoff ZIP, MVP specification, content model, acceptance tests and AI guardrails.

## Owner decisions confirmed

1. **Academic review:** the owner and trusted individuals selected by the owner will review/approve academic content. Do not appoint or grant reviewer access to anyone without the owner's instruction. Reviewers remain least-privilege users, not superusers. Self-review is prohibited.
2. **Academic authority:** the owner and specific trusted people the owner names will be the academic approvers. The app must support multiple trusted reviewers and record who approved each item.
3. **Moderation:** the previously recommended baseline moderation policy is approved. The owner retains final authority over significant suspensions and appeals. Trusted moderators/reviewers may act within documented, least-privilege powers; decisions are auditable.
4. **Password recovery:** Resend is approved. The owner currently has no custom domain. Do not invent a sender identity or claim production delivery is ready. Investigate Resend's verified sender/domain requirements and the most practical low-cost path; use provider test mode only for development/testing. Real account recovery delivery is a pre-pilot verification gate.
5. **Hosting/domain/cost:** keep the existing Render URL initially; remain on free tiers where feasible. Paid upgrades require owner approval. No other person is currently authorized to manage production infrastructure.
6. **Login protection:** stronger protection is required before pilot; current username-only throttling residual risk is not accepted as the final gate.
7. **Supabase:** keep Data API disabled and require verified database-access hardening before learner onboarding. Do not enable it or apply broad grants/RLS changes without a tested, reviewed design.
8. **Content breadth and urgency:** owner wants a broad, useful content library across the curriculum as soon as possible, using AI-assisted drafting, source/resource support, owner/trusted review, and learner feedback to improve it over time. The upcoming RN exam has shifted to May; the owner expects pre-council examination activity in early March. Plan around these deadlines, but confirm the exact dates when scheduling a release calendar.

## Fast, broad, safe content strategy

The previous “small starter set only” recommendation is superseded in scale by the owner's explicit direction to prepare broad curriculum coverage quickly. The original product and quality guardrails still apply: the app must not publish AI output as verified academic or clinical guidance without review, invent curriculum sequence, fabricate source citations, mislabel past questions, or distribute protected material without permission.

Use a staged content pipeline that reduces manual grunt work:

1. **Inventory and map in bulk:** extract course codes, titles, units, topics and learning outcomes from the owner-provided school curriculum and NMCN compilation; keep source records separate. Preserve page/section, extraction notes and uncertainty. Generate a provisional crosswalk rather than asserting an unverified official sequence.
2. **AI-assisted draft generation:** create structured topic packs and original practice question drafts in batches. Each pack should include learning objectives, concise teaching notes, key concepts, practice MCQs, correct answer, rationale, distractor explanations, suggested review/resource references, origin marked as AI-assisted draft, and explicit uncertainty/source notes. No fabricated bibliographic metadata.
3. **Curriculum-wide coverage:** prioritize breadth across confirmed courses/topics first, then deepen high-value topics and exam-preparation areas. A topic may belong to both tracks and must be reused, not duplicated. Flag uncertain mapping and source gaps instead of silently omitting or guessing.
4. **Automated pre-review checks:** validate schema, completeness, duplicate/similar questions, answer-key consistency where deterministically testable, source fields, rights labels, unsafe clinical specifics, and unsupported official-exam claims. These checks assist reviewers but do not replace academic judgement.
5. **Human review and staged publication:** owner/trusted reviewers approve topic mapping, educational correctness, clinical safety, answer/rationale, source fit and rights. Support efficient bulk review with clear batch context and one-item correction. Content remains visibly draft/awaiting review until approval; no unreviewed content is presented as verified.
6. **Learner feedback loop:** students can flag wrong/ambiguous items and suggest corrections/source support. Feedback triggers triage/re-review, not automatic answer-key changes. Preserve published versions and historical attempt snapshots.
7. **Continuous improvement:** track coverage, pending review, corrections, reports, and topic/question quality signals. Prioritize review effort using risk and usefulness—not popularity alone. Keep learner workload optional, brief and resumable.

## Content quality and safety labels

Use clear internal and, where helpful, student-facing states such as:
- Draft / AI-assisted — not yet academically reviewed
- Source/mapping needs verification
- Awaiting reviewer
- Reviewed and published
- Reported / under re-review
- Corrected or superseded

Never use labels such as “official NMCN question,” “guaranteed exam coverage,” “mastered,” or “clinically verified” unless the underlying claim and criteria are genuinely established.

## Immediate execution priorities

- Prepare a provisional curriculum catalogue and source-to-topic mapping across the provided school and NMCN sources, explicitly flagging uncertain 400L course/semester scope.
- Build or improve efficient batch content import/drafting/review tools so AI-generated material can be added without repetitive admin typing.
- Create a broad draft question/topic bank in structured, versioned form; do not directly seed unreviewed AI material into production as approved content.
- Make reviewer workflows fast and clear: filters, batch context, source/rationale preview, approve/request correction/reject, and audit trail.
- Keep learner experience time-conscious: clear topic search, short practice, rationale, resume, personal progress and easy reporting.
- Prioritize operational/security gates in parallel: production owner account setup by the owner, verified email recovery, login protection, Supabase access posture, off-platform backup/restore, mobile and role-based acceptance.

## Release discipline

A broad draft library is a meaningful milestone, but does not by itself mean the app is ready for students. Pilot readiness requires core journeys, access controls, reviewed/published content, real recovery delivery, security checks, backup/restore evidence, and Android/mobile acceptance. No production superuser creation, academic content publication, or learner onboarding is performed without the appropriate owner action and review.
