# RN Collective — Assigning Content Reviewers

RN Collective uses Django's **Content Reviewers** group for access to the submission review queue. A reviewer can approve or reject learner-submitted questions and resources without being a site administrator.

## Assign a reviewer

1. Sign in as the site superuser at `/admin/`.
2. Open **Authentication and Authorization → Groups** and add a group named exactly `Content Reviewers`.
3. Open the group and save it. No broad Django model permissions are needed for the custom review queue.
4. Open **Accounts → Users**, select the trusted academic reviewer account, and add it to the `Content Reviewers` group.
5. Ensure the reviewer account's **Staff status** remains unchecked and **Superuser status** remains unchecked.
6. The reviewer signs in normally and opens `/review/`. They can approve/reject pending questions and resources, but should not have access to the Django admin site.

Site superusers retain review access. Ordinary users and generic staff accounts do not automatically receive review queue access.

## Remove reviewer access

Remove the account from the `Content Reviewers` group. Review authorization checks group membership on each request, so the role is removed without changing the user's password or account status.

## Security note

Only assign this role to trusted people authorized to verify nursing learning content, sources and distribution rights. Approval publishes submitted content to learners. Reviewer role assignment is an admin action and must never be exposed as a public self-service option.
