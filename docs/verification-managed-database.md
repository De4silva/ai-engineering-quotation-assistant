# Managed database setup

## Observed live result

The dedicated Supabase project was Healthy in West EU (Ireland).
Schema quotation_app was initialized through the authenticated SQL editor using
the repository schema and synthetic seed. The verification query returned:

| services | customers |
| --- | --- |
| 15 | 5 |

The exact idempotent bootstrap is stored in infra/supabase/bootstrap-demo.sql.
No real company, customer, or financial records were imported.
PUBLIC schema access is revoked. No browser table grants were added.
No database password or API secret is recorded in Git.

## Verification boundary

SQL execution in Supabase is verified. Connectivity from the FastAPI runtime,
the managed authentication flow, and browser workflow acceptance remain pending.
Earlier 47-test cloud CI evidence is in verification-persistence.md.

## Next required setup

Create two password-based fictional demonstration users through Supabase
Authentication > Users > Add user > Create new user. Set passwords privately
and keep auto-confirm enabled for this demonstration; do not send invitations.

Proposed addresses:
- engineer@example.com
- administration@example.com

These are test login identifiers using a reserved example domain, not real
recipients. Creating the users does not assign their application roles.
Role assignment must be performed separately by the project administrator
using trusted app_metadata.quotation_role; user_metadata must not be used.

The UI form is open. Password entry must be performed by the user, not the agent.
After users exist, assign roles, configure server-side environment secrets,
and verify real sign-in without exposing credentials in logs.

## Remaining course work

RAG ingestion/embeddings/retrieval/evaluation, LangChain tools and structured
agent output, Hebrew PDF, Drive API, final cloud deployment and documentation.
