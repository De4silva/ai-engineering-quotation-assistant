# Course requirements and evidence

> Current checkpoint — 2026-12-24: hosted two-role approval and PDF-generation acceptance passed (4463.35 ILS). Source-bound assistant rules, provider recovery limits and repeated development evidence are tracked in [assistant stability closure](assistant-stability-closure.md). Drive continuity is deferred by the owner. Earlier dated deployment and pending lists are historical.

Source: the student-supplied **Final Project: AI Business Assistant** assignment. Re-read on 2026-12-24. The assignment has six numbered mandatory sections, six deliverables, and six grading components. The source assignment mentions scenario approval. The owner clarified that scenario fit will be assessed in the final grade and does not require a separate advance approval; it is not a development or submission gate.

## Current implementation status — 2026-12-24

The original six mandatory sections and six GitHub deliverables were checked again against the attached assignment. Hosted business approval/PDF acceptance passed on 2026-12-24; see [business evidence](verification-business-review-2026-12-24.md). The source-bound assistant changes and repeated-development/PDF visual gates are tracked in [stability closure](assistant-stability-closure.md). Drive integration remains implemented with historical end-to-end evidence, while current continuity is explicitly deferred. [Supplemental guidance audit](additional-info-audit.md) distinguishes optional platforms from requirements. [Instructor guide](instructor-review.md).

## Mandatory requirements

| Assignment requirement | Implementation / evidence | Remaining acceptance |
| --- | --- | --- |
| 1. Business documents, chunking, embeddings, storage/retrieval, grounded answers and insufficient-information handling | `app/knowledge.py`, versioned `app/data/knowledge.json`, pgvector, real Gemini ingestion/retrieval evidence; `app/assistant.py` exact citations/refusal schema; frozen 30 development + 12 held-out results | Frozen v1 H02 remains a recorded failure. Later source-bound rules and repeated development checks have separate identities; see stability closure. Status agreement is not general semantic accuracy |
| 2. LangChain agent, tool use/chain, at least 3 tools, at least one external API/MCP tool | LangChain `create_agent`, 4 tools: knowledge retrieval, saved pricing, deterministic calculation, validation. Knowledge tool calls the external Gemini embedding API. CI scripted-model orchestration and recorded live provider/UI evidence | Post-renewal hosted acceptance passed; confirm the grading access window |
| 3. Pydantic structured output | `GroundedDraft` and API schemas, extra-field rejection, server-side excerpt/source validation | Explain schema and validation in presentation |
| 4. External service, working end-to-end API/MCP | Real Supabase authentication/database and Gemini execution are recorded. The selected document integration is Google Drive; approval-bound upload, durable ID/bytes, retries, audit and UI are implemented/tested with simulated Google responses | Real owner OAuth, approved Hebrew PDF upload, repeated-file reuse and private Drive preview verified on 2026-12-21; see `docs/verification-live-drive.md`. Client-secret replacement, renewed consent, refresh-token deployment and new-upload/reuse verification passed; confirm the grading window |
| 5. FastAPI exposing main functionality | Authenticated quotation, workflow, assistant, knowledge, PDF and export endpoints; OpenAPI at `/docs` | Current hosted real-user acceptance repeated after recovery; retain credential lifecycle gates |
| 6. Docker Compose or hosted components | Dockerfile and full Compose cloud CI: web + pgvector, workflow/PDF/vector roundtrip and restart persistence passed at 5d535baf / run 50581548182 | Keep final-head CI green. Separate paid production hosting is not explicitly required by this alternative |

## Deliverables: all in GitHub

| Required deliverable | Repository location | Acceptance |
| --- | --- | --- |
| Complete source repository | `app/`, `tests/`, `evaluations/`, `infra/`, CI | Implemented; latest CI and hosted business acceptance are recorded separately from historical checkpoints |
| README with install/run instructions | `README.md`, detailed `Documentation.md` | Cloud-only setup and secrets documented |
| Architecture diagram | `docs/architecture.md` | Implemented boundaries, source-bound policy validation and deferred Drive continuity are labelled |
| Docker Compose YAML | `compose.yaml` | Full-stack cloud CI passed; keep latest checks green |
| Documentation: components, tools, integrations, challenges, decisions | `Documentation.md`, linked design and verification records | Present; final accuracy review required |
| No separate submission files | Repository holds all source, docs, evaluation records, presentation and demo script | Optional generated PDFs are reproducible outputs, not a separate source submission |

## Grading tracker: not a predicted grade

| Component | Weight | Evidence / remaining |
| --- | --- | --- |
| RAG quality | 20% | Real 22/22 expected-document Recall@5 on answerable development cases; frozen status agreement 30/30 and 11/12; independent semantic review pending |
| Agent/tools | 20% | 4 implemented tools, external API tool, Pydantic and LangChain orchestration; live evidence and CI |
| External integration | 20% | Real external Auth/AI evidence; selected Drive workflow code/tests complete, real Drive authorization/upload/reuse/private preview verified |
| FastAPI/architecture/Docker | 20% | APIs, architecture and complete Compose/restart acceptance; current hosted browser acceptance passed after recovery; credential lifecycle checks remain |
| Scope/unnecessary code | 10% | One fictional company, minimal UI, deterministic pricing, no engineering design, no autonomous writes or speculative multi-tenant platform |
| Presentation/documentation | 10% | README, design/evidence, presentation and demo script in repository; independent-review instructions prepared; final operational handoff pending |

The 90% semantic-quality target is a project acceptance target, not a percentage stated in the original assignment. The original assignment does not mandate Cloud Run, Google Drive specifically, a slide deck file format, independent reviewers, a video, or a specific number of evaluation questions. Those are project choices or useful evidence, not extra course requirements. Do not omit any original requirement because a project choice is pending.

## Flowchart scope

[Hebrew diagram alignment](workflow-diagram-alignment-he.md) maps the agreed quotation-preparation segment. Manual request entry, engineering selection, administration pricing, engineering review and PDF generation are implemented. Automatic email/phone intake, customer signatures and the downstream drawing repository/design/export process are outside the agreed scope. Drive PDF storage must not be described as sending engineering drawings abroad.
