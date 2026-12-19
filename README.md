# RN Collective

Student-powered nursing learning and examination preparation for one 400L nursing class.

**Positioning:** Learn together. Grow individually. Become clinically ready. The platform complements ordinary school learning; it must not become a burdensome second curriculum.

## Current implementation status

The repository has moved beyond the initial starter into a working Django learning platform. Implemented areas include:

- Curriculum tracks/subjects/topics with publication controls and learner browsing.
- Published-question practice, answer rationales, saved attempts and resumable sessions.
- Personal practice history, session review, topic/subject progress and explainable next-topic suggestions.
- Question and resource contribution workflows with moderation before publication.
- Staff review tools, published announcements, member profiles and opt-in directory.
- Study library search/filtering, saved revision items, retry-missed-question practice and topic practice markers.
- Automated Django tests and GitHub Actions checks.

This is **not yet a completed pilot-ready release**. The build is continuing against the handoff package's P0 requirements and end-to-end acceptance tests. Features must be verified in complete user journeys, not counted complete just because a page or model exists.

## Product requirements and boundaries

- Two connected learning tracks: **Current Class Learning** and **NMCN Examination Preparation**. Shared topics/content should be reused, not duplicated.
- Optional quick (~5m), standard (~10–15m) and deep (~20–30m) activities; durations are guides, not quotas.
- Resume practice; no streak pressure, missed-day penalties, guilt reminders or forced backlog.
- Private learner performance by default; no public score ranking.
- Authoritative curriculum and exam claims must come from supplied/verified sources. Student contributions require review before being labelled verified.
- Past-question provenance and redistribution rights must be recorded and respected.
- AI is not a launch dependency; AI-generated educational content stays draft until academic review.
- Educational scenarios are not patient-specific clinical advice or competence certification.

## Stack and hosting

- Django + Python modular monolith; Django templates, with HTMX/Tailwind introduced incrementally.
- PostgreSQL via Supabase Free; SQLite for local development.
- Render Free web service; UptimeRobot monitoring.
- Django authentication and server-side permissions.
- WhatsApp group for class coordination; **no Telegram integration**.
- Free-tier-first: no paid service without explicit approval.

Free services can sleep, pause, or have limits; monitoring does not guarantee uninterrupted availability. Persistent uploads, backups, recovery, production security and real deployment behaviour still need explicit validation before pilot launch.

## Local development

1. Install Python 3.11+ and create a virtual environment.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set a strong secret key.
4. `python manage.py migrate`
5. `python manage.py createsuperuser`
6. `python manage.py runserver`

Visit `/`, `/accounts/login/`, `/admin/`, and `/health/`. SQLite is used by default. Set `DATABASE_URL` to a PostgreSQL connection string for deployment. Never commit secrets or `.env`.

### Admin account creation and recovery

Use Django's normal interactive command first:

```bash
python manage.py migrate
python manage.py createsuperuser
```

It prompts for username, email and password. If it fails, confirm the command is using the intended database (the local SQLite database unless `DATABASE_URL` is set), migrations completed, and that the username is not already taken. If the account exists but its password is lost, reset it with:

```bash
python manage.py changepassword YOUR_USERNAME
```

The project also includes a tested, secure bootstrap command. It asks for the password twice using hidden terminal input and applies Django's configured password validators:

```bash
python manage.py bootstrap_admin --username YOUR_USERNAME --email YOUR_EMAIL
```

If the username belongs to an existing ordinary account, the command refuses to elevate it by default. Only after verifying that it is your account, explicitly promote it with:

```bash
python manage.py bootstrap_admin --username YOUR_USERNAME --promote-existing
```

This promotion preserves the existing password. Never run it for a student account. If you need to reset the promoted account's password, use `changepassword`.

**For the deployed site:** run the command against the same production database configured by the app, not your local SQLite database. One safe approach is to run it from your own trusted terminal with the production `DATABASE_URL` and required Django environment variables loaded, then unset those variables afterward. Do not paste database credentials or admin passwords into GitHub, chat, shell command arguments, or committed files. The command creates an account in the selected database; it does not create a database or deploy the site.

`render.yaml` is an initial blueprint; configure the Supabase connection string and actual Render hostname in service environment variables.

## Question review workflow

Learners can submit questions from a published topic page or visit `/practice/contribute/`. New submissions are saved as **Needs review** and are not shown in practice quizzes. Learners can see only their own submission statuses at `/practice/my-submissions/`.

A staff user with Django admin access can review submissions under **Admin → Questions**:
1. Filter to **Needs review** and inspect the prompt, options, answer, explanation and source.
2. Correct errors or missing details before publication.
3. Select reviewed questions and choose **Approve selected questions for learner quizzes**. Only questions still awaiting review are published.
4. If not ready, return selected questions to draft. Draft questions stay hidden from learners.

Review educational accuracy, source attribution and rights status before approving.

## Source-of-truth project documents

The project handoff package in project sources is the product/acceptance authority:
- Project brief and MVP specification
- Content model and AI guardrails
- Build plan and acceptance tests
- Claude implementation instructions

See also `docs/PHASE1_PLAN.md` and `docs/CURRICULUM_MODEL.md`. Keep this README in sync with actual shipped functionality; do not mark acceptance criteria complete without end-to-end evidence.
