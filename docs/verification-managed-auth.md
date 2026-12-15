# Managed demonstration identity setup

The two demonstration accounts were observed in the dedicated Supabase project.
Their server-managed app_metadata.quotation_role values were assigned and queried:

| Demo login | Assigned role |
| --- | --- |
| engineer@example.com | engineer |
| administration@example.com | administration |

Existing metadata was preserved. The change was restricted to the two verified
demo account identifiers and addresses. No password was read, reset, or committed.
Role assignment is verified in the managed database; an actual application sign-in
and JWT verification against the provider remain pending.

The session-pooler host, port, database and username were inspected in the project's
Connect dialog. Codespaces configuration now contains these non-secret settings and
the public project URL. The pooler avoids requiring the paid dedicated IPv4 add-on.

## Next user action

Store two account-specific GitHub Codespaces secrets, granting repository access
only to ai-engineering-quotation-assistant:

- PGPASSWORD: the database password selected during project creation (not either app user's password).
- SUPABASE_PUBLISHABLE_KEY: the project's publishable key from Connect > Framework.

Use Codespaces secrets, not Actions secrets. Do not paste secret values into chat,
Git, terminal output, or screenshots. The application does not need a service-role
key for its sign-in path. A DATABASE_URL secret is unnecessary when using the
separate PG settings.

After setting secrets, a new/restarted Codespace will receive them. Creating a
Codespace still requires checking the account's included quota/billing.
