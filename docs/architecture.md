# Architecture

> Current checkpoint — 2026-12-24: hosted two-role approval and PDF-generation acceptance passed (4463.35 ILS). Source-bound assistant rules, provider recovery limits and repeated development evidence are tracked in [assistant stability closure](assistant-stability-closure.md). Drive continuity is deferred by the owner. Earlier dated deployment and pending lists are historical.

Render Free hosts FastAPI; Codespaces is the private cloud development environment. Supabase supplies authentication, PostgreSQL and pgvector. Hosted two-role approval/PDF acceptance passed on 2026-12-24. The exact assistant release and evaluation status are linked above. Drive upload/reuse was previously verified after renewal on 2026-12-23; continuing authorization is currently deferred.

```mermaid
flowchart TD
  HOST["Render Free hosting"] --> API["FastAPI"]
  UI["Engineering and administration UI"] --> AUTH["Supabase sign-in and verified JWT"]
  UI --> API["FastAPI"]
  AUTH --> API
  API --> WF["Revision and approval workflow"]
  WF --> PRICE["Decimal pricing"]
  WF --> DB["PostgreSQL quotation snapshots and audit"]
  API --> AI["Read-only LangChain assistant"]
  AI --> RAG["Scoped pgvector retrieval"]
  RAG --> GEM["Gemini embedding API"]
  AI --> GEM2["Gemini chat API"]
  AI --> CHECK["Pydantic and citation checks"]
  CHECK --> POLICY["Source-bound policy rules"]
  RAG --> DB
  API --> PDF["Hebrew draft or approved PDF"]
  PDF --> DB
  API --> EX["Administration export service"]
  EX --> DB
  EX --> DRIVE["Google Drive API"]
```

## Boundaries

- Engineering selects service codes and quantities and approves a submitted revision. Administration decides missing discounts, adjusts prices through the controlled workflow, saves Hebrew wording and submits for review.
- The backend resolves authoritative catalog prices and customer/group discounts, snapshots them and uses Decimal calculations. Neither semantic retrieval nor the LLM supplies financial values.
- Model and embedding calls share one bounded transient retry. Quota/auth/schema failures do not trigger automatic retries. A step-entry deadline and per-call timeouts limit work without claiming forced cancellation or provider uptime.
- Recognized missing-discount and undefined commercial-value/existence questions are normalized only with exact canonical retrieved policy evidence. Original schema/tool/citation checks remain required; ambiguous phrasing keeps normal source validation.
- The agent has four read-only tools bound to the current quotation. It returns validated exact source excerpts or constrained missing-information reasons. Trusted totals are attached independently.
- Hebrew document content is part of each revision. Editing it creates a draft with an audit reason and clears approval. Only administration can generate a final PDF for the current approved revision; generation rechecks for concurrent changes.
- Legacy content without a document snapshot stays readable but requires a new reviewed document before final PDF.
- Signed role metadata is verified server-side. Passwords and API keys are never source files; the web session token is held in memory. Managed database integration tests never clean live tables.

## Deployment and remaining integration

The cloud preview is development hosting and can stop when idle. GitHub stores source/evidence; managed PostgreSQL persists quotations. Cloud CI builds and starts the full Compose web/pgvector stack, verifies workflow/PDF/vector persistence and checks approval/data after restarting web.

The Drive export service reserves the exact approved PDF and a provider-generated file ID in the private database before upload. Retries reuse that reservation and reconcile a matching remote artifact. Completion and its audit event are committed once. Only administration can request the current approved revision; the model cannot export or change sharing. Real OAuth consent, upload/reused link and private preview are verified; see `docs/verification-live-drive.md`. See `docs/drive-export.md`.
