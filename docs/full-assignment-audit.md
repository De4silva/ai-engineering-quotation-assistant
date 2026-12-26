# Complete assignment audit — 2026-12-24

> 2026-12-26 polish follow-up: memory-only session re-entry, compact Hebrew PDF layout and a broader bilingual development evaluation are tracked in [polish closure](polish-closure-2026-12-26.md). The course coverage below remains the original requirement mapping; the new record distinguishes tested source, provider findings and actual deployment acceptance. Drive continuity remains owner-deferred.

The student-attached **Final Project: AI Business Assistant** and **Additional Info** PDFs were re-read in full against source, tests, repository artifacts and recorded live evidence. The primary assignment has **six mandatory sections, six deliverables and six grading components**. This is implementation coverage, not a prediction of a 100% grade or universal model accuracy.

## Project overview

A real LangChain assistant supports a fictional engineering consultancy's customer-quotation workflow: engineering selects catalog services/quantities; administration applies explicit customer discounts and Hebrew terms; engineering approves the exact revision; administration produces the quotation PDF. The assistant retrieves policies/scope and uses read-only tools. Decimal server code owns prices, VAT and workflow writes. [Flowchart alignment](workflow-diagram-alignment-he.md) identifies the agreed segment; automated phone/email intake, customer signature and downstream drawing/design work are outside it.

The assignment allows another business scenario subject to approval. The owner clarified that fit is assessed in the final grade and no separate advance instructor approval is needed. No instructor endorsement is claimed.

## Mandatory requirements: every item

| Original item | Implemented response and location |
| --- | --- |
| 1a. Business documents **or other input sources** | Eleven synthetic versioned business documents in `app/data/knowledge.json`; validated `SourceDocument` in `app/knowledge.py`. This wording does not require a PDF parser |
| 1b. Chunking and embeddings | Section-aware overlapping `chunk_document`; real Gemini embeddings, 768 dimensions; 22 active chunks |
| 1c. Store/retrieve embeddings | `KnowledgeStore.ingest/search`, PostgreSQL/pgvector cosine search, active-version and service-scope filters; vector/persistence CI |
| 1d. Ollama **or** remote LLM | Remote Gemini chat through `ChatGoogleGenerativeAI` in `app/assistant.py`; Ollama is optional |
| 1e. Grounded answers | Structured retrieved chunk IDs + exact excerpt validation, returned document/version/section metadata; fabricated-citation rejection tests |
| 1f. Insufficient knowledge | Explicit refusal status/reasons with no evidence; source-absence, engineering-judgment and human-action boundaries; policy and regression tests |
| 2a. LangChain agent | Actual `create_agent`, Pydantic `ToolStrategy`, bounded graph execution in `app/assistant.py` |
| 2b. Tool decision/orchestration | Model executes tools in the LangChain graph; server rejects results missing a required tool; scripted-model graph tests and real provider traces |
| 2c. At least three tools | Four: `retrieve_service_knowledge`, `get_pricing_context`, `calculate_quote`, `validate_quote` |
| 2d. External API or MCP tool | Retrieval calls the real Gemini embedding API before managed vector search. MCP is an alternative |
| 3. Pydantic structured output | `GroundedDraft`: constrained status/reasons, forbidden extras, answered/refusal invariants; actually used by the agent, then source-checked server-side |
| 4. External service end-to-end API/MCP | Real Gemini and Supabase APIs; selected document integration in `app/drive.py`, `app/export_service.py`, `app/export_api.py`: owner OAuth, approved-revision PDF upload, durable identity/reuse/audit. Historical real Drive checks exist; **current consent continuity is deferred** |
| 5. FastAPI backend | `app/main.py` registers auth, quotation/workflow, knowledge, assistant, PDF and export endpoints; `/docs`; server role/revision enforcement |
| 6. Compose or hosting | `Dockerfile`, `compose.yaml` web + pgvector; full cloud CI build/start, workflow/PDF/vector checks, web restart and persistence; independent app on Render Free + managed Supabase |

