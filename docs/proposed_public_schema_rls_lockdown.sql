-- RN Collective production Supabase public-schema RLS lockdown proposal.
-- READ THIS BEFORE EXECUTION:
--   * This is prepared SQL only; it has NOT been run.
--   * Enabling RLS without policies blocks anon/authenticated row access.
--   * Confirm the Render Django connection role has BYPASSRLS (or equivalent)
--     and test all app operations/migrations in staging before production.
--   * This does not replace Data API dashboard verification, privilege review,
--     sequence/function/view/default-grant review, backups or rollback testing.
--   * Do not add broad public policies to "make the app work". Django is the
--     intended server-side app access path; Supabase client API is not used.
--   * Review owner approval before running against production.

BEGIN;

ALTER TABLE public.django_migrations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.django_content_type ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.auth_permission ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.auth_group ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.auth_group_permissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.accounts_cohort ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.accounts_user ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.accounts_user_groups ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_studyfocus ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_subject ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_track ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_announcement ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_studyresource ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_resourceprovenance ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_topic ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_topicdiscussionpost ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questions_question ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.accounts_user_saved_questions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.accounts_user_saved_study_resources ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.accounts_user_saved_topics ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.accounts_user_user_permissions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.django_admin_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.axes_accessattempt ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.axes_accesslog ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.axes_accessfailurelog ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.axes_accessattemptexpiration ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_learnerfeedback ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.practice_practicesession ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.practice_questionattempt ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.questions_questionqualityfeedback ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.review_contentreviewdecision ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.django_session ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.curriculum_topic_tracks ENABLE ROW LEVEL SECURITY;

COMMIT;

-- Verification query after an approved staging run:
-- SELECT n.nspname, c.relname, c.relrowsecurity
-- FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
-- WHERE n.nspname = 'public' AND c.relkind = 'r'
-- ORDER BY c.relname;
