# Presentation and speaker notes

Eight-slide outline, approximately 7-9 minutes plus demonstration. All company, customer and price examples are fictional.

## 1. The business problem

Administration manually turns engineer-selected price-list items into customer quotations. Customer/group discounts vary; missing decisions, arithmetic and unclear scope cause rework.

**Say:** We automate preparation and validation while preserving engineering review. We do not design scaffolding or infer construction quantities.

## 2. The workflow and roles

Engineer selects customer, project, services and quantities. Administration reviews discounts and Hebrew document content. The engineer approves the saved revision. Administration downloads the final PDF and can export it after Drive authorization.

**Show:** Two roles, status badge, revision and activity history. A missing discount is not zero.

## 3. Architecture and cloud operation

Show `docs/architecture.md`: FastAPI, PostgreSQL/pgvector, Supabase Auth, LangChain/Gemini and PDF/export services. GitHub stores the complete project. Compose runs web and database in cloud CI; no workstation installation is required.

**Say:** Docker Compose satisfies the assignment's Docker/hosting alternative. A permanent production host is a separate operational decision.

## 4. RAG and the agent

Eleven versioned synthetic documents produce 22 section-aware chunks. Gemini embeddings use 768 dimensions. Retrieval filters active versions and selected service scopes. Four agent tools retrieve knowledge, read pricing context, calculate and validate.

**Show:** One supported scope question with exact excerpts and source/version/section; one unsupported engineering question. Pydantic enforces answer/refusal structure and the server checks source correspondence.

## 5. Financial and approval correctness

Decimal arithmetic, per-line half-up rounding, customer/group decisions and price snapshots. Content changes create a new revision and clear approval. Models cannot select another quotation, set discounts, approve or export.

**Example:** SCF-001 x2 at 5%, SAF-001 x1 at 8%, CON-001 x1.5 at 13%: subtotal 3158.00, VAT 568.44, total 3726.44 ILS. Explain that 18% is the snapshotted demo configuration, not tax advice.

## 6. Hebrew document and integration

Saved scope, exclusions, dates and terms are reviewed with the prices. PDFs embed Hebrew fonts and shape RTL/mixed text. Final generation requires administration and the current approved revision.

Drive reserves a file ID and exact bytes before upload, reconciles ambiguous failures and records completion once. Real owner consent, managed revision-4 approval, upload, repeated-file reuse and private Drive preview passed on 2026-12-21. Show `docs/verification-live-drive.md` and the owner-accessible file; interrupted-upload recovery remains covered by simulations rather than a live fault injection.

## 7. Evaluation and engineering evidence

Frozen application/model/corpus: development status agreement 30/30, held-out 11/12, deterministic pricing attachments 42/42. H02 over-refused an answerable Hebrew discount-policy question. Independent semantic accuracy is not established by these agreement metrics.

Show latest GitHub CI, exact-value/role/revision/export tests and Compose workflow/vector/PDF/restart checks. Tests with simulated providers are labelled separately from real service evidence.

## 8. Limits and next decisions

Educational, single-company scope; synthetic data; no structural engineering authority or cost-based profitability claims. Real Drive OAuth/upload is verified; final owner acceptance, semantic rubric review and rehearsal remain. Scenario suitability is assessed in the final grade, not blocked on advance approval. Next production work: session management, retention, deployment hardening and business review of wording.

**Close:** The value is faster quotation preparation with explicit decisions, reliable arithmetic and reviewable evidence. Do not claim measured business savings without a real time/cost study.
