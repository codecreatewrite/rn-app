# Supabase Public-Table Grants and RLS — Owner Security Decision

Date: 2026-12-20  
Status: read-only audit finding; no SQL applied.

## Verified observations

- Supabase project: rn-app (`dpcwukhetuosxmfuljaq`), currently reports `ACTIVE_HEALTHY`.
- Supabase `list_tables` shows 32 public Django tables with RLS disabled.
- Read-only query of `information_schema.role_table_grants` confirms `anon` and `authenticated` each have `SELECT`, `INSERT`, `UPDATE`, `DELETE`, `REFERENCES`, `TRIGGER`, and `TRUNCATE` grants across all 32 public tables.
- Supabase Security Issues check currently reports zero findings. Prior review disabled the Supabase Data API as mitigation, but the current Dashboard Data API setting was not independently verified during this audit.
- The Django app uses direct PostgreSQL connections from the Render service; it does not use Supabase client APIs for app data access.

## Risk

If Supabase Data API is enabled while broad grants and RLS-off tables remain, an API client with the project public key may be able to access or alter learner records, practice sessions, questions, moderation data and admin-related tables. This must not be assumed safe just because the current Security Issues view is empty.

## Owner decision / required action

1. Reconfirm in Supabase Dashboard → Integrations → Data API that Data API remains disabled.
2. Keep it disabled unless a separate, reviewed API access model is required.
3. Decide whether to retain the disabled-API mitigation only, revoke unused `anon`/`authenticated` table grants as defense in depth, or implement carefully designed RLS policies for a future client API.
4. Do not run the generated RLS SQL below as a standalone fix without designing and testing policy coverage. RLS enabled with no policies blocks client-role access; policy design must account for cohort eligibility, private user progress, reviewer/admin boundaries, content publication, submissions, and moderation. Django's privileged direct DB role and any migration/restore procedures must be verified separately.

## Supabase-generated RLS enablement SQL (not applied)

```sql
ALTER TABLE "public"."django_migrations" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."django_content_type" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."auth_permission" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."auth_group" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."auth_group_permissions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."accounts_cohort" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."accounts_user" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public"."accounts_user_groups" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_studyfocus" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_subject" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_track" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_announcement" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_studyresource" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_resourceprovenance" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_topic" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_topicdiscussionpost" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.questions_question" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.accounts_user_saved_questions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.accounts_user_saved_study_resources" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.accounts_user_saved_topics" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.accounts_user_user_permissions" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.django_admin_log" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.axes_accessattempt" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.axes_accesslog" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.axes_accessfailurelog" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.axes_accessattemptexpiration" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.curriculum_learnerfeedback" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.practice_practicesession" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.practice_questionattempt" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.questions_questionqualityfeedback" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.review_contentreviewdecision" ENABLE ROW LEVEL SECURITY;
ALTER TABLE "public.django_session" ENABLE ROW LEVEL SECURITY;
```

Note: Supabase's tool-generated remediation SQL was returned for review only. It does not create policies or change grants, and it was not executed. Review exact table ownership and app DB role behavior before applying any SQL.

## Pilot gate

Reconfirm the Data API is disabled, document owner acceptance, and re-run the security advisor/grant audit before real cohort data is added. If client APIs are ever enabled, this is a blocker until least-privilege grants and tested RLS policies are in place.
