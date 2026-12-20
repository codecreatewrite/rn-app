# RN Collective

Student-powered nursing learning and examination preparation for one 400L nursing class.

**Positioning:** Learn together. Grow individually. Become clinically ready. The platform complements ordinary school learning; it must not become a burdensome second curriculum.

## Current implementation status

The repository has moved beyond the initial starter into a working Django learning platform. Implemented areas include:

- Curriculum tracks/subjects/topics with publication controls and learner browsing.
- Published-question practice, answer rationales, saved attempts and resumable sessions.
- Personal practice history, session review, topic/subject progress and explainable next-topic suggestions.
- Question and resource contribution workflows with moderation before publication. Resource submissions capture author/organisation, edition/date where known, source/access notes and declared rights status; reviewer approval is blocked for missing, unclear or restricted rights. Review decisions are recorded on the provenance record.
- Dedicated Content Reviewers group for moderation, published announcements, member profiles and opt-in directory.
- Study library search/filtering, saved revision items, retry-missed-question practice and topic practice markers.
- Admin bootstrap/recovery command and learner self-service password reset flow; production delivery supports SMTP where hosting allows it or Resend's HTTPS API on Render Free. Missing production email credentials safely discard reset mail rather than expose reset tokens in logs.
- Automated Django tests and GitHub Actions checks.

This is **not yet a completed pilot-ready release**. The build is continuing against the handoff package's P0 requirements and end-to-end acceptance tests. Features must be verified in complete user journeys, not counted complete just because a page or model exists.

## Product requirements and boundaries

- Two connected learning tracks: **Current Class Learning** and **NMCN Examination Preparation**. Shared topics/content should be reused, not duplicated.
- Optional quick (~5m), standard (~10–15m) and deep (~20–30m) activities; durations are guides, not quotas.
- Resume practice; no streak pressure, missed-day penalties, guilt reminders or forced backlog.
- Private learner performance by default; no public score ranking.
- Authoritative curriculum and exam claims must come from supplied/verified sources. Student contributions require review before publication.
- Past-question provenance and redistribution rights must be recorded and respected.
- AI is not a launch dependency; AI-generated educational content stays draft until academic review.
- Educational scenarios are not patient-specific clinical advice or competence certification.

## Stack and hosting

- Django + Python modular monolith; Django templates, with HTMX/Tailwind introduced incrementally.
- PostgreSQL via Supabase Free; SQLite for local development.
- Render Free web service; UptimeRobot monitoring.
- Django authentication and server-side permissions, plus persistent lockout after repeated failed login attempts (Django Axes; five failures trigger a one-hour username-only lockout; forwarded client IP headers are not trusted or stored for throttling, avoiding spoofing and shared-network collateral).
- Security headers include clickjacking/content-type protection, same-origin referrer/opener policy, and configurable HSTS. Render Blueprint enables HTTPS redirect, secure cookies and one-year HSTS; subdomain/preload flags remain off pending domain verification.
- GitHub CodeQL security-extended analysis runs on pushes/PRs and weekly; Dependabot opens weekly dependency and GitHub Actions update PRs for review (updates are not auto-merged).
- WhatsApp group for class coordination; **no Telegram integration**.
- Free-tier-first: no paid service without explicit approval.

Free services can sleep, pause, or have limits; monitoring does not guarantee uninterrupted availability. File uploads are not enabled; the pilot currently catalogues external links. Persistent storage for future uploads, backups/restore, production security and real deployment behaviour still need explicit validation before pilot launch.

## Schema migrations and database rollout

Every custom Django app now has tracked initial migration files generated from the current model definitions. CI checks for model/migration drift, applies migrations to a fresh database, then runs the full test suite. Commit future schema changes as migrations; do not rely on `migrate --run-syncdb` or implicit table creation.

For a brand-new database, run `python manage.py migrate` normally. If a database was previously created by this app before tracked migrations existed (tables were created via unmigrated-app sync), take a verified backup first, inspect its schema, and use `python manage.py migrate --fake-initial` for the initial migration rollout only when existing tables/columns genuinely match the migration definitions. Verify `showmigrations`, app behavior and a restore path before normal deploys. Never use `--fake` to bypass a failed migration or on a database with uncertain schema. After this one-time adoption, use normal `python manage.py migrate` for each release.

## Running tests

Run the broad suite with:

```bash
python manage.py test --settings=config.test_settings
```

The test settings disable Axes for the many unit tests that use Django's requestless `Client.login()` helper. Dedicated tests in `accounts/tests_login_security.py` explicitly enable Axes and exercise real login requests, lockout and recovery behavior. Production `config.settings` keeps Axes enabled.

## Local development

