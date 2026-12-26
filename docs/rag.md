# Versioned retrieval and answer-verification boundary

## Corpus, chunks and embeddings

Eleven versioned fictional knowledge documents cover catalog service scopes and global pricing, discount, review and terms policy. The bundled manifest is `app/data/knowledge.json`; it contains synthetic knowledge rather than real customer data or authoritative prices. Knowledge text is not engineering design advice.

Section-aware word windows use at most 420 words with 60-word overlap. Short sections remain intact. This approximates the original 400-700-token target without claiming an exact model-token count. Chunks retain document ID, version, heading, scope and a SHA-256 citation identifier derived from their source content.

The Gemini REST embedding adapter uses `gemini-embedding-001`, 768 dimensions, `RETRIEVAL_DOCUMENT` for ingestion and `RETRIEVAL_QUERY` for questions. Vector values are validated and normalized. A model/dimension change requires explicit migration and reingestion; no silent fallback mixes embedding models.

PostgreSQL/pgvector stores chunks in the private `quotation_app` schema. Each small-corpus exact cosine search returns at most five active-version chunks, scoped to selected catalog services plus global policy. The default similarity threshold of 0.55 is retrieval configuration, not an answerability classifier or a guarantee that the required facts are present.

Ingestion embeds the complete supplied manifest before beginning the activation transaction. A failure leaves active data intact. Reusing a document version with changed content is rejected. Existing versions remain for traceability. Repeated ingestion is data-idempotent but repeats embedding requests; do not run it merely to restart the application. The manifest represents the complete active corpus rather than an incremental subset.

## Bounded clause retrieval for the quotation assistant

`app/retrieval_queries.py` expands only recognized compound-question structure. It retains the full original question and, for a supported English or Hebrew conjoined interrogative, adds at most two exact spans from that question. It splits at most once; any further conjunction stays inside the second span so the original request is not discarded. Short, unrecognized or unsuitable splits keep the original single-query behavior. It generates no paraphrase, answer or new factual claim.

Each of at most three queries gets an external query embedding and an ordinary scoped store search. Ranked lists are merged round-robin by rank, deduplicated by chunk ID, and capped at five total returned chunks. Every constituent search retains active-document versions, the selected-service/global scope set, model/dimension checks and the similarity threshold. The helper does not broaden permissions, lower the threshold or fetch the whole corpus as fallback.

This approach improves candidate diversity when one part of a question dominates its full-question embedding. It cannot establish that every part is answerable. A clause may lose context when separated, the splitter may miss a paraphrase, and a useful lower-ranked chunk can still fall outside the merged five. Source retrieval is cached for the entire assistant request; the one answer-correction phase cannot perform fresh retrieval or new embeddings. Query-strategy changes alone do not require reembedding the stored corpus.

The assistant returns the query count and retrieved chunk/document/version/section identifiers for bounded diagnostics. Literal reviewer deliberations and private provider diagnostics are not returned. The response's exact excerpts still require source-substring validation.

## Retrieval surfaces and answer coverage

The quotation assistant uses the clause helper through its server-bound `retrieve_service_knowledge` tool. The standalone authenticated `POST /api/knowledge/search` endpoint retains its original single-query context search with optional validated service codes. It returns `retrieved_context` or `insufficient_evidence` and `answer_generated=false`; it does not run the quotation agent, compute prices, interpret engineering design inputs or apply the answer-coverage gate.

Example standalone context request:

```json
{"question":"Does this plan include installation?","service_codes":["SAF-001"]}
```

For quotation assistance, all four read-only tools must execute. The model chooses exact source excerpts or a whole-question refusal. The server checks citation provenance and narrow domain policies before a separate same-provider structured review assesses every requested fact of an answered candidate. That reviewer can count only selected answer excerpts as support, not facts present solely among retrieval candidates. One correction may reuse cached results, followed by a second check; a still-incomplete answer fails closed. No generated price replaces deterministic saved-quotation calculation.

The initial phase permits eight tool calls. The one correction phase adds at most four cached calls, with twelve total as the absolute ceiling. Retrieval, generation, coverage and correction share the 75-second application entry deadline and one transient network/availability retry. In-flight requests use their own timeouts rather than forced cancellation. Additional searches and review passes increase usage and latency; the semantic reviewer remains fallible. See [assistant architecture and limits](assistant.md) and [the dated answer-coverage fix](answer-coverage-fix-2026-12-26.md).

## Cloud-only setup

After `GEMINI_API_KEY` is present in Codespaces secret storage, apply the environment. Do not paste credentials into chat or notebook output. In the cloud terminal:

```bash
python -m app.knowledge --init
python -m app.knowledge --ingest-demo
```

The additive initializer requires PostgreSQL extension privileges. Existing vector extensions must be discoverable in `extensions` or `public`. No quotation rows are modified. `TEST_DATABASE_URL` belongs to disposable CI databases; do not point database tests at managed application data.

## Tests and historical evidence

Foundation unit tests cover manifest scope coverage, section boundaries, stable IDs, overlapping windows, vector validation, endpoint authentication, selected-code validation, provider request shape and sanitized failures. Disposable pgvector tests cover cosine search, scope filtering, low similarity, version activation, idempotent data and activation failure preserving the active corpus. The clause-query tests add exact-span splitting, bounded query count, deduplication, round-robin limits and preserved search scopes. Answer-coverage tests separately exercise partial-answer rejection and bounded correction; retrieving a relevant chunk alone is not an answer-quality test.

The historical foundation evaluation ran thirty development questions against real Gemini embeddings and managed pgvector. Expected-document Recall@5 was 22/22 for its answerable cases, including Hebrew; all eight unanswerable cases also returned context. Those observations measure retrieval on that source/sample, not semantic correctness, refusal quality or this later clause strategy. Preserve `evaluations/retrieval-results.json` and [foundation verification](verification-rag-foundation.md) as historical evidence.

The application now includes the LangChain agent, structured output, UI, PDF and Compose paths described in their own documentation. Earlier foundation notes and historical results are not current deployment acceptance. New provider attempts, source/prompt identities, semantic judgments and hosted checks belong in the dated fix report; this document makes no new run-count, accuracy or deployment-success claim. Independent semantic validation and arbitrary-question completeness remain unestablished.

## Implementation references

- https://aistudio.google.com/api-reference/embeddings/embed-content
- https://github.com/pgvector/pgvector
