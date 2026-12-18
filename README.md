# RN Collective

Student-powered nursing learning and examination preparation for a single 400L class.

## Status
Django starter and initial curriculum model are in place. Next: learner-facing curriculum browsing, question bank, practice flow, and review workflow.

## Stack and hosting
- Django + Python modular monolith; templates, with HTMX/Tailwind introduced incrementally
- PostgreSQL on Supabase Free; SQLite local default
- Render Free web service, UptimeRobot monitoring
- Django authentication and roles
- WhatsApp group for class communication; no Telegram integration
- No paid service without explicit approval

Free services can sleep, pause, or have limits; monitoring does not guarantee uninterrupted availability.

## Local development
1. Install Python 3.11+ and create a virtual environment.
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set a strong secret key.
4. `python manage.py migrate`
5. `python manage.py createsuperuser`
6. `python manage.py runserver`

Visit `/`, `/accounts/login/`, `/admin/`, and `/health/`. SQLite is used by default. Set `DATABASE_URL` to a PostgreSQL connection string for deployment. Never commit secrets or `.env`.

`render.yaml` is an initial blueprint; configure the Supabase connection string and actual Render hostname in service environment variables.

See `docs/PHASE1_PLAN.md` and `docs/CURRICULUM_MODEL.md`.

## Question review workflow

Learners can submit questions from a published topic page or visit `/practice/contribute/`. New submissions are saved as **Needs review** and are not shown in practice quizzes. Learners can see only their own submission statuses at `/practice/my-submissions/`.

A staff user with Django admin access can review submissions under **Admin → Questions**:
1. Filter the list to **Needs review** and inspect the prompt, options, answer, explanation, and source.
2. Edit any errors or missing details before publication.
3. Select the reviewed questions and choose **Approve selected questions for learner quizzes**. Only questions still awaiting review are published.
4. If a submission is not ready, choose **Return selected questions to draft**. Draft questions stay hidden from learners and can be revised later.

Review educational accuracy and source attribution before approving. Staff access is currently managed through Django's built-in admin permissions.
