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
