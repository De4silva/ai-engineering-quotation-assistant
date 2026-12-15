# RAG foundation and verification boundary

## Current implementation

Eleven versioned, fictional knowledge documents cover every catalog scope and global pricing, discount, review and terms policy. They live in app/data/knowledge.json. They do not contain real customer data or exact prices. Knowledge text is not engineering advice.

Section-aware word windows use a maximum 420 words and 60-word overlap. Short sections remain intact. This approximates the original 400–700 token target without falsely claiming a model-token count. Chunks retain document ID, version, heading, scope and SHA-256 citation identifier.

Gemini REST embedding adapter uses the pinned gemini-embedding-001 model, 768 dimensions, RETRIEVAL_DOCUMENT for ingestion and RETRIEVAL_QUERY for queries. Values are validated and normalized. A model/dimension change needs explicit migration/reingestion; availability must be checked with the user's credentials. No silent fallback mixes embedding models.

PostgreSQL pgvector stores chunks in the private quotation_app schema. Small-corpus exact cosine search returns at most five active-version chunks, scoped to selected catalog services plus global policy. A provisional similarity threshold of 0.55 is configuration logic, not a measured guarantee of answerability. It needs tuning against the evaluation cases.

Ingestion embeds the complete supplied demo manifest before beginning the activation transaction. Failure leaves active data intact. Reusing a document version with changed content is rejected. Existing versions remain for source traceability. Repeated ingestion is data-idempotent, but currently repeats embedding requests; do not run it unnecessarily. The manifest is the complete corpus, not an incremental subset.

## Cloud-only setup

After GEMINI_API_KEY is present in Codespaces secrets, restart/apply the environment. Do not paste it into chat or a notebook. In the cloud terminal:

```bash
python -m app.knowledge --init
python -m app.knowledge --ingest-demo
```

The additive initializer requires PostgreSQL extension privileges. Existing vector extensions must be discoverable in extensions or public. No quotation rows are modified. Do not run database tests with a managed database URL; TEST_DATABASE_URL is for disposable CI databases only.

Authenticated POST /api/knowledge/search accepts question and optional service_codes. It returns source excerpts and status retrieved_context or insufficient_evidence. It explicitly does not generate an answer, interpret technical design inputs, or calculate prices.

Example body:

```json
{"question":"Does this plan include installation?","service_codes":["SAF-001"]}
```

## Tests and remaining work

Unit tests cover corpus coverage, section boundaries, stable IDs, overlapping windows, vector validation, API authentication, selected-code validation, provider request shape and sanitized failures. Disposable pgvector integration tests cover cosine search, scope filtering, low similarity, version activation, idempotent data and provider failure preserving the active corpus.

CI now uses the official pgvector project's pg16 image for its disposable database. Runtime Compose remains unchanged at this stage; it must gain and verify vector support before full RAG Compose acceptance.

Thirty development cases were run against real Gemini embeddings and managed pgvector: expected-document Recall@5 was 22/22 for answerable cases, including Hebrew. All eight unanswerable cases also returned context. This does not measure answer correctness or refusal quality. See evaluations/retrieval-results.json and docs/verification-rag-foundation.md. The 90% grounded-answer target remains unevaluated.

Still needed: authenticated API acceptance, a grounded answer generator with citation/answerability validation, LangChain agent/tools and structured output, held-out retrieval and answer evaluation, and UI integration. This PR implements a RAG foundation, not completion of the mandatory RAG or agent requirements.

## Primary references checked

- https://aistudio.google.com/api-reference/embeddings/embed-content
- https://github.com/pgvector/pgvector

No private inputs or credentials were sent to these documentation pages.
