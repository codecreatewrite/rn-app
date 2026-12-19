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
- Verify the database provider's current free-plan backup/retention limits before pilot launch. Do not assume free hosting includes point-in-time recovery or guaranteed retention.

## 5. Post-deploy checks

- Confirm the deployed commit SHA and successful migration logs.
- Confirm /health/ returns healthy and the site uses HTTPS.
- Verify owner login, reviewer login, member login, eligibility and account suspension.
- Verify question attempt and session records persist across app restart/redeploy.
- Confirm the database backup/restore evidence and production email recovery path are current.
- Record the deployment SHA, migration outcome, backup timestamp and acceptance evidence in the pilot signoff.
