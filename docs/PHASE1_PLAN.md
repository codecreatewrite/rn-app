# RN Collective — Phase 1A Foundation

## Product direction
A mobile-first learning and exam-preparation platform for one 400L nursing class. Support two tracks: class-aligned study and continuous NMCN Registered Nurse qualifying-exam preparation. Learning topics, question bank, resources, and progress should be reusable across tracks where appropriate.

## Agreed technology and operating constraints
- Python + Django modular monolith.
- Django templates; introduce HTMX and Tailwind incrementally where they add value.
- PostgreSQL; target Supabase Free initially.
- Render Free web service; UptimeRobot monitoring/pings.
- Django authentication and role permissions.
- WhatsApp group for class communication when needed. No Telegram integration.
- Free-tier-first: no paid service or recurring cost without explicit approval.
- Free hosting may sleep, pause, or have limits; monitoring is not a guarantee of continuous availability. Design for graceful wake-up, recoverability, and portability.

## MVP principles
- Private learner progress.
- Short practice sessions and pause/resume support.
- No streak pressure, mandatory quota, guilt reminders, or forced backlog.
- Authoritative learning content must be reviewed before publication and retain source/provenance.
- Student contributions are subject to review.
- Keep scope lean; no native app, microservices, advanced adaptive engine, or AI-generated authoritative content in initial release.

## Initial modules
Accounts/cohorts, curriculum, questions, practice, progress, resources, community contributions, reviews, dashboard, and administration. Build incrementally and keep the Django app structure simple until a module's complexity justifies separation.

## Decisions to settle as implementation needs arise
Cohort verification/registration, file storage provider, precise question review workflow, and deployment details beyond the agreed free-tier direction.
