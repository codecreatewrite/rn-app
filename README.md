# RN Collective

A student-powered nursing learning and examination-preparation platform for a single 400L nursing class.

## Project status

Phase 1A Django foundation is in place. The current scaffold includes environment-based settings, a cohort-aware custom user model, basic home/login/dashboard pages, a database health endpoint, and a Render Blueprint. Learning modules will be implemented incrementally.

## Approved technology direction

- Django + Python backend
- Django templates; introduce HTMX/Tailwind incrementally
- PostgreSQL hosted on Supabase Free
- Django authentication and role-based permissions
- Render Free for the web service
- UptimeRobot monitoring (not a guarantee against free-tier sleep/limits)
- WhatsApp group for class communication; no Telegram integration
- No paid service or recurring cost without explicit approval

## Local setup

1. Install Python 3.11+.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set a strong `DJANGO_SECRET_KEY`.
5. Run `python manage.py migrate`.
6. Create an admin user: `python manage.py createsuperuser`.
7. Start locally: `python manage.py runserver`.
8. Visit `/` and `/admin/`; `/health/` checks the app and database connection.

SQLite is the local default. Set `DATABASE_URL` to the Supabase PostgreSQL connection string for deployment. Never commit secrets or `.env` files.

## Deployment

`render.yaml` is an initial Render Blueprint. Create/configure the Render service and set `DATABASE_URL` from Supabase manually as a secret environment value. Set `DJANGO_ALLOWED_HOSTS` to the actual Render hostname and any approved custom domain. Free-tier services can sleep or pause; monitoring doesn't guarantee uninterrupted service.

## Project direction

See [`docs/PHASE1_PLAN.md`](docs/PHASE1_PLAN.md).
