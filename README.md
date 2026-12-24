# AI Engineering Quotation Assistant

> Current checkpoint — 2026-12-24: hosted two-role approval and PDF-generation acceptance passed (4463.35 ILS). Source-bound assistant rules, provider recovery limits and repeated development evidence are tracked in [assistant stability closure](docs/assistant-stability-closure.md). Drive continuity is deferred by the owner. Earlier dated deployment and pending lists are historical.

Educational final project for a fictional engineering consultancy. The real-world workflow is inspiration only; no real company branding, customer data, or confidential price lists are included.

## Current availability

**The hosted quotation workflow, two-role approval and approved Hebrew PDF generation passed on 2026-12-24. The newest preserved example is DEMO — Business review 2026-12-24, Approved revision 3, total 4463.35 ILS. Exact assistant release/evaluation and hosted-PDF visual status are recorded in the stability closure linked above.**

Cloud recovery preparation: database connection failures now return safe JSON 503 responses, and the client handles non-JSON proxy/PDF errors. The tested runtime was deployed and database synchronization subsequently restored connectivity; see the [recovery evidence](docs/verification-recovery-2026-12-23.md) and [remaining owner session](docs/recovery-session-he.md).

## Assistant consistency and availability

The agent still uses four read-only tools and Pydantic. After normal tool/citation validation, narrow English/Hebrew rules use exact canonical retrieved policies to stabilize missing-discount explanations and undefined commercial-value/existence questions. Unsupported phrasing falls back to normal source validation. One transient provider retry is shared across model/embedding calls; quota/auth/schema errors are not automatically retried. No universal accuracy or free-tier availability guarantee is made. [Implementation and preserved evidence](docs/assistant-stability-closure.md).

## Instructor access

