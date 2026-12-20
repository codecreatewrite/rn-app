# Production Supabase Data API / PostgreSQL Access Audit

Audit date: 2026-12-20
Project: RN Collective production Supabase PostgreSQL
Status: **Open pilot-blocking security finding**. Read-only audit only; no database privileges, RLS, or API settings changed.

## Confirmed live database state
Read-only queries against production returned:
- 33 tables in the `public` schema.
- Row-level security enabled on 0 tables; disabled on all 33.
- `anon` has table privileges on all 33 tables: 231 privilege rows.
- `authenticated` has table privileges on all 33 tables: 231 privilege rows.
- These grants include broad SELECT/INSERT/UPDATE/DELETE and additional table privileges, not a narrowly scoped read-only public model.

This does **not** prove the Data API is currently enabled or that the tables are reachable through PostgREST. Data API exposure is a separate project setting. It does confirm that if API exposure is enabled, these grants plus disabled RLS would be an unsafe access-control posture. It also means the prior “Data API stays disabled” control must be re-verified in the dashboard.

## Immediate control
- Keep Supabase Data API disabled until a reviewed access model is in place and exposure is verified.
- Django connects directly to PostgreSQL using server-side credentials; browser clients must not use the database connection string or service-role credentials.
- No blanket RLS enablement or blanket revoke was executed. Django application behavior and Supabase API policy are separate; a blanket change could break legitimate app behavior or leave an incomplete security model.

## Required remediation plan
1. Verify and record Data API exposure state and any exposed schemas/views/functions.
2. Inventory each table's owner, Django-only use, and intended API exposure. Current design uses Django server-side authorization, not Supabase Auth JWT policies.
3. Revoke unnecessary `anon` and `authenticated` table privileges in a reviewed migration/change plan. Prefer least privilege; avoid broad public grants.
4. If any table must be exposed via Data API, design table-specific RLS policies aligned to actual identity/ownership. Do not use a generic `auth.uid()` policy without a Supabase Auth integration and matching ownership columns.
5. Verify direct Django connection still works after any changes; test public API denial, intended server-side operations, migrations, backups and rollback.
6. Check grants on sequences, functions, views and default privileges, not tables alone.
7. Record final dashboard setting, SQL change, verification results and rollback method in release evidence.

## Release gate
Do not invite learners or seed private user data until:
- Data API exposure is verified off or a properly reviewed exposure model is deployed;
- unnecessary public-role privileges are removed or justified;
- direct Django app access is verified;
- security tests and rollback plan are documented.

## Evidence queries (read-only)
```sql
SELECT COUNT(*) AS public_tables,
       COUNT(*) FILTER (WHERE c.relrowsecurity) AS rls_enabled,
       COUNT(*) FILTER (WHERE NOT c.relrowsecurity) AS rls_disabled
FROM pg_tables t
JOIN pg_class c ON c.relname = t.tablename
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE t.schemaname = 'public' AND n.nspname = 'public';

SELECT grantee, COUNT(DISTINCT table_name) AS tables_with_grants,
       COUNT(*) AS privilege_rows
FROM information_schema.role_table_grants
WHERE table_schema = 'public'
  AND grantee IN ('anon', 'authenticated')
GROUP BY grantee;
```

Audit is limited to the live PostgreSQL catalogue and grants. It does not establish Data API settings, HTTP reachability, or full schema-level/function/sequence exposure.
