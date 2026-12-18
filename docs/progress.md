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

PR #1 through #5 are merged. PR #6 adds reviewed Hebrew content snapshots, a document editor and authenticated approval-bound PDFs with visual verification. The Codespace remains a private development preview.

Sign-in feedback now distinguishes known invalid credentials, unconfirmed accounts, disabled sign-in and rate limiting from unavailable/invalid provider responses, without returning raw provider diagnostics. No credential or role bypass was added.

## Requirements and grading

| Item | Weight | Implemented / remaining |
| --- | --- | --- |
| RAG | 20% | Ingestion, real embeddings, scoped retrieval and cited live answers verified; frozen development 30/30 and held-out 11/12 status agreement recorded; independent semantic review pending |
| Agent/tools | 20% | Four LangChain tools including external Gemini embedding call; real authenticated UI execution verified; broaden evaluation and remaining role/missing-data cases |
| Structured output | Mandatory | Pydantic output and server citation checks verified in CI and real responses; independent quality review pending |
| External integration | 20% | Drive authentication, approved PDF upload/link, idempotency and real end-to-end export remain |
| FastAPI/architecture/Docker | 20% | Authenticated workflow/assistant and Docker CI verified; full-stack Compose, production hosting and remaining security cases pending |
| Scope/code size | 10% | Single-company educational scope maintained; final unnecessary-code review pending |
| Presentation/docs | 10% | Implementation/evidence documented; final setup, architecture walkthrough, measured results and submission review pending |

## Evaluation limitations

See [frozen evaluation v1](verification-frozen-evaluation.md). All 42 cases completed and pricing attachments matched; development status agreement was 30/30 and held-out 11/12. H02 over-refused an answerable Hebrew discount-policy question. These are automated agreement metrics with assistant inspection, not independent semantic accuracy. The 90% quality target remains unestablished.

## Next

1. Complete real-user document editing, renewed engineering approval and final PDF browser acceptance. PDF rendering, role/stale guards, persistence and visual RTL samples have passed checks; see [PDF evidence](verification-hebrew-pdf.md).
2. Keep the cloud runtime synchronized with the checked main application.
3. Implement Drive export and request its required authorization when the integration is ready, including duplicate prevention and returned links.
4. Verify full-stack Compose, resolve hosting access/budget, complete remaining tests and every deliverable.
5. Obtain independent semantic review and separately version any subsequent evaluations.

## User prerequisites


Future merges are preauthorized, conditional on passing checks. The immediate browser acceptance needs an application sign-in because browser control of the existing app tab was denied by URL policy. Later milestones require Google Drive authorization and hosting access/budget. No paid resource is authorized by this tracker. Instructor approval for the non-furniture scenario remains a separate prerequisite.
