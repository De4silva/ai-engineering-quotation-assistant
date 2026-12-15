# Project progress

This tracker distinguishes implementation, executed checks, and provider acceptance. It is not a predicted grade.

## Verified foundation

- Synthetic catalog: 15 services, five customers, customer/service-group discounts.
- Decimal pricing, explicit missing-discount decisions, immutable content revisions and approval workflow.
- Transactional PostgreSQL persistence and audited discount changes.
- Real managed Supabase database connection from GitHub Codespaces.
- Real Supabase sign-in as engineering and administration; signed roles enforced by backend.
- Managed browser acceptance: engineer creates request, administration overrides discount with reason, submits, engineer approves, administration reads approved revision and audit.
- Cloud CI: 50 tests plus Compose configuration, Docker build and container health smoke in prior passing runs. Consult the current PR workflow before merging new changes.
- Source, README, Documentation.md, architecture and Compose are in GitHub. Presence does not mean final acceptance.

See [managed workflow acceptance](verification-managed-workflow.md), [runtime recovery](verification-cloud-runtime.md) and earlier commit-specific verification documents.

## Current branch changes

PR #2 removes an optional nested Docker feature that prevented Codespaces startup, documents cloud acceptance, and updates the refresh control to reread selected quotation details. The refresh UX correction awaits live acceptance after loading the new script. The Codespace is a private development preview, not production hosting.

## Requirement and grading tracker

| Item | Weight | Remaining |
| --- | --- | --- |
| RAG | 20% | Knowledge corpus, chunking, embeddings, pgvector, retrieval/citations, insufficient-info behavior, evaluation |
| LangChain agent/tools | 20% | Actual agent, >=3 tools including external API/MCP, execution evidence |
| Structured output | Mandatory | API Pydantic schemas exist; validated agent output pending |
| External integration | 20% | Google Drive authentication, upload/link, retry behavior and real end-to-end test |
| FastAPI/architecture/Docker | 20% | Full-stack Compose acceptance, production cloud deployment and remaining security/browser cases |
| Scope/code size | 10% | Maintain single-company educational scope and review unnecessary code |
| Presentation/docs | 10% | Final reproducible setup, measured results, challenges/decisions, walkthrough and submission review |

## Next

1. Merge the reviewed cloud-runtime/refresh correction when authorized and verify the updated refresh interaction.
2. Build the synthetic knowledge corpus, RAG pipeline and LangChain structured-output agent.
3. Obtain Gemini credentials when real model calls are ready; never paste credentials in chat.
4. Implement and visually verify Hebrew PDFs, configure Drive integration, test deployment after budget/access approval.
5. Execute evaluation and finish all required deliverables. Instructor approval for the non-furniture scenario remains a separate prerequisite.

## User prerequisites

Supabase project, demo users and the two Codespaces secrets are configured and verified. PR #2 merge approval remains pending. Gemini credentials, Google Drive authorization and hosting access/budget are still needed at their integration milestones. No paid resource is authorized by this tracker.
