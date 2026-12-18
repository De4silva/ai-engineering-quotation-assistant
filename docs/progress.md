# Project progress

This tracker separates implementation, executed checks and remaining acceptance. It is not a predicted grade.

## Verified

- Synthetic catalog: 15 services, five customers and customer/service-group discounts.
- Decimal pricing, explicit missing-discount decisions, revision snapshots, audit and role-checked approval.
- Transactional managed PostgreSQL and real Supabase sign-in for engineering and administration.
- Managed browser workflow: engineer creates, administration prices/submits, engineer approves.
- RAG: 11 synthetic documents, 22 section-aware chunks, real Gemini embeddings and managed pgvector. Development expected-document Recall@5 was 22/22 on answerable cases; similarity alone did not reject the eight unanswerable cases.
- LangChain agent: four read-only tools, external embedding API, Pydantic output, exact excerpt checks and deterministic pricing attached by the server.
- Authenticated assistant browser acceptance: included/excluded scope with sources, unsupported-action refusal, Hebrew question, exact saved totals and unchanged quotation/audit after refresh.
- Cloud CI at implementation commit d477e079: 85 tests with no skips, JavaScript syntax, Compose configuration, Docker build and health smoke passed.
- Repository contains source, README, architecture, Compose and Documentation.md. Final acceptance of every submission deliverable is still required.

See [workflow acceptance](verification-managed-workflow.md), [RAG](verification-rag-foundation.md), [agent development evidence](verification-quotation-agent.md) and [assistant UI acceptance](verification-assistant-ui.md).

## Branch status

PR #1, #2 and #3 are merged. PR #4 adds the agent and its UI, evaluation evidence and safe sign-in diagnostics. It is being prepared for merge approval after current-head checks. The Codespace remains a private development preview.

Sign-in feedback now distinguishes known invalid credentials, unconfirmed accounts, disabled sign-in and rate limiting from unavailable/invalid provider responses, without returning raw provider diagnostics. No credential or role bypass was added.

## Requirements and grading

| Item | Weight | Implemented / remaining |
| --- | --- | --- |
| RAG | 20% | Ingestion, real embeddings, scoped retrieval and cited live answers verified; full frozen-version and held-out answer/refusal evaluation, independent review pending |
| Agent/tools | 20% | Four LangChain tools including external Gemini embedding call; real authenticated UI execution verified; broaden evaluation and remaining role/missing-data cases |
| Structured output | Mandatory | Pydantic output and server citation checks verified in CI and real responses; independent quality review pending |
| External integration | 20% | Drive authentication, approved PDF upload/link, idempotency and real end-to-end export remain |
| FastAPI/architecture/Docker | 20% | Authenticated workflow/assistant and Docker CI verified; full-stack Compose, production hosting and remaining security cases pending |
| Scope/code size | 10% | Single-company educational scope maintained; final unnecessary-code review pending |
| Presentation/docs | 10% | Implementation/evidence documented; final setup, architecture walkthrough, measured results and submission review pending |

## Evaluation limitations

Six policy development questions, including Hebrew, returned expected supported excerpts. Initial refusal pass was 7/8; K29 action classification was refined and passed a focused recheck. Browser acceptance used three additional interactions on a saved approved quotation. Do not combine tuned runs into an overall accuracy claim. The 90% target has not yet been established by a full independent evaluation.

## Next

1. Obtain explicit PR #4 merge approval, merge the tested head and synchronize the cloud runtime.
2. Run all 30 development questions on one frozen version, then a separate held-out set and independent review.
3. Add reviewed/snapshotted quotation scope and exclusions, then generate and visually verify Hebrew RTL PDFs.
4. Authorize and implement Drive export, including retries, duplicate prevention and returned links.
5. Verify full-stack Compose, deploy after hosting access/budget approval, complete remaining tests and every required deliverable.

## User prerequisites

PR #4 merge approval is the next decision. Later milestones require Google Drive authorization and hosting access/budget. No paid resource is authorized by this tracker. Instructor approval for the non-furniture scenario remains a separate prerequisite.