Exact citations do not prove semantic completeness. This audit found and fixed a real single-policy override bug: a supported excerpt could replace a correct refusal to a mixed question. `source-bound-v3` preserves substantive refusals and existing answered evidence, repairs only the known human-action-only over-refusal, and skips obvious compound questions. The lexical guard is conservative. A new live mixed-question run then exposed a separate model-produced partial answer (11/12 expected checks). That failed run is preserved, and a server-side boundary for recognized site-specific engineering quantity/design requests was added in `source-bound-v4`. General capability/service-policy questions remain available. New-version checks are separate from frozen previous evidence; see [stability closure](assistant-stability-closure.md).

The assistant is embedded in the authenticated application; no Telegram/WhatsApp bot was implemented or required. It cannot approve, send, change financial values or perform structural design.

## Deliverables: all six in GitHub

| Deliverable | Repository response |
| --- | --- |
| Complete source | `app/`, `tests/`, `evaluations/`, `infra/`, `tools/`, CI and package/build files |
| README installation/execution | `README.md`, direct cloud setup/install/run/initialization commands, detailed `Documentation.md` |
| Architecture diagram | `docs/architecture.md`, actual components, boundaries and API paths |
| Compose YAML | Root `compose.yaml`, retained even though hosting is also allowed |
| Documentation of components/tools/integrations/challenges/decisions | Root `Documentation.md` and linked design, verification and operational records |
| Everything in GitHub, no separate source files | All required source/docs/diagrams/configuration and recorded evaluation evidence live in the repository; customer PDFs are generated outputs |

[Instructor guide](instructor-review.md) explains independent inspection and the two fictional role identities. They are test login accounts, not mailboxes, and send/receive no email. Passwords and API/database/OAuth secrets are not published. The preserved four-service example is **4463.35 ILS**; the separate fresh three-service test is **3158.00 + 568.44 = 3726.44 ILS**.

## Grading: all six, no grade guarantee

| Component | Weight | Evidence / limit |
| --- | --- | --- |
| RAG quality | 20% | Real embeddings, versioned retrieval, source/refusal validation and frozen evaluation. Old failures remain visible; tuned development results do not establish arbitrary-question accuracy |
| Agent and tools | 20% | Real LangChain graph, four tools, external API tool, structured output, bounded recovery and tool-trace tests |
| External integration | 20% | Real Gemini/Supabase execution and historical Drive upload/reuse/private preview; future Drive window deferred |
| FastAPI, architecture, Docker | 20% | Authenticated APIs, diagram, image/Compose, full cloud/browser/persistence checks and free hosted app |
| Size/unnecessary code | 10% | One-company quotation scope, read-only AI and deterministic financial rules; no speculative multi-tenant/design/messaging subsystem |
| Presentation/documentation | 10% | README, `Documentation.md`, architecture, code walkthrough/demo script, instructor guide and evidence; the student's final explanation remains an instructor judgment |

## Supplemental guidance and honest remaining boundaries

[Additional Info audit](additional-info-audit.md) covers platform alternatives, OAuth lifetime, quotas and file handling. The unused platform examples do not all need implementation. The assignment does not specify a 90% threshold, minimum case count, independent reviewers, video, slide format, PDF parser, Drive specifically, all messaging platforms or MCP specifically. Some are useful project choices or separate owner requests.

No mandatory section or deliverable is missing. Latest CI, source/deployment identity and new provider results belong in [stability closure](assistant-stability-closure.md). The remaining operational boundary is explicit:

The owner supplied the actual approved PDF. Both pages passed [exact-document visual review](verification-hosted-pdf-2026-12-24.md), including Hebrew, mixed numbers, table/units, scope/terms and 4463.35 ILS totals. This is separate from the synthetic fixture.

Drive authorization continuity is paused as requested. This audit changes no credentials/permissions and claims no fresh upload/renewal.

Coverage of every written requirement must not be presented as a guarantee of a 100% grade, zero future provider errors or semantic correctness for every possible question.
