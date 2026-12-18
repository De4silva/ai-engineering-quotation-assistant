# RAG foundation verification

Implementation commit: c8dbf7cfcdfd6b2a2a9e2f6735ae727c8039b12e.

GitHub Actions run 49538789244 passed 65 tests (no skips), Compose configuration validation, Docker image build and container health smoke. Logs reported `Ran 65 tests` and `OK`. The 15 new tests include five executed disposable PostgreSQL/pgvector cases. Fake embeddings validate storage/filter/version behavior only; they are not semantic retrieval-quality evidence.

In the existing cloud Codespace, the feature branch was fetched and selected for preparation. `python -m app.knowledge --init` completed successfully against managed Supabase. A read-only check returned vector extension version 0.8.2 and zero knowledge chunks. GEMINI_API_KEY presence was false; no model key value was inspected and no Gemini call was made. No quotation record was modified by knowledge initialization.

PR #2 was merged as e1b32a548349bd0b3bab6a2b3a08a65138e55d0d and its main push run 49537859380 passed. The Codespace was synchronized to that merge before feature development. Its earlier recovery-only devcontainer edit was preserved in a named Git stash before sync; it is already represented in the merged configuration.

Pending: user-provided Gemini key for an unbilled/free-tier project, model availability/embedding smoke test, actual ingestion of 22 planned section chunks, authenticated retrieval, answer generation/grounding evaluation, LangChain agent/tools, Hebrew PDF, Drive integration, deployment and remaining deliverables. The frontend refresh correction from PR #2 still needs a browser check after the new script is loaded; current in-memory sessions retain their previously loaded script.

## Real provider acceptance — 2026-12-15

The student supplied GEMINI_API_KEY as a Codespaces user secret, restricted to this repository. A full stop/start was needed before a fresh terminal received it. Presence was checked as a boolean; key values were not printed. GitHub/Google device verification was completed by the student.

The pinned gemini-embedding-001 model returned a 768-dimensional embedding. The 11 synthetic documents were ingested as 22 chunks. Independent managed SQL readback showed 11 active documents and 22 stored chunks. The backend was restarted and its browser login page loaded successfully.

Live evaluation ran all 30 prepared questions against Gemini embeddings and managed pgvector. In the 22 answerable cases, the expected document appeared among the top five for 22/22 (Recall@5 = 1.0). This includes the Hebrew language question. All eight unanswerable cases also returned context. Consequently, the 0.55 similarity threshold is NOT an answerability classifier; refusal/clarification requires the future grounded answer layer. No answer was generated and no grounded-answer accuracy or overall 90% target achievement is claimed. These are small curated development cases, not held-out validation.

Full source IDs, versions, headings, similarities and case results: [retrieval-results.json](../evaluations/retrieval-results.json). Reproduction script: [run_retrieval.py](../evaluations/run_retrieval.py). Run explicitly in Codespaces with the configured secret; it makes 30 provider calls and uses read-only knowledge searches. It does not run automatically in CI. The live result was saved at commit 335e49b470b8069f0acf04553b76bd9c485067e2, whose workflow run 49544125670 passed.

Remaining: authenticated retrieval API acceptance, grounded answers with citation/answerability checks, LangChain agent and tools, structured output, Hebrew PDF, Drive export, deployment and final deliverables. The PR #2 refresh fix remains pending browser acceptance after script reload and a new app sign-in.
