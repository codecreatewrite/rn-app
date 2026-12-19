# Account suspension and reactivation

RN Collective uses Django's built-in user activation flag for account suspension. Suspension is reversible and preserves the user's account, submissions, and practice history.

## Suspend a member

1. Sign in with an authorized site-admin account and open **Admin → Users**.
2. Find the member by username or email and open their account.
3. Clear **Active** and save. Do not delete the account to suspend access.
4. Confirm the member cannot sign in. Their authenticated pages should redirect to login.

## Restore access

1. Open the same user record in Admin.
2. Re-check **Active** and save.
3. Confirm the member can sign in again with their existing password.

## Security and acceptance notes

- Django authentication rejects inactive accounts; a regression test covers sign-in denial and protected dashboard access.
- Reactivation preserves the account and does not require a password reset.
- This is an admin-operated workflow, not a self-service suspension request or a dedicated suspension audit log.
- Before pilot, confirm only trusted admins have Django user-management permission and test the steps in the deployed environment.
