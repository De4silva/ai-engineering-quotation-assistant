# Project progress

Reports distinguish implementation, tests, and real provider verification. This is not a predicted grade.

## Implemented

- Versioned synthetic catalog (15 services, five customers), customer/service-group discounts.
- Decimal calculations and explicit missing-discount decisions.
- Immutable quotation content revisions, review/return/approve rules and audit records.
- PostgreSQL transactional aggregate persistence, schema version 1, restart-safe reads.
- Fixed lock order, atomic discount/profile/audit writes, stale-edit rejection.
- Supabase asymmetric JWT verification with issuer/audience/expiry checks.
- Roles read from signed app_metadata.quotation_role, never user_metadata or request bodies.
- Authenticated workflow API and English browser workspace for engineering/administration.
- Browser access token kept in memory; passwords not persisted by application code.
- Docker Compose includes PostgreSQL with a named volume and no public database port.
- GitHub Actions tests against disposable PostgreSQL, including concurrent edits and API review workflow.

## Verification

Cloud CI passed all 47 tests against disposable PostgreSQL, plus Compose validation, Docker build and container health check. Tested commit: cedfea26ce25328d0858bfa40e9bd330670a85a3. [Run](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/49510132789). See verification documents
for commit-specific evidence. Browser interaction and a real Supabase login are not verified
until the external project is configured. A mock JWT test is not provider integration proof.

## Requirements still incomplete

| Course item | Remaining |
| --- | --- |
| RAG, 20% | Knowledge documents, chunking, embeddings, pgvector persistence, retrieval/citations, insufficient-info handling, evaluation |
| LangChain agent/tools, 20% | Real agent, >=3 tools, external tool integration, agent execution evidence |
| Structured output | Pydantic API schemas exist; agent-generated structured output pending |
| External integration, 20% | Google Drive authentication/upload/link and real end-to-end test |
| FastAPI/architecture/Docker, 20% | Real managed configuration, browser verification, deployment, full-stack smoke test |
| Size/unnecessary code, 10% | Keep single-company scope, avoid unrelated workflows |
| Presentation/documentation, 10% | Final setup, results, decisions and demo walkthrough |

All deliverables remain in GitHub. README, Documentation.md, architecture, Compose and source
exist, but their presence is not completion of the whole assignment.

## Next

1. Verify persistence/auth code in cloud CI.
2. Prepare AI/RAG, PDF and external export components.
3. Configure external providers when user access is required.
4. Validate real login, AI calls, Drive upload, Hebrew PDF and final cloud deployment.

## User actions not yet completed

A dedicated Supabase project and assigned demonstration users, Gemini API credentials,
Google Drive OAuth configuration, and a hosting budget are not yet provided.
No managed project or paid subscription has been provisioned.

## Managed setup update

- Supabase project Healthy, schema and synthetic master data initialized; 15 services and five customers verified.
- Both demo users created by the student; engineering and administration roles assigned and verified in app_metadata.
- Non-secret project connection defaults added to Codespaces configuration.
- Raw database password support added without URI concatenation.
- Next prerequisite: two Codespaces secrets (PGPASSWORD and SUPABASE_PUBLISHABLE_KEY).
- Actual managed application sign-in/database connectivity remains unverified until the cloud runtime receives these secrets.
