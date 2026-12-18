# AI Engineering Quotation Assistant

Educational final project for a fictional engineering consultancy. The real-world workflow is inspiration only; no real company branding, customer data, or confidential price lists are included.

## Status

Cloud development, managed PostgreSQL persistence, real Supabase sign-in for both roles, and the browser workflow from engineering request through administration pricing to engineer approval are verified. RAG retrieval now has real Gemini/pgvector evidence: 11 documents, 22 chunks and expected-document Recall@5 of 22/22 on answerable development questions. A read-only LangChain agent with four tools and structured exact-source excerpts has passed a complete live Gemini smoke. Authenticated administration assistant UI, source-grounded English/Hebrew questions, unsupported-action refusal and refresh acceptance are verified. Broader frozen/held-out answer evaluation, Hebrew PDF, Drive export and production deployment remain pending. See [progress](docs/progress.md) and [managed workflow acceptance](docs/verification-managed-workflow.md) for evidence and limitations.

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

Planned statuses: Draft, Pending Review, Changes Requested, Approved, Exported. Exported records an artifact export, not delivery to the customer.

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

Use one LangChain agent with these planned tools:

| Tool | Responsibility |
| --- | --- |
| retrieve_service_knowledge | RAG search with source references |
| get_pricing_context | Exact price and discount lookups |
| calculate_quote | Deterministic calculation |
| validate_quote | Required-field and business-rule checks |
| export_approved_quote | Render approved PDF and upload through Google Drive API |

Pydantic validates agent output including draft sections, missing fields, warnings, and citations. Financial totals must be taken from the calculation tool, never recomputed by the model. Export must enforce user role and approved revision on the server, regardless of agent instructions. Retries must not create duplicate export artifacts.

## Planned architecture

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
| Hosting | Container on Google Cloud Run |
| External integration | Google Drive API for final quotation storage |
| Reproducible development | Docker Compose, run in the cloud development environment |

Persistent data must not depend on the Cloud Run container filesystem. Secrets belong in provider secret storage, never committed to Git or copied into notebook output. No paid resources or subscriptions may be enabled without a separately agreed budget. Service availability, prices, OAuth permissions, and runtime access must be verified during setup.

## Course requirement coverage

| Mandatory requirement | Planned evidence |
| --- | --- |
| RAG | Ingestion, chunking, embeddings, vector persistence, grounded retrieval, insufficient-information handling |
| LangChain agent | Agent orchestration and at least three implemented tools |
| External API/MCP tool | Google Drive export tool |
| Structured output | Validated Pydantic agent output |
| External integration | Approved quotation exported end-to-end and linked in the UI |
| FastAPI | Main functionality exposed through backend endpoints |
| Docker / hosting | Working Compose configuration and documented cloud deployment |

The non-furniture engineering scenario remains subject to instructor approval under the assignment. Student approval of this specification does not substitute for instructor approval.

## Milestones and acceptance

### 1. Cloud foundation and deterministic workflow

Verify repository write access and cloud execution. Add application structure, schemas, synthetic fixtures, pricing, immutable revisions, role checks, and approval workflow.

### 2. AI assistance

Implement ingestion, embeddings, retrieval with citations, the LangChain agent, tools, and structured responses. Add a curated evaluation set of at least 30 questions including unanswerable cases. Initial target: at least 90% correct and grounded responses by manual rubric; this is a target, not an achieved result.

### 3. Output, integration, and delivery

Implement and visually verify Hebrew PDFs, connect Google Drive, test retries and failures, verify Docker Compose in a cloud runtime, deploy after access/budget approval, and complete documentation and presentation materials.

Financial cases require exact expected results. Missing data must block approval. A non-engineer must not approve. Stale approvals must not authorize changed revisions. Master-data updates must preserve historical quotations. Hebrew output must be checked for RTL, mixed numbers, currency, long descriptions, and multipage tables.

## Required deliverables and grading tracker

All deliverables belong in this repository, not in separate submission locations.

| Grading component | Weight | Current state |
| --- | --- | --- |
| RAG quality | 20% | Real ingestion/retrieval and development recall verified; frozen development/held-out runs recorded; independent semantic review pending |
| Agent and tools | 20% | Four read-only tools and Pydantic output implemented; CI and live positive smoke verified; authenticated UI verified; frozen development 30/30 and held-out 11/12 status agreement recorded; independent semantic review pending |
| External integration | 20% | Specified; not connected |
| FastAPI, architecture, Docker | 20% | API and managed browser workflow verified; Docker CI passed; full Compose acceptance and production deployment pending |
| Project size / unnecessary code | 10% | Scope constrained; assess during implementation |
| Presentation and documentation | 10% | Specification recorded; final documentation pending |

Deliverable checklist:

- [ ] Complete source code in GitHub
- [ ] README with verified setup and execution instructions
- [ ] Architecture diagram
- [ ] Working Docker Compose YAML
- [ ] Documentation.md: components, tools, integrations, challenges, decisions
- [ ] Automated financial/workflow tests and RAG evaluation results
- [ ] End-to-end cloud demonstration

## Setup instructions

Repository write access is verified. See [Documentation.md](Documentation.md) for cloud setup commands and [architecture](docs/architecture.md). The .devcontainer configuration prepares Codespaces; do not start billable resources without checking quota and budget. GitHub Actions is configured to execute tests and a container smoke test. Runtime verification results must be checked before claiming completion.
