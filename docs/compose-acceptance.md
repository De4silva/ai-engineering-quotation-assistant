# Full Compose acceptance

The cloud CI starts the actual web and pgvector services, initializes the private quotation and vector schemas, checks HTTP health and unauthenticated rejection, and executes a synthetic workflow/PDF/vector smoke inside the application container. It restarts the web container and verifies that approval, revision, audit and exact totals persist in PostgreSQL.

The test uses trusted synthetic actors inside the container; it does not claim a new real Supabase browser login. Its basis-vector embedder verifies vector storage/retrieval wiring without external model calls or API costs. Real Gemini/Supabase evidence is documented separately.

The smoke requires COMPOSE_DISPOSABLE_SMOKE=1 and rejects any database other than host db, database quotation_demo, user quotation. CI creates a run-specific Compose project and deletes only its own disposable volumes. Never run the smoke against managed data.

Compose now uses pgvector/pgvector:pg16, raw libpq password environment handling, private database networking, application health checks and additive RAG schema initialization. GEMINI_API_KEY is optional for startup and required for live AI assistance. Ingest the real demo corpus explicitly once with `docker compose exec web python -m app.knowledge --ingest-demo`; do not reingest merely to restart.

## Cloud execution

Set DEMO_DB_PASSWORD using cloud secret storage. Configure SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY for real sign-in, plus GEMINI_API_KEY for AI. Run `docker compose up --build --detach --wait`. Forward port 8080 privately from the cloud environment. Stop with `docker compose stop`; avoid `down --volumes` for data you intend to keep.

Full-stack CI passed at implementation commit 5d535baf (run 50581548182): all 97 tests, workflow/PDF/vector smoke and restart persistence passed. Later changes must keep these checks green. No managed data or paid resource is used by this CI workflow.
