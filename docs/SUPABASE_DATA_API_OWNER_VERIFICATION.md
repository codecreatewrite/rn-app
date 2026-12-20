# Owner verification — Supabase Data API exposure

This is a manual dashboard check because the connected Supabase tools can inspect PostgreSQL catalogues and grants but cannot read the project's Data API exposure toggle.

Project reference: `dpcwukhetuosxmfuljaq`

## Verify without changing anything
1. Open the production Supabase project in the Dashboard.
2. Navigate to **Integrations → Data API → Settings** (dashboard labels may vary slightly).
3. Inspect whether the Data API is enabled, which schemas are exposed, and whether default grants are enabled for new tables.
4. Record the setting and exposed schema list in the release-gate record. Do not copy/paste API keys, database connection strings, JWT secrets or passwords into chat or GitHub.
5. If the Data API is enabled, treat this as urgent: pause any learner onboarding and do not use browser Supabase clients until a reviewed lockdown/policy plan is in place. The Django app currently uses server-side database access.
6. If it is already disabled, record that exact setting. This reduces HTTP exposure but does not remove the risky grants/RLS posture from the database; proceed with the planned hardening review.

## Before any SQL change
- Verify the Render Django connection role using the deployed app's exact configuration without printing credentials. The Supabase SQL audit session reports `postgres` with `rolbypassrls=true`, but that alone does not prove Render uses the same role.
- Rehearse `docs/proposed_public_schema_rls_lockdown.sql` in a disposable/staging database and confirm login, admin, learner/reviewer workflows, migrations, backups and rollback.
- The proposed SQL enables RLS on all 33 public app/Django tables with no policies. This is intentionally deny-by-default for anon/authenticated; it is not a complete role/grant audit and may block any other public API use.
- Do not run in production until the owner explicitly approves the change after reviewing evidence and rollback.

## Current status
Dashboard Data API setting and HTTP reachability remain unverified in the assistant's connected read-only access. No setting or production database privilege/RLS has been changed.
