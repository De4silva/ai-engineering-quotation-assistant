# Architecture

Planned components are shown below. Only the API foundation and pure pricing calculation are currently implemented.

```mermaid
flowchart TD
  E["Engineer"] --> UI["Role-based web interface"]
  A["Administration"] --> UI
  UI --> API["FastAPI"]
  API --> P["Pricing and approval services"]
  API --> L["LangChain assistant"]
  P --> DB["PostgreSQL and pgvector"]
  L --> DB
  L --> M["Gemini API"]
  API --> D["Approved PDF export"]
  D --> G["Google Drive API"]
```

Codespaces is the planned development runtime. Cloud Run is the planned application host. Supabase provides managed PostgreSQL and authentication. Secrets are configured separately and never stored in Git.