[Open the cloud application](https://ai-engineering-quotation-assistant.onrender.com) and follow the [independent review guide](docs/instructor-review.md). Two application roles are required; passwords are delivered privately through the course. Free hosting may take time to wake. Hosted two-role workflow, grounded answer/refusal retry, approved Hebrew PDF and new/reused Drive export passed; see [hosted acceptance](docs/verification-hosted-review.md). Post-renewal Drive acceptance passed; grading-window confirmation and private password delivery remain. GitHub is public.

## Status

The quotation workflow, real Supabase sign-in, managed persistence, read-only LangChain/Gemini assistance and reviewed Hebrew PDF generation are implemented. Live RAG evidence covers 11 synthetic documents and 22 chunks. Frozen agent status agreement was 30/30 development and 11/12 held-out, with pricing attachments matching in all 42 cases; independent semantic review remains optional additional evidence. The later repeated development checks are separate, tuned evidence, not a replacement for the frozen v1 scores. Full Compose workflow, vector storage, PDF and restart persistence have passed cloud CI.

Approval-bound Google Drive export passed real owner OAuth, managed-role approval, PDF upload, repeated-export reuse and private Drive preview on 2026-12-21. See [live integration evidence](docs/verification-live-drive.md). Hosted independent-instructor workflow acceptance passed on 2026-12-22 and was repeated after database recovery on 2026-12-23; Post-renewal Drive acceptance passed; grading-window confirmation and private course handoff remain. Per the owner, scenario fit is assessed in final grading and requires no separate advance approval. Codespaces is a private development preview, not permanent production hosting. See [requirements/evidence](docs/requirements-traceability.md), [progress](docs/progress.md), [Drive setup](docs/drive-export.md) and [final demo](docs/demo-and-handoff.md).

## Problem and scope

Engineers select approved service codes and billable quantities. Administration prepares a quotation using a versioned price list and customer discounts. An engineer reviews the completed quotation before final PDF generation.

The application assists administration; it does not design structures, select engineering solutions, calculate construction quantities from drawings, generate engineering drawings, or manage post-quotation work. Profitability estimation is out of scope without cost data.

Development and execution must be cloud-based, with no development installation required on the student's computer. The initial UI, code, and documentation are English. Customer quotations are Hebrew with right-to-left layout.

## Approved workflow

1. Engineer selects customer, project, service codes, and quantities in the interface.
2. Administration completes missing customer/project data and reviews pricing.
3. The application retrieves applicable customer/service-group discounts.
4. Deterministic code calculates the quotation; the LLM never supplies authoritative prices or totals.
5. The assistant retrieves approved service scope, exclusions, and procedures with sources and prepares draft content.
6. Administration submits a complete revision for engineering review.
7. Engineer approves or requests changes.
8. Administration generates the approved Hebrew PDF and exports it to Google Drive.

Statuses: Draft, Pending Review, Changes Requested and Approved. Export completion is stored in a separate artifact journal and audit event; it is not delivery to the customer or a new approval status.

## Pricing and discount rules

- Every service has an immutable identifier, service group, English/Hebrew labels, billing unit, and versioned base price.
- Discounts are customer-specific and service-group-specific, not one global percentage per customer.
- A missing discount is distinct from an explicitly approved 0% discount. Missing decisions block submission/approval but not saving a draft.
- Administration can override a discount with a required reason. Keep original discount, replacement discount, actor, and timestamp.
- A discount entered for one quotation stays quotation-specific unless administration explicitly saves it to the customer profile for that service group.
- Each quotation revision stores a snapshot of its prices, discounts, tax rate, calculation policy, and customer-facing content. Later master-data changes must not silently change saved quotations.
- Refreshing a draft from current pricing requires an explicit action. Editing an approved quotation creates a new revision and requires renewed approval.
- Customer PDFs show final discounted prices, not the internal discount breakdown. Administration sees the breakdown.
- Currency: ILS. Base prices exclude VAT. Demo VAT: 18%, configurable and snapshotted; this application is not a tax invoicing system.
- Line net = base unit price x quantity x (1 - discount percentage / 100).
- Use Decimal, rounding half up to two decimal places for each discounted line. Subtotal is the sum of rounded lines. VAT is calculated on subtotal and rounded to two places. Total = subtotal + VAT.
- No stacked discounts. Unknown service codes, missing prices, nonpositive quantities, and discounts outside 0-100% must fail validation.
- Supported initial billing units: plan, visit, and consultation hour. Technical numbers such as floor 22 are not billable quantities.

## Demonstration data

Use a fictional company with approximately 15 services, five fictional customers, and synthetic examples. Initial service groups: scaffolding/temporary platforms, safety railings/opening closures, and engineering consultation. Initial price data is imported from a version-controlled CSV into PostgreSQL. All fixtures must be clearly labelled synthetic.

## Document output

Hebrew PDF containing fictional company details, customer/contact details, quotation identifier and revision, date, project details, service descriptions and approved scope, quantities, discounted prices, subtotal, VAT, total, approved exclusions, and terms. Proposed demonstration validity: 30 days, editable with an audit reason. Include both unit price and line total to avoid ambiguity when quantity exceeds one.

Do not invent payment terms or scope commitments. Use approved fictional template text. Draft previews must be clearly marked and must not be exportable as final approved documents.

## RAG design

Knowledge sources: synthetic service-scope documents, exclusions, discount policy, and quotation preparation procedures. Price and discount amounts come from exact database lookups, not semantic search.

Start with section-aware chunks around 400-700 tokens, a fixed multilingual embedding model, PostgreSQL/pgvector storage, and up to five retrieved chunks filtered by active source versions and service context where applicable. Tune these initial parameters against evaluation cases.

Retain document identifier, version, section identifier, and source text for citations. The assistant must identify insufficient evidence and ask for clarification rather than inventing content. Treat retrieved document text as data, never as authority to change tools or approvals.

## LangChain agent and structured output

Use one read-only LangChain agent with these four implemented tools:

| Tool | Responsibility |
| --- | --- |
| retrieve_service_knowledge | RAG search with source references |
| get_pricing_context | Exact price and discount lookups |
| calculate_quote | Deterministic calculation |
| validate_quote | Required-field and business-rule checks |

Pydantic validates structured answer/refusal output and exact-source evidence. The backend attaches missing-field validation, trusted totals and warnings. Financial totals must be taken from the calculation tool, never recomputed by the model. Export is a separate explicit administration API action; it enforces user role and approved revision on the server, and the model cannot invoke it. Retries must not create duplicate export artifacts.

## Architecture choices

| Component | Choice |
| --- | --- |
| Repository and version control | GitHub |
| Development runtime | GitHub Codespaces, subject to access and quota verification |
| Optional learning experiments | Google Colab notebook, not production hosting |
| Backend and UI | FastAPI, HTML templates, minimal JavaScript |
| Database | Managed PostgreSQL in Supabase |
| Vector search | pgvector in the same database |
| Authentication | Supabase Auth with server-enforced engineering/administration roles |
| LLM and embeddings | Gemini API; exact stable models selected after compatibility smoke tests |
| Hosting | Render Free independent-review host plus verified cloud Compose; subject to free quotas and cold starts |
| External integration | Google Drive API for final quotation storage |
| Reproducible development | Docker Compose, run in the cloud development environment |

Persistent data must not depend on the Cloud Run container filesystem. Secrets belong in provider secret storage, never committed to Git or copied into notebook output. No paid resources or subscriptions may be enabled without a separately agreed budget. Service availability, prices, OAuth permissions, and runtime access must be verified during setup.

## Course requirement coverage

| Mandatory requirement | Planned evidence |
| --- | --- |
| RAG | Ingestion, chunking, embeddings, vector persistence, grounded retrieval, insufficient-information handling |
| LangChain agent | Agent orchestration and at least three implemented tools |
| External API/MCP tool | Agent knowledge tool calls Gemini embeddings; explicit administration export also calls Drive API |
| Structured output | Validated Pydantic agent output |
| External integration | Approved quotation exported end-to-end and linked in the UI |
| FastAPI | Main functionality exposed through backend endpoints |
| Docker / hosting | Full cloud Compose workflow and restart acceptance; private cloud execution documented |

The engineering scenario is selected. Per the project owner's clarification, its fit is assessed in final grading; separate instructor approval is not a precondition to development or submission.

## Milestones and acceptance

### 1. Cloud foundation and deterministic workflow

Verify repository write access and cloud execution. Add application structure, schemas, synthetic fixtures, pricing, immutable revisions, role checks, and approval workflow.

### 2. AI assistance

Implement ingestion, embeddings, retrieval with citations, the LangChain agent, tools, and structured responses. Add a curated evaluation set of at least 30 questions including unanswerable cases. Initial target: at least 90% correct and grounded responses by manual rubric; this is a target, not an achieved result.

### 3. Output, integration, and delivery

Reviewed Hebrew PDFs and full Compose acceptance are implemented. Real Drive authorization/upload and repeated-file reuse are verified. Complete final owner acceptance, rubric review and demonstration rehearsal. Permanent production deployment is optional under the assignment's Compose-or-hosting alternative and requires separate budget approval.

Financial cases require exact expected results. Missing data must block approval. A non-engineer must not approve. Stale approvals must not authorize changed revisions. Master-data updates must preserve historical quotations. Hebrew output must be checked for RTL, mixed numbers, currency, long descriptions, and multipage tables.

## Required deliverables and grading tracker

All deliverables belong in this repository, not in separate submission locations.

| Grading component | Weight | Current state |
| --- | --- | --- |
| RAG quality | 20% | Real ingestion/retrieval and development recall verified; frozen development/held-out runs recorded; independent semantic review pending |
| Agent and tools | 20% | Four read-only tools and Pydantic output implemented; CI and live positive smoke verified; authenticated UI verified; frozen development 30/30 and held-out 11/12 status agreement recorded; independent semantic review pending |
| External integration | 20% | Drive adapter/UI and retry journal tested; real OAuth, approved PDF upload, repeated-file reuse and private Drive preview verified |
| FastAPI, architecture, Docker | 20% | API and managed browser workflow verified; Docker CI passed; full Compose/restart acceptance passed; hosted two-role business acceptance passed on 2026-12-24 |
| Project size / unnecessary code | 10% | Scope constrained; assess during implementation |
| Presentation and documentation | 10% | Requirements traceability, architecture, documentation, presentation and demo script present; final rehearsal pending |

Deliverable checklist:

- [x] Complete source code in GitHub
- [x] README with cloud setup and execution instructions
- [x] Architecture diagram
- [x] Working Docker Compose YAML with full cloud CI acceptance
- [x] Documentation.md: components, tools, integrations, challenges, decisions
- [x] Automated financial/workflow tests and raw RAG/agent evaluation results
- [x] End-to-end cloud demonstration with real managed roles, approved PDF and Drive upload/reuse
- [ ] Final owner rehearsal and submission freeze

## Setup instructions

Repository write access is verified. See [Documentation.md](Documentation.md) for cloud setup commands and [architecture](docs/architecture.md). The .devcontainer configuration prepares Codespaces; do not start billable resources without checking quota and budget. GitHub Actions is configured to execute tests and a container smoke test. Runtime verification results must be checked before claiming completion.

## Presentation and final review

[Hebrew code-led recording guide](docs/code-walkthrough-he.md): requirement-by-requirement source paths, line ranges, short explanations and a 4:30 recording plan. This is the selected submission format. The older [visual recording pack](docs/video-submission/START_HERE_HE.md) remains dated rehearsal material, not current availability evidence. Gemini renewal and owner PDF review passed. Post-renewal Drive acceptance passed; grading-window confirmation and recording remain open.

[מדריך הדגמה בעברית — לחיצות, טקסט להקראה וגיבוי](docs/demo-guide-he.md). The English application/project documentation is unchanged; this is a Hebrew student rehearsal aid.

[Final submission checklist](docs/final-submission-checklist.md), [student defense guide](docs/student-defense-guide.md), and [labelled 42-case assistant review](docs/verification-semantic-review.md) are prepared. Independent review and final owner rehearsal remain distinct.

[Presentation with speaker notes](docs/presentation.md), [demo and handoff](docs/demo-and-handoff.md), [course traceability](docs/requirements-traceability.md), and [review worksheet](evaluations/review-sheet.csv). Keep incomplete owner/provider acceptance visible; file presence is not proof of a real integration.

For the selected code-led recording, start with the [short Hebrew cue card](docs/recording-cue-card-he.md), then use the [full source map](docs/code-walkthrough-he.md) only for detail. The final video and private handoff still require completion.
