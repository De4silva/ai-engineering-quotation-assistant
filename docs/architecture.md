# Architecture

The private Codespaces preview runs the implemented FastAPI application. Supabase supplies managed PostgreSQL/pgvector and signed role-based authentication. Google Drive export and a permanent production host remain pending.

```mermaid
flowchart TD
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
```

## Boundaries

- Engineering selects service codes and quantities and approves a submitted revision. Administration decides missing discounts, adjusts prices through the controlled workflow, saves Hebrew wording and submits for review.
- The backend resolves authoritative catalog prices and customer/group discounts, snapshots them and uses Decimal calculations. Neither semantic retrieval nor the LLM supplies financial values.
- The agent has four read-only tools bound to the current quotation. It returns validated exact source excerpts or constrained missing-information reasons. Trusted totals are attached independently.
- Hebrew document content is part of each revision. Editing it creates a draft with an audit reason and clears approval. Only administration can generate a final PDF for the current approved revision; generation rechecks for concurrent changes.
- Legacy content without a document snapshot stays readable but requires a new reviewed document before final PDF.
- Signed role metadata is verified server-side. Passwords and API keys are never source files; the web session token is held in memory. Managed database integration tests never clean live tables.

## Deployment and remaining integration

The cloud preview is development hosting and can stop when idle. GitHub stores source/evidence; managed PostgreSQL persists quotations. Docker CI builds and health-checks the container, while full-stack Compose/RAG acceptance remains pending.

Planned Drive integration will upload an approved PDF, persist export identity and return a link with duplicate prevention. It is not connected by this diagram or by the current PDF endpoint. A permanent host such as Cloud Run still needs access/budget review and deployment acceptance.
