# Implementation documentation

## Current implementation

Catalog and workflow milestone: see [progress](docs/progress.md). Catalog-backed preview uses server-side synthetic prices; customer discount decisions and review rules are implemented in an in-memory domain layer with audit events and revision guards. Workflow mutations are not exposed through HTTP until authentication and persistence are ready.


Foundation only: FastAPI health endpoint, pure pricing preview, Decimal calculations, validation, financial/API tests, Docker image, Compose configuration, and a Codespaces dev container. These files are not evidence that tests have passed: consult the corresponding GitHub Actions run.

The preview accepts explicit price inputs to test arithmetic. It is not a saved quotation API and does not perform catalog matching, authentication, approvals, persistence, AI generation, or exports. Do not treat its results as approved customer offers.

## Design decisions

- Authoritative prices and discounts will come from database lookups.
- Semantic retrieval will supply explanatory service scope and policy, not amounts.
- Approval checks will be enforced by the backend and tied to a specific revision.
- Missing discounts are distinct from explicit zero discounts.
- Decimal and per-line half-up rounding preserve the agreed financial policy.
- A single FastAPI application keeps the educational project manageable.
- Cloud-first development: no local workstation setup is required.

## Components still pending

PostgreSQL models/migrations, persistent master data and revision/audit records, Supabase Auth, engineer selection UI, administration UI, LangChain/Pydantic agent output, RAG ingestion/retrieval, Gemini connection, Hebrew PDF rendering, Google Drive export, managed cloud deployment, and evaluation results.

## Cloud development instructions

After checking Codespaces quota/billing, open this repository in Codespaces. The dev container installs the Python dependencies. In its cloud terminal:

```sh
python -m unittest discover -s tests -v
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Keep the forwarded port private. To exercise the Docker foundation in the cloud terminal:

```sh
docker compose up --build
```

The initial Compose file starts only the stateless foundation web service. Persistent storage will be added with the database milestone.

No cloud deployment, OAuth account connection, or paid provisioning has been performed by committing this configuration.

## Challenges and verification log

| Area | State |
| --- | --- |
| Financial arithmetic | Tests added; see CI for execution evidence |
| API validation | Tests added; see CI for execution evidence |
| Container health | CI smoke test configured |
| Codespaces interactive execution | Not yet verified |
| Hebrew PDF and font rendering | Pending |
| Authentication/authorization | Pending |
| RAG quality | Pending |
| External API end-to-end | Pending |