1. Install Python 3.11+ and create a virtual environment.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set a strong secret key.
4. `python manage.py migrate`
5. `python manage.py createsuperuser`
6. `python manage.py runserver`

Visit `/`, `/accounts/login/`, `/admin/`, `/review/`, and `/health/`. SQLite is used by default. Set `DATABASE_URL` to a PostgreSQL connection string for deployment. Never commit secrets or `.env`.

### Admin account creation and recovery
**Database-target safety:** `bootstrap_admin` refuses to run against SQLite by default so a missing or mistyped production `DATABASE_URL` cannot accidentally create the owner in local `db.sqlite3`. For local development/testing only, explicitly add `--allow-sqlite`. Never use that flag for production; first verify the intended Supabase PostgreSQL host/database/user.


Use Django's normal interactive command first:

```bash
python manage.py migrate
python manage.py createsuperuser
```

It prompts for username, email and password. If it fails, confirm the command is using the intended database (local SQLite unless `DATABASE_URL` is set), migrations completed, and that the username is not already taken. If the account exists but its password is lost, reset it with:

```bash
python manage.py changepassword YOUR_USERNAME
```

The project also includes a secure bootstrap command. It asks for the password twice using hidden terminal input and applies Django's configured password validators:

```bash
python manage.py bootstrap_admin --username YOUR_USERNAME --email YOUR_EMAIL
```

If the username belongs to an existing ordinary account, it refuses to elevate it by default. Only after verifying ownership, deliberately promote it with:

```bash
python manage.py bootstrap_admin --username YOUR_USERNAME --promote-existing
```

Promotion preserves the password and will not reactivate an inactive account. Never run it for a student account. For deployment, run it against the production database and environment, not local SQLite. Do not paste database credentials or admin passwords into GitHub, chat, shell command arguments or committed files.

#### Creating the production owner on Render Free

Render Free web services do not provide Dashboard Shell, SSH, or one-off jobs. Do not plan to run `bootstrap_admin` inside the live service. The safe supported route is to run the command from a trusted local terminal against the deployed Supabase PostgreSQL database:

1. Confirm the Render service is live on the exact commit you have checked out locally, and that its deploy logs show migrations completed. Do not bootstrap against an older or not-yet-deployed schema.
2. In Supabase Dashboard → project → **Connect**, copy the connection string for **Session pooler** (IPv4-compatible) or use Direct connection if your local network supports the project's IPv6 endpoint. Do not use the Transaction pooler for this interactive management command. Use the exact generated host/username; don't construct pooler values manually.
3. Store production environment values in a private file outside the repository (for example `~/.rn-collective-production.env`) with restrictive permissions (`chmod 600`). It should contain the exact Render `DJANGO_SECRET_KEY`, the Supabase `DATABASE_URL`, `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS=rn-collective-app.onrender.com`, and the matching HTTPS/session/CSRF/HSTS settings. Never commit or share this file; don't paste secrets into chat or command arguments.
4. Check out the exact deployed commit, activate the project's virtual environment, install that commit's requirements, and load the private environment file into the current shell:
   ```bash
   set -a
   source ~/.rn-collective-production.env
   set +a
   python manage.py check
   python manage.py showmigrations accounts curriculum questions practice review
   python manage.py shell -c 'from django.db import connection; print({"host": connection.settings_dict["HOST"], "database": connection.settings_dict["NAME"], "user": connection.settings_dict["USER"]})'
   ```
   Verify the printed host/database/user match the Supabase connection details for the intended project. This prints no password or full connection string. Confirm the deployed migrations are all applied before proceeding.
5. Run the secure interactive bootstrap command. It prompts for the password twice with hidden terminal input:
   ```bash
   python manage.py bootstrap_admin --username YOUR_OWNER_USERNAME --email YOUR_OWNER_EMAIL
   ```
6. Sign in to the live site at `https://rn-collective-app.onrender.com/admin/` and confirm the owner account works. Close the terminal and remove the private environment file when no longer needed, or retain it only in encrypted/private storage under owner control.

This procedure creates the account in the production database without opening a public setup endpoint or exposing a bootstrap password. The local command must use the same deployed code and settings as the service. If the database connection or target identity is uncertain, stop and verify before writing.

### Assigning content reviewers

Reviewers do not need Django staff or superuser access. As site admin, create the exact Django group `Content Reviewers` under **Authentication and Authorization → Groups**, then add trusted reviewer accounts to it. They can sign in and use `/review/` to approve/reject learner question/resource submissions. Remove group membership to revoke this role. See `docs/REVIEWER_SETUP.md`.

### Account suspension and restoration

