# Production Supabase Data API / PostgreSQL Access Audit

Audit date: 2026-12-20
Project: RN Collective production Supabase PostgreSQL
Status: **Critical, open pilot-blocking security finding**. Read-only audit only; no database privileges, RLS, or API settings changed.

## Confirmed live database state
Read-only queries against production returned:
- 33 tables in the `public` schema.
- Row-level security enabled on 0 tables; disabled on all 33.
- `anon` has table privileges on all 33 tables: 231 privilege rows.
- `authenticated` has table privileges on all 33 tables: 231 privilege rows.
- Grants include broad SELECT/INSERT/UPDATE/DELETE and additional table privileges, not a narrowly scoped public model.
- Supabase's live table/security advisory classifies this as **critical** and warns that the tables are fully exposed to the `anon` and `authenticated` roles used by Supabase client libraries; it states that anyone with the anon key could read or modify rows when these grants and disabled RLS are combined.
- A read-only SQL session reports `current_user = postgres`, `rolsuper = false`, and `rolbypassrls = true`. This is evidence about the audit connection only; verify the actual Render Django connection role without revealing its connection string or credentials.

## Broader schema inventory (read-only)
A full non-system schema table listing also showed:
- `auth`: 27 tables, `anon`/`authenticated` have schema USAGE, but the table-privilege query returned no table grants for these roles. Several newer Supabase-managed auth/OAuth tables have RLS disabled in catalogue output; do not treat them as exposed based on RLS alone without checking API exposure and object grants.
- `storage`: 10 tables, RLS enabled on all listed tables; `anon` and `authenticated` have grants on 7 tables (16 privilege rows each). Review policies, buckets and intended public/private objects before changing.
- `realtime`: 3 tables, mixed RLS status; `anon` and `authenticated` have grants on 2 tables (4 privilege rows each). Treat as Supabase-managed, not an app table; verify platform configuration and intended exposure.
- `vault`: 1 table with RLS disabled, but `anon`/`authenticated` lack schema USAGE in the current privilege query.
- `extensions`, `graphql` and `graphql_public` report schema USAGE for public roles; no public app base tables were listed in those schemas.

The exposed-schema/Data API configuration itself is still not directly verified. Schema USAGE and table grants are separate controls; this inventory is a privilege snapshot, not a complete HTTP reachability test.

## Exposure caveat
The project Data API dashboard setting and actual HTTP reachability were not directly verified in this audit. The live Supabase security advisory is a serious exposure warning, not a substitute for confirming the Data API setting and testing API reachability. Treat the risk as critical until those checks establish otherwise.

## Immediate control
- Keep Supabase Data API disabled until a reviewed access model is in place and exposure is verified.
- Browser clients must not use the database connection string or service-role credentials.
- Django is designed to connect directly to PostgreSQL using server-side credentials and enforce authorization in Django.
- No production RLS enablement, privilege revocation or API setting change was executed.

## Candidate least-privilege plan — review before applying
1. Verify and record Data API exposure state and any exposed schemas/views/functions.
2. Verify the exact Django database role used by Render, without displaying or exporting its connection string.
3. Inventory all public tables and non-table objects, their purpose, and whether they are Django-only or intentionally API-exposed. The current design has no Supabase Auth JWT ownership model.
4. If the app remains Django-only, consider enabling RLS on all public tables as defense in depth with **no anon/authenticated policies**, and revoke unnecessary `anon`/`authenticated` privileges. RLS with no policies denies public-role row access; a Django role with BYPASSRLS should continue to work, but this must be verified in staging against the exact app role and all app workflows.
5. If any table must be exposed through the Data API, design table-specific policies against the actual identity/ownership model. Do not use a generic `auth.uid()` policy without Supabase Auth integration and matching ownership columns.
6. Review Supabase-managed `auth`, `storage`, `realtime`, `vault`, schema grants and intended exposures separately; do not apply app-table RLS/revokes indiscriminately.
7. Check grants on sequences, functions, views, schemas and default privileges, not tables alone.
8. Before production change, take/verify an appropriate backup, rehearse SQL on a disposable/staging database, test Django CRUD/auth/migrations, test anonymous API denial, and prepare a reviewed rollback.
9. Record final dashboard setting, SQL change, exact verification results and rollback method in release evidence.

## Prepared SQL (not executed)
`proposed_public_schema_rls_lockdown.sql` contains explicit `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` statements for the 33 current public tables and no policies. It is a review artifact only. Running it would block anon/authenticated row access by default; it may be appropriate as a public-schema lockdown if the Django runtime role bypasses RLS, but that role must be confirmed and tested first. Do not execute without owner approval, backup, staging rehearsal and rollback plan.

## Release gate
Do not invite learners or seed private user data until:
- Data API exposure is directly verified off or a reviewed exposure model is deployed;
- public-role privileges and RLS are hardened and verified;
- actual Render Django DB role is confirmed and app access is tested;
- API denial, intended server-side operations, migrations, backup/restore and rollback are demonstrated.

## Evidence queries (read-only)
```sql
SELECT COUNT(*) AS public_tables,
       COUNT(*) FILTER (WHERE c.relrowsecurity) AS rls_enabled,
       COUNT(*) FILTER (WHERE NOT c.relrowsecurity) AS rls_disabled
FROM pg_tables t
JOIN pg_class c ON c.relname = t.tablename
JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE t.schemaname = 'public' AND n.nspname = 'public';

SELECT table_schema, grantee, COUNT(DISTINCT table_name) AS tables_with_any_grant,
       COUNT(*) AS privilege_rows
FROM information_schema.table_privileges
WHERE table_schema NOT IN ('pg_catalog', 'information_schema')
  AND grantee IN ('anon', 'authenticated', 'PUBLIC')
GROUP BY table_schema, grantee
ORDER BY table_schema, grantee;

SELECT current_user, session_user, rolsuper, rolbypassrls
FROM pg_roles
WHERE rolname = current_user;
```

Audit is limited to live PostgreSQL catalogue, grants and the Supabase table security advisory. It does not directly establish the project Data API setting or successful HTTP reachability. No remediation SQL has been run.
