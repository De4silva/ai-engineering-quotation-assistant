# Architecture

> Verification update 2026-12-23: the new Gemini key passed hosted grounded-answer/refusal checks with all four tools on deployed commit cc98da0. The owner confirmed Hebrew PDF appearance, table and total. Remaining: Drive credential renewal and new-upload verification, OAuth grading-window confirmation, code-led recording and private instructor handoff. [Evidence](verification-recovery-2026-12-23.md).

Render Free hosts the independent-review FastAPI application; Codespaces remains a private development environment. Database access is restored and current hosted workflow/provider checks passed on 2026-12-23; see [recovery evidence](verification-recovery-2026-12-23.md). Gemini renewal and owner PDF review passed; Drive renewal/new-upload verification remains. Supabase supplies managed PostgreSQL/pgvector and signed role-based authentication. Approval-bound Drive export passed real Google OAuth, approved PDF upload, repeated-file reuse and private preview on 2026-12-21. Permanent production hosting is optional under the assignment's Compose-or-hosting alternative.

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
- The agent has four read-only tools bound to the current quotation. It returns validated exact source excerpts or constrained missing-information reasons. Trusted totals are attached independently.
- Hebrew document content is part of each revision. Editing it creates a draft with an audit reason and clears approval. Only administration can generate a final PDF for the current approved revision; generation rechecks for concurrent changes.
- Legacy content without a document snapshot stays readable but requires a new reviewed document before final PDF.
- Signed role metadata is verified server-side. Passwords and API keys are never source files; the web session token is held in memory. Managed database integration tests never clean live tables.

## Deployment and remaining integration

The cloud preview is development hosting and can stop when idle. GitHub stores source/evidence; managed PostgreSQL persists quotations. Cloud CI builds and starts the full Compose web/pgvector stack, verifies workflow/PDF/vector persistence and checks approval/data after restarting web.

The Drive export service reserves the exact approved PDF and a provider-generated file ID in the private database before upload. Retries reuse that reservation and reconcile a matching remote artifact. Completion and its audit event are committed once. Only administration can request the current approved revision; the model cannot export or change sharing. Real OAuth consent, upload/reused link and private preview are verified; see `docs/verification-live-drive.md`. See `docs/drive-export.md`.
