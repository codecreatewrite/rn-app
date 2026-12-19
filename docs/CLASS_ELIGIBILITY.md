# Class eligibility and invite-code operations

RN Collective is a cohort-limited learning site, not open public enrollment. The public landing page and health endpoint remain public; learner dashboard, study tracks/library, practice, profile, saved items and class directory require login and active cohort membership. Only superusers bypass cohort eligibility for administration. Ordinary staff and Content Reviewers must have active cohort membership to enter learner areas; reviewer queue access is separately role-gated. Reviewer access to the moderation queue remains role-gated separately.

## Registration policy

- The owner supplies a shared class invite code out-of-band to target 400L classmates.
- Configure it as the deployment secret/environment variable `RN_CLASS_INVITE_CODE`; never commit it to source control or paste it into public announcements.
- The registration form validates the code server-side using a constant-time comparison. It does not echo the code in the page or errors.
- New accounts are assigned to the first active Cohort record. For this single-class pilot, keep exactly one cohort active and name it clearly (for example, RN Collective 400L).
- Enrollment is closed if the invite code is blank or no Cohort is active.
- Existing accounts without a cohort are not auto-enrolled; the owner assigns the correct Cohort in Django Admin after confirming membership.

## Owner setup

1. In Render, open the web service Environment settings and add a strong, unique `RN_CLASS_INVITE_CODE` value. Keep it private.
2. In Django Admin → Cohorts, create the target class Cohort and mark it active. Deactivate any other cohort.
3. Ensure the site owner account is a superuser. Cohort management is an owner/admin operation; do not grant cohort model permissions to ordinary reviewers.
4. Share the code privately with the intended class through the existing WhatsApp group or another trusted channel.
5. To rotate, replace the Render environment value and redeploy/restart the service. Existing members remain enrolled; the old code immediately stops working for new registrations.
6. To temporarily stop enrollment, clear the environment value. To suspend class access for everyone in a cohort, deactivate that cohort; this blocks member access until reactivated.

The code is a shared enrollment gate, not proof of a person's identity. Keep it in the class group, rotate it if it spreads outside the cohort, and check cohort assignments periodically. No email verification is currently part of registration.