Site admins can suspend a member from **Admin → Users** by clearing the user's **Active** flag. This blocks sign-in while preserving their account and study history. Re-check **Active** to restore access; see `docs/ACCOUNT_SUSPENSION.md`. Automated regression tests cover inactive-account sign-in denial and restoration.

### Learner password recovery

The login page links to `/accounts/password-reset/`. Reset email uses the console backend locally. For production delivery, the app supports either SMTP (where the host permits it) or Resend's HTTPS REST API. On Render Free, configure `RESEND_API_KEY` and a verified `DJANGO_DEFAULT_FROM_EMAIL`; SMTP ports 465/587 are blocked by Render Free. Without production email credentials, the dummy backend safely discards reset mail instead of printing tokens into logs. Verify sender/domain, provider limits, real delivery and spam placement before pilot. See `docs/PASSWORD_RECOVERY_SETUP.md`.

`render.yaml` is an initial blueprint; configure the Supabase connection string and actual Render hostname in service environment variables. It also sets production HTTPS redirect and secure session/CSRF cookies. The Django settings trust Render's `X-Forwarded-Proto` HTTPS signal; keep these flags enabled only behind a correctly configured HTTPS reverse proxy. Local `.env.example` keeps them off for local HTTP development.

## Question and resource review workflow

Learners submit questions or study resources through the site. New submissions are marked **Needs review** and remain hidden from shared practice/library content until approved. Learners can see their own submission statuses.

A member of the **Content Reviewers** group or a site superuser opens `/review/`, inspects submitted content, source attribution and rights, then approves or rejects via POST-only actions. Resource publication requires a source/rights record and an allowed status (link-only, permission confirmed, open licence, or public domain); the reviewer identity and review time are recorded. This does not grant permission to reproduce a copyrighted file: link-only resources remain at their source. Legacy resources without provenance cannot be newly approved until their record is completed. Reviewers don't need access to Django admin. Approval publishes the submission to learners, so only trusted academic reviewers should hold this role.

## Topic discussion and Q&A

Published topic pages link to a cohort-gated discussion space. Learner questions and replies are held for review and are not shown to classmates until a Content Reviewer or superuser approves them. The review queue records reviewer and time. A member can report a published post or request correction; that action hides it from shared discussion and returns it to review. Discussions are topic-specific, attributed student contributions—not an open social network, official curriculum, or clinical advice. Review accuracy, respectfulness, and any factual/source claims before publishing.

## Source-of-truth project documents

The project handoff package in project sources is the product/acceptance authority:
- Project brief and MVP specification
- Content model and AI guardrails
- Build plan and acceptance tests
- Claude implementation instructions

See also `docs/PHASE1_PLAN.md`, `docs/CURRICULUM_MODEL.md`, `docs/ACCEPTANCE_GAP_REGISTER.md`, `docs/PILOT_ACCEPTANCE_RUNBOOK.md`, `docs/DATABASE_MIGRATION_RUNBOOK.md` and the setup guides in `docs/`. The runbook is the manual cross-role acceptance checklist for staging/deployed pilot. Keep documentation in sync with actual functionality; do not mark acceptance criteria complete without end-to-end evidence.

## Class eligibility and registration

Self-registration is now restricted by a shared class invite code. Set a strong `RN_CLASS_INVITE_CODE` environment secret in Render before opening registration; leave it blank to disable enrollment. The registration form validates it on the server and assigns new accounts to the active Cohort. Keep exactly one Cohort active for the target-class pilot.

Learner dashboard, study tracks/library, practice, profile, saved items and member directory require authentication and active cohort membership. Public landing and health pages remain accessible. Existing users without a cohort should be assigned only after the owner confirms eligibility. Rotate the code by changing the Render environment value and restarting/redeploying; existing members remain enrolled. Deactivate the Cohort to pause its members' class access.

See `docs/CLASS_ELIGIBILITY.md` for owner setup, rotation and limitations. The shared code is an enrollment gate, not identity proof; share it privately and rotate it if it leaks. Registration does not yet include email verification.

## Study workload and focus controls

The owner can configure the single **Study Focus and Workload Guidance** record in Django Admin (superuser only) with one of three modes:

- **Normal:** quick (~5m), standard (~10–15m) and deep (~20–30m) study activities remain optional.
- **Light:** emphasizes quick activities and explicitly makes longer study optional; useful during school assessment periods.
- **Pause extras:** prioritizes current class workload and hides optional dashboard topic suggestions. It does not lock the library or prevent a learner from choosing to practice.

The owner can edit the title and supportive learner-facing message. Keep it non-judgmental: no quotas, streaks, guilt, penalties or forced backlog. Only one global focus record is supported for this single-cohort pilot.
