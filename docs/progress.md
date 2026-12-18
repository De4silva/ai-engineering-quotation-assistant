# Project progress

This tracker distinguishes implementation, executed checks, and provider acceptance. It is not a predicted grade.

## Verified foundation

- Synthetic catalog: 15 services, five customers, customer/service-group discounts.
- Decimal pricing, explicit missing-discount decisions, immutable content revisions and approval workflow.
- Transactional PostgreSQL persistence and audited discount changes.
- Real managed Supabase database connection from GitHub Codespaces.
- Real Supabase sign-in as engineering and administration; signed roles enforced by backend.
- Managed browser acceptance: engineer creates request, administration overrides discount with reason, submits, engineer approves, administration reads approved revision and audit.
- Cloud CI: 79 tests plus Compose configuration, Docker build and container health smoke in prior passing runs. Consult the current PR workflow before merging new changes.
- Source, README, Documentation.md, architecture and Compose are in GitHub. Presence does not mean final acceptance.

See [managed workflow acceptance](verification-managed-workflow.md), [runtime recovery](verification-cloud-runtime.md) and earlier commit-specific verification documents.

## Current branch changes

PR #2 is merged and the cloud checkout was synchronized. The refresh UX correction awaits browser acceptance after the new script is loaded. The Codespace remains a private development preview.

PR #3 is authorized and merged. It adds 11 synthetic knowledge documents, section-aware chunks, versioned citations, Gemini embedding adapter, private pgvector storage and scoped authenticated retrieval. 65 tests and Docker CI passed. Real Gemini embedding access is verified; 11 active documents and 22 chunks are stored in managed pgvector. Live development evaluation recalled the expected document in all 22 answerable cases at top five. All eight unanswerable cases returned context, so answerability and grounded-answer quality remain unverified. See [RAG verification](verification-rag-foundation.md).

PR #4 implements a read-only LangChain agent, four server-bound tools, ToolStrategy/Pydantic output, exact excerpt validation, snapshot checks and a quotation assistant UI. 79 tests plus Docker checks passed on initial and updated implementation commits. A complete live four-tool structured answer is verified with gemini-3.1-flash-lite after other candidate models returned 404/503/504 errors. See [agent verification](verification-quotation-agent.md). No answer-quality score is claimed.

## Requirement and grading tracker

| Item | Weight | Remaining |
| --- | --- | --- |
| RAG | 20% | Real embedding/ingestion/retrieval and development Recall@5 verified; authenticated API acceptance, grounded answers, refusal quality and held-out evaluation pending |
| LangChain agent/tools | 20% | Four tools and actual LangChain graph implemented and CI verified; live four-tool trace observed; completed live smoke verified; development positive/refusal cases recorded with an initial failure and focused fix; full frozen/held-out evaluation and UI acceptance pending |
| Structured output | Mandatory | Pydantic agent output and exact excerpt checks implemented/CI verified; complete live structured answer verified; development semantic/refusal checks recorded; independent/frozen/held-out evaluation pending |
| External integration | 20% | Google Drive authentication, upload/link, retry behavior and real end-to-end test |
| FastAPI/architecture/Docker | 20% | Full-stack Compose acceptance, production cloud deployment and remaining security/browser cases |
| Scope/code size | 10% | Maintain single-company educational scope and review unnecessary code |
| Presentation/docs | 10% | Final reproducible setup, measured results, challenges/decisions, walkthrough and submission review |

## Next

1. Broaden the successful live smoke to refusal and multilingual evaluation before claiming overall answer quality.
2. Verify authenticated retrieval, assistant UI and refresh control after a fresh app sign-in.
3. Run development answer/refusal evaluation and a held-out set, then request PR #4 merge approval with explicit remaining limitations.
4. Implement and visually verify Hebrew PDFs, configure Drive integration, test deployment after budget/access approval.
5. Execute evaluation and finish all required deliverables. Instructor approval for the non-furniture scenario remains a separate prerequisite.

## User prerequisites

Supabase project, demo users and the two Codespaces secrets are configured and verified. PR #2 was authorized and merged. Gemini is configured and verified. PR #3 is merged. PR #4 review/merge authorization, Google Drive authorization and hosting access/budget remain prerequisites at their milestones. No paid resource is authorized by this tracker.

Live agent development evidence: six policy cases (including Hebrew) returned expected supported excerpts. Initial refusal pass was 7/8; K29 was refined and passed a focused recheck. Do not aggregate tuned runs into an overall accuracy claim. Independent review and complete frozen-version/held-out evaluation remain open.
