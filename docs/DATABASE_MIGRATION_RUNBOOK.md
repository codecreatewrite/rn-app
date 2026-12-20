# RN Collective — Database Migration and Recovery Runbook

Use this before deploying a schema change to a database containing real member or study data. The tracked migrations are now the schema source of truth for accounts, curriculum, questions, practice and review.

## 1. Before a release

- Confirm GitHub Actions passes for the exact commit being deployed.
- Review the migration files in that commit. Look for destructive operations, dropped/renamed fields, data loss, long locks or new required fields without defaults.
- Confirm the target DATABASE_URL points to the intended database and never print its credentials in logs.
- Take a database backup and verify the backup file is non-empty/readable. A backup that has never been restored is not proven recoverable.
- For changes that could lose data, test the migration and rollback/recovery plan against a copy of production data first.
- Keep the app in a controlled maintenance window if schema/data compatibility requires it.

## 2. Fresh database

For a new empty database:

```bash
python manage.py showmigrations
python manage.py migrate --plan
python manage.py migrate --noinput
python manage.py showmigrations
python manage.py check
```

Then create the owner account with bootstrap_admin, configure the cohort/invite secret, and walk through the pilot acceptance runbook.

## 3. Production owner bootstrap on Render Free

Render Free web services do not offer shell/SSH or one-off jobs. For the owner account, use the project's secure management command from a trusted local terminal connected to the live Supabase database. This is a one-time controlled database operation, not a public web bootstrap route.

- First verify the Render deploy is live on the exact commit checked out locally and deploy logs confirm its migrations completed.
- Use Supabase Dashboard → **Connect** to copy the exact database connection string. Choose Session pooler for IPv4-compatible interactive access, or Direct connection if the local network supports IPv6. Do not use transaction pooler for this management task and do not construct the pooler hostname/username manually.
- Keep `DATABASE_URL` and the Render `DJANGO_SECRET_KEY` in a private local environment file outside the repository with restrictive permissions. Load it into the shell, use the exact deployed source commit, and set the production Django settings values to match Render.
- Before writing, run `python manage.py check`, `python manage.py showmigrations accounts curriculum questions practice review`, and `python manage.py migrate --check --noinput` (this exits nonzero if migrations are pending). Also run a safe connection-identity check that prints only the DB host, database name and username—not the password or full URL. Compare these with Supabase Connect details and stop if uncertain.
- Run `python manage.py bootstrap_admin --username OWNER_USERNAME --email OWNER_EMAIL`. The password is entered through the command's hidden interactive prompt; never pass it as an argument, environment variable, or chat message.
- Sign in to the live `/admin/` route to verify. Keep the environment file private or remove it securely after use.

Detailed commands and environment-file guidance are in README → **Creating the production owner on Render Free**. This procedure avoids depending on a paid Render Shell and avoids creating an admin in local SQLite by mistake.

## 3. One-time adoption of a pre-migration database

Earlier app versions may have created custom-app tables using Django's unmigrated-app sync behavior, before the project tracked initial migration files. Do not run an ordinary first migration against such a database until its schema is checked: Django may try to create tables that already exist.

1. Pause writes or put the site into maintenance mode.
2. Take a PostgreSQL backup with the provider's supported backup tool or pg_dump. Save it outside the app service and confirm the file can be inspected/restored.
3. Inspect the database tables/columns/indexes and compare them to the initial migration definitions. Check for missing/extra columns, constraints, or partially created tables.
4. If and only if existing tables match the initial migration state, apply initial migrations using Django's --fake-initial option:
   ```bash
   python manage.py migrate --fake-initial --noinput
   python manage.py showmigrations
   ```
5. Test login, learner eligibility, question practice/history, resources, moderation, admin and a representative read/write workflow.
6. Verify that a restore procedure is possible before resuming normal use.

If the schema is partial, differs from the migrations, or the command errors, stop. Restore a backup or prepare a reviewed data/schema reconciliation migration. Do not use blanket --fake to force migration history into place.

After adoption, all future deploys use ordinary python manage.py migrate --noinput.

## 4. Backup and restore principles

- Keep backups separate from the Render service filesystem; the web service filesystem is not a database backup destination.
- Store backup access credentials privately and restrict access to the owner.
- Document who can restore, where the backup is stored, and the expected recovery steps.
- Test restore into a separate database before relying on the backup.
- Avoid exporting student profiles or practice history unless required for the recovery test; handle those exports as private educational data.
- Verify the database provider's current free-plan backup/retention limits before pilot launch. Do not assume free hosting includes point-in-time recovery or guaranteed retention. Supabase Free does not provide automatic daily backups; use regular `supabase db dump` exports and test restore. Its Free projects may pause after a week of low database activity. Render Free Postgres is a poor production fit for persistent student records because it expires after 30 days, has no backups, and is limited to 1 GB.

## 5. Free-tier operating constraints (verified 2026-12-19)\n\n- Render Free web service sleeps after 15 minutes without inbound traffic and takes roughly a minute to wake. It has no shell/SSH or one-off job support; do not plan routine production management around those features. Use the health endpoint and dashboard logs, and document the cold start for learners.\n- Render Free blocks outbound SMTP ports 465/587; port 25 is blocked for all services. For password recovery on Render Free, use an email provider REST API over HTTPS, not the standard Django SMTP backend. The app supports Resend via Django Anymail when `RESEND_API_KEY` is configured.\n- Supabase Free provides 500 MB database storage and may pause after a week of low activity; it does not include automatic daily backups. Export backups regularly with the Supabase CLI and restore-test them away from production.\n- Official platform references: [Render Free limitations](https://render.com/docs/free), [Render outbound connection limits](https://render.com/docs/outbound-connections), [Supabase Free project pausing](https://supabase.com/docs/guides/platform/free-project-pausing), [Supabase backups](https://supabase.com/docs/guides/platform/backups).\n\n## 6. Post-deploy checks

- Confirm the deployed commit SHA and successful migration logs.
- Confirm /health/ returns healthy and the site uses HTTPS.
- Verify owner login, reviewer login, member login, eligibility and account suspension.
- Verify question attempt and session records persist across app restart/redeploy.
- Confirm the database backup/restore evidence and production email recovery path are current.
- Record the deployment SHA, migration outcome, backup timestamp and acceptance evidence in the pilot signoff.
