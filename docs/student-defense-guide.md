# Student walkthrough and defense guide

The implementation is in English; the approved customer document is Hebrew. Practice answering these questions in your own words using the linked code and evidence. All examples are fictional.

## Ninety-second explanation

An engineer selects catalog services and billable quantities. Administration applies customer/service-group discounts and prepares Hebrew scope and exclusions. Exact Python Decimal code calculates the quote. A read-only LangChain assistant retrieves approved knowledge with citations; it cannot change prices or approve work. The engineer approves the saved revision, then administration generates the final Hebrew PDF and exports it to Google Drive. The application snapshots revisions so a later price-list change cannot silently change an old offer.

## Likely questions

| Question | Concrete answer to explain |
| --- | --- |
| Where is the AI value? | RAG retrieves relevant service scope, exclusions and procedures. The agent coordinates four bounded tools and returns validated evidence or an explicit refusal. AI assists preparation; financial and permission decisions remain deterministic. |
| Why not let the LLM calculate prices? | Financial output must be reproducible. Catalog/customer decisions are exact lookups; Decimal computes per-line half-up values and VAT. The backend attaches those trusted totals independently of model text. |
| What is RAG in this project? | Eleven versioned synthetic documents become 22 section-aware chunks, embedded by Gemini into 768-dimensional vectors and stored in pgvector. Retrieval filters active versions and applicable service scope, returning up to five chunks with source metadata. |
| What does LangChain do? | `create_agent` orchestrates knowledge retrieval, saved pricing, calculation and validation. The knowledge tool makes a real external Gemini embedding call. Tools are bound to the current quote and cannot receive another actor or SQL. |
| What does Pydantic guarantee? | Typed fields, accepted answer/refusal status, allowed fields and structured evidence. The server additionally verifies exact source correspondence. Neither schema validation nor an exact quote proves relevance/completeness. |
| How are roles enforced? | Supabase signs the access token. FastAPI verifies signature, issuer, audience, expiry and trusted role metadata. Engineering approves; administration prices/documents/exports. Hiding a UI button alone would be insufficient. |
| What happens if a discount is missing? | Missing means undecided, not zero. Drafts can be saved, but submission/approval is blocked until administration makes an explicit decision. Overrides require a reason; saving to future customer records requires explicit selection. |
| Why revisions? | Each revision snapshots prices, discounts, tax policy and Hebrew content. Content changes create a new draft and clear prior approval. The final PDF/export endpoint requires the current approved revision and rechecks it. |
| How do repeated exports avoid duplicates? | The backend persists a provider-generated file ID and exact PDF bytes before upload. Successful repeats return the recorded file. Ambiguous failures reconcile the same ID/bytes. Live acceptance showed the same link twice, one completed export and one audit event. |
| What scope does Google receive? | `drive.file` for files created by or explicitly opened/shared with the app. The server does not make the file public or send it to the customer. OAuth credentials remain in private cloud configuration. |
| How is Hebrew rendered? | The PDF uses embedded DejaVu fonts and text shaping for RTL plus English/numbers. Unit/line amounts, scope, exclusions, dates and terms come from the approved snapshot. |
| What evidence is real and what is simulated? | Real Supabase sign-in/database, Gemini corpus/agent runs, and Drive OAuth/upload/private preview are recorded. CI uses disposable PostgreSQL and scripted external providers for deterministic boundary/failure testing. |
| What are the evaluation results? | Frozen status agreement 30/30 development, 11/12 held-out, pricing 42/42. The structured implementation-assistant review found 40 pass, one partial and one fail. It is not independent accuracy; H02 and K26 stay visible. |
| Why is everything in the cloud? | GitHub stores code/docs, Codespaces runs the preview, Supabase persists data, and GitHub Actions runs Docker/Compose/Chromium checks. No development installation is required on the student's workstation. |
| Is Codespaces production hosting? | No. It is a private preview that can idle-stop. The assignment allows verified Docker Compose or hosted components. A permanent paid host is a separate operational decision. |
| Can it price every construction business? | Not automatically. The reusable workflow could support another catalog, but actual service definitions, units, discounts, document policies and approval rules require business-specific configuration and validation. |
| What is deliberately outside scope? | Structural design, drawing interpretation, inferred engineering quantities, construction scheduling, customer delivery and cost-based profitability without cost data. |

## Code map to open during questions

- `app/pricing.py`: financial authority.
- `app/workflow.py` and `app/database.py`: revision, role and transaction rules.
- `app/knowledge.py`, `app/assistant.py`: scoped retrieval and structured read-only agent.
- `app/document_content.py`, PDF module referenced by the API: reviewed Hebrew content and PDF output.
- `app/export_service.py`, `app/drive.py`: approved-only export and durable provider reconciliation.
- `compose.yaml`, `.github/workflows/`, `tests/`: reproducible cloud checks.
- `docs/requirements-traceability.md`: every assignment requirement and deliverable.
- `docs/verification-live-drive.md`, frozen evaluation and semantic-review records: executed evidence and limits.

## Rehearsal

For the current maximum-five-minute submission use [the 4:45 recording pack](video-submission/START_HERE_HE.md) and its timed Hebrew narration. Longer scripts in `docs/demo-and-handoff.md` are optional rehearsal material, not the submission timing. The prepared video is a designed walkthrough with a synthetic CI screenshot, not a live capture. Current database authentication recovery and credential-renewal acceptance remain open. First practice explaining the current approved revision and private Drive file without changing it. A later new-draft demonstration intentionally invalidates the current approval; use a separate synthetic quote or plan to repeat the full review flow. Never display the secret settings, OAuth callback URL or raw browser tokens in a presentation.
