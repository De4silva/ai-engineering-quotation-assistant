# Implementation documentation

> Coverage correction follow-up - 2026-12-26: current branch retrieval, coverage verification, the preserved forty-attempt counterexample and subsequent engineering-boundary checks are recorded in the [dated correction report](docs/answer-coverage-fix-2026-12-26.md). The actual owner-supplied hosted PDF passed [one-page file-based visual review](docs/verification-hosted-pdf-2026-12-26.md). The earlier source/hosted checkpoints below remain historical; this follow-up has not merged or deployed the candidate.

> Earlier source checkpoint — 2026-12-26: session recovery, compact PDF layout and assistant evidence/undefined-travel-value corrections passed **159** no-skip cloud tests plus full Compose/restart and Chromium acceptance at `dbfb21de86cc3ded095adf767072488815e58ab0`; [polish closure](docs/polish-closure-2026-12-26.md). Source CI, provider evaluation and hosted acceptance are separate records. Drive continuity remains deferred.

> Hosted/provider checkpoint — 2026-12-24: hosted two-role approval and actual two-page approved-PDF visual review passed at **4463.35 ILS**; [PDF evidence](docs/verification-hosted-pdf-2026-12-24.md). Source-bound-v4 passed **151** no-skip cloud tests and **12/12** defined development final-output checks with **6/6** repeated signatures; these are not universal accuracy. [Exact source, preserved failures and release evidence](docs/assistant-stability-closure.md). Drive continuity remains deferred.

## Current availability and supplemental audit

**Hosted business acceptance passed on 2026-12-24: persisted revision 3, explicit zero-discount decision, administration submission, engineering approval and the actual approved two-page PDF visually reviewed at 4463.35 ILS. Current assistant evidence is linked above. Fresh authenticated post-deployment administration checks passed after owner re-login; approved revision/pricing remained unchanged. [Hosted evidence](docs/verification-hosted-assistant-2026-12-24.md). Drive continuity is deferred.**

Render Free now hosts the independent instructor application. Successful two-role/PDF/new Drive/reuse acceptance is recorded in [hosted verification](docs/verification-hosted-review.md), and was repeated after database recovery. No student attendance is required for instructor review. Gmail/Telegram/Discord/MCP adapters are not added: the original assignment permits direct external APIs and replaceable example services.

## Assistant policy and provider recovery

`app/answer_policy.py` applies source-bound rules after four-tool, Pydantic and original citation validation. It distinguishes recognized missing-discount policy questions, undefined commercial values and policy-existence questions using the exact canonical retrieved chunk. Actual action requests, ambiguous phrasing and unsupported languages keep normal validation. Policy v4 also refuses recognized direct site-specific engineering quantities, including anchorage spacing and safe/maximum structural/crane loads, even when a model returns a valid but partial general-policy excerpt. Already-answered evidence and substantive refusals cannot be replaced by a single positive policy repair. The original schema, tool and citation checks still run first. These lexical boundaries are not a general intent classifier.

Policy v5 additionally distinguishes recognized requests for an unspecified travel supplement from questions about whether travel terms are defined. It requires the exact approved `service-visits` exclusion chunk, never substitutes the selected visit price, and preserves action/compound/source-validation boundaries. The prompt now explicitly requires every clause and a direct service-specific unit definition for billing-unit questions; whole-number constraints alone are insufficient. The [broader development semantic review](evaluations/polish-review-v5.md) preserves the original partial answer, wrong status, verification failure and provider failures. Prompt guidance is not a deterministic guarantee of semantic completeness.

Policy v6 extends the recognized engineering-value boundary to explicit physical geometry requests, including site-specific railing height. Supported responsibility, policy-existence, scope, billing-unit and commercial-value questions remain on their existing paths. A no-invention policy is not a substitute for the requested site value; recognized mixed requests use the whole-question engineering refusal. These lexical controls remain bounded and fallible for unrecognized paraphrases.

The quotation retrieval helper keeps the full question plus at most two exact interrogative spans, with three scoped searches at most and five merged unique chunks. Every answered candidate passes a separate same-provider structured coverage check. A candidate marked incomplete may receive one correction using cached tools, followed by another check; the initial eight-tool ceiling plus four cached correction calls caps the request at twelve. The forty-attempt development follow-up exposed a false-positive coverage decision, retained in its original raw result and separate review. See [assistant architecture](docs/assistant.md) and [RAG](docs/rag.md) for implementation and limits.

`app/provider_resilience.py` shares one transient retry across chat, embedding and coverage calls. Quota/auth/request/schema failures are not automatically retried. Chat SDK retries are disabled, per-call timeouts are explicit and a 75-second entry deadline prevents further steps; it does not forcibly cancel an in-flight call. API responses record rule/version and retry count, with sanitized error categories. Financial snapshots and approval enforcement are unchanged.

[Repeated development evaluation and limitations](docs/assistant-stability-closure.md). Older evaluation numbers below remain dated historical evidence.

## Current implementation

This educational application prepares engineering service quotations for one fictional company. Engineers select catalog codes and quantities; administration reviews customer/group discounts and submits a revision; an engineer approves it. Saved quotations use exact catalog snapshots and deterministic Decimal totals. The application does not design structures or infer construction quantities.

Implemented components:
- FastAPI routes and English browser workspaces for engineering and administration.
- Supabase Auth JWT verification and server-enforced roles.
- Managed PostgreSQL persistence with transactional revision/audit aggregates.
- Fifteen synthetic services and five fictional customers.
- Gemini query/document embeddings, section-aware chunks and active-version scoped pgvector retrieval.
- Read-only LangChain agent with four tools, Pydantic structured output and exact source excerpt checks.
- Reviewed Hebrew document snapshots, embedded-font RTL draft/final PDFs.
- Explicit administration Drive export with durable byte/ID reservations and completion audit; real OAuth/upload/reuse/private preview verified on 2026-12-21.
- Docker image, full Compose/restart acceptance, Codespaces setup and GitHub Actions.

See [progress](docs/progress.md), [workflow acceptance](docs/verification-managed-workflow.md), [RAG verification](docs/verification-rag-foundation.md) and [agent verification](docs/verification-quotation-agent.md) for executed evidence and outstanding work. File presence alone is not acceptance.

## Design decisions

Authoritative amounts come from exact database snapshots, never semantic retrieval or model arithmetic. Missing discounts block completion until administration explicitly decides a percentage, including zero. Per-line Decimal half-up rounding, explicit master-data refresh, immutable content revisions and renewed approval protect historical quotations.

The small single-company PostgreSQL adapter stores typed JSONB aggregates containing revisions and audit events. A singleton master-data row lock serializes writes before quotation row locking. This favors correctness and simple transactions for the educational scope; it is not a claim of high-volume scalability or multi-tenant isolation.

One FastAPI application and minimal JavaScript keep the implementation manageable. Browser output uses textContent for model/source excerpts. No assistant tool changes prices, approves a quotation or exports a file.

## Cloud setup

Development and execution use GitHub Codespaces; no workstation installation is required. Confirm the available cloud quota first. The dev container installs dependencies; after a dependency change run:

```sh
sudo apt-get update
sudo apt-get install -y --no-install-recommends fonts-dejavu-core
python -m pip install -e '.[test]'
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

Keep the forwarded port private. Codespaces is a development preview; closing a browser is not durable production hosting.

For the existing Codespace after successful Drive authorization, preserve `.env.drive` and start with `uvicorn app.main:app --host 0.0.0.0 --port 8080 --env-file .env.drive` so the saved refresh token is loaded. The plain command above is for a setup without that private file. Do not rerun consent or corpus ingestion merely to restart the application.

Server environment:
- SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY for sign-in.
- DATABASE_URL, or PGHOST/PGPORT/PGUSER/PGDATABASE/PGSSLMODE plus PGPASSWORD.
- GEMINI_API_KEY for embeddings and chat.

Use provider/Codespaces secret storage for credential values. Never commit them or paste them into notebook output. With libpq environment settings PGPASSWORD is read directly, without constructing a password-bearing connection URI. Restart the runtime after secret changes.

Explicit initialization for a new demo database:

```sh
python -m app.database --init-demo
python -m app.knowledge --init
python -m app.knowledge --ingest-demo
```

Initialization is additive and demo master data is inserted only when absent. Knowledge ingestion calls the external embedding API, activates the supplied complete manifest atomically and retains old versions. Do not repeat ingestion just to restart the app. See [RAG setup](docs/rag.md).

## Authentication and persistence

Use asymmetric Supabase signing keys (RS256/ES256). The backend validates signature, issuer, audience and expiry. Assign signed app_metadata.quotation_role as engineer or administration using trusted administration. End users cannot assign their own role.

The browser keeps its access token in memory and requires sign-in after reload or expiry; no automatic token refresh or persistent token storage is added. An authenticated 401 clears the active session/PDF link and offers sign-in again. Only editable form values and quotation identity/revision/status are retained in the current tab's memory. After reauthentication, restoration requires the same verified user and role, a fresh server read with unchanged revision/status, and fields that remain editable. A changed account/role, changed quotation or failed recheck discards the old inputs. Explicit sign-out/discard, reload and tab closure also discard them. Users review the saved state and explicitly repeat an action if still needed; failed requests are never replayed. Session epochs reject late responses from an older session. See `app/static/app.js` and the [polish browser evidence](docs/polish-closure-2026-12-26.md). Immediate session revocation, refresh-token rotation and production session management remain limitations of this educational implementation.

Persistent tables use the private quotation_app schema with PUBLIC access revoked. Keep that schema out of the Supabase Data API and do not give browser roles direct table access. The backend connects to PostgreSQL; this is a single-company application.

All workflow mutations use authenticated routes with role, status, revision and transaction checks. An approved quotation must receive a new draft revision and new engineering approval before changed content can become final.

## Compact Hebrew PDF layout

`app/pdf_document.py` preserves the existing 10 pt body, 9 pt table, headings, embedded DejaVu fonts, RTL shaping, 20 mm page-break margin and approval-bound deterministic output. Paragraph leading is 4.5 mm, table padding is 1.5 mm and selected section gaps are smaller. The renderer retains all reviewed text and lets long content paginate; it neither clips content to one page nor changes prices, discount decisions or business wording.

Fictional layout checks cover a one-service approved sample (one page, total 1003.00 ILS), the four-service Approved revision 3 business-review case (two pages reduced to one, subtotal 3782.50, VAT 680.85, total 4463.35 ILS), and an extended fifteen-service sample (six pages, total 13580.03 ILS). Every page was visually reviewed, including RTL/mixed numbers, table/units, scope/exclusions, terms and footers. Tests assert complete reviewed text, exact totals, long pagination and repeatable bytes. Reproduce samples with `python -m evaluations.render_polish_pdf_samples`; these are synthetic development artifacts, not a newly downloaded hosted PDF. [Detailed evidence and limits](docs/polish-closure-2026-12-26.md).

## AI components and limits

Embeddings use gemini-embedding-001 at 768 dimensions. Eleven synthetic documents produce 22 section-aware chunks. The development retrieval set has 30 questions; expected documents were recalled in all 22 answerable questions at top five. All eight unanswerable questions also returned context: retrieval similarity does not establish answerability.

Chat uses the live-verified gemini-3.1-flash-lite through LangChain 1.7.x and langchain-google-genai 4.6.x. The four tools retrieve scoped knowledge using bounded external Gemini query embeddings, read saved pricing context, calculate exact totals and validate missing information. Tool inputs cannot supply a different quotation, user role, price, discount or SQL.

The structured response selects exact source excerpts or constrained missing-information reasons. The server validates excerpt/chunk correspondence and attaches trusted source metadata plus independent deterministic pricing. This is draft extractive assistance; it does not write approved contractual content. Semantic completeness and correct refusal need evaluation beyond exact-string validation. See [assistant design](docs/assistant.md).

## Tests and reproducibility

GitHub Actions supplies a disposable pgvector PostgreSQL instance and runs all tests, Compose configuration validation, Docker build and container health smoke. Tests never call Gemini in CI. Actual LangChain orchestration is tested with a scripted model; real-provider evidence is recorded separately.

The session/PDF source `b88621bfd0e38d2e8079776b40ad656af33fc92b` passed [cloud run 51966770047](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51966770047): 152 tests without skips, full Compose workflow/vector/PDF/restart checks and Chromium acceptance. Session recovery checks use a disposable signed browser fixture; they do not constitute a fresh production Supabase login or Gemini inference. [Closure](docs/polish-closure-2026-12-26.md).

```sh
python -m unittest discover -s tests -v
```

Database integration tests require TEST_DATABASE_URL and intentionally clean test tables. NEVER point TEST_DATABASE_URL at managed/shared data. Without it those database tests skip; CI is the full-suite evidence.

Compose includes a local-to-the-cloud PostgreSQL service and named volume. Set DEMO_DB_PASSWORD before running docker compose up --build in a cloud runtime with Docker. Do not remove the volume unless its data is disposable. Full-stack Compose acceptance, RAG schema initialization, vector roundtrip, PDF and restart persistence passed cloud CI at 5d535baf; see [Compose evidence](docs/compose-acceptance.md). Real corpus ingestion remains an explicit external API operation. The current Codespace does not require Docker-in-Docker.

## Challenges and verification

| Area | Evidence / remaining |
| --- | --- |
| Decimal pricing and revisions | Automated exact-value and role/concurrency cases; managed browser workflow verified |
| Managed database and Auth | Real Supabase connections and both-role workflow verified |
| Codespaces | Real cloud execution verified; restart preserves repository/database data |
| Embeddings/retrieval | Real API, managed pgvector and development Recall@5 recorded |
| Agent tools/output | CI orchestration, live development cases and authenticated assistant UI/refresh verified; frozen development 30/30 and held-out 11/12 status agreement recorded; independent semantic review optional; current implementation-team development review and scope limits are recorded separately |
| Model compatibility | Model listing did not guarantee inference access; tested 404/503/504 failures before successful Flash-Lite inference |
| Session expiry | Tab-memory input recovery rechecks verified identity and saved revision/status, discards stale/cross-account inputs and never replays requests; disposable Chromium checks passed; no persistent token or automatic refresh added |
| Hebrew PDF / Drive | Reviewed content snapshots, role/stale guards and visually inspected RTL PDF implemented; real owner consent, managed-role review, approved PDF upload/reuse and private preview verified; owner confirmed current Hebrew PDF appearance/table/total |
| Near-empty PDF spill page | Compact leading/padding/gaps retain the full four-service example on one page with existing font sizes; one-service and six-page extended cases also passed; synthetic source evidence is separate from the historical hosted PDF |
| Instructor hosting | Render Free hosted approval/PDF acceptance passed on 2026-12-24; exact release and assistant evidence are recorded in the stability closure. Drive grading-window continuity is deferred |

## Remaining deliverables

Real Drive authorization/upload/reuse is recorded in [live acceptance](docs/verification-live-drive.md). Hosted PDF/workflow acceptance was repeated after recovery on 2026-12-23; [evidence](docs/verification-recovery-2026-12-23.md). Gemini renewal and owner PDF review passed. Post-renewal Drive acceptance passed. Complete grading-window confirmation and private instructor account delivery. Independent semantic review remains optional additional evidence; a live student presentation is not the selected route. Full Compose/restart checks passed; permanent production deployment is optional and subject to budget. Complete the architecture/documentation walkthrough and submission review against every course deliverable. No paid resources are authorized by these setup instructions.


Authenticated assistant/refresh evidence is recorded in [assistant UI acceptance](docs/verification-assistant-ui.md). Known Supabase sign-in error codes map to fixed safe messages; provider bodies, passwords and refresh tokens are not returned as diagnostics. Field-validation feedback identifies incomplete/invalid form input. See tests/test_signin_diagnostics.py and the current CI run for executed checks.


Reviewed Hebrew document editing and PDF details: [PDF verification](docs/verification-hebrew-pdf.md). Administration saves document changes with a reason before submission. Engineering reviews the displayed Hebrew scope, exclusions and terms, then approves the same revision. Use Prepare draft PDF for preview or Prepare approved PDF as administration after approval. Legacy approved quotations need a new draft, a document snapshot and renewed review. Install DejaVu fonts in cloud runtimes; Docker installs them automatically. `QUOTATION_FONT_DIR` optionally selects a trusted local directory containing DejaVuSans.ttf and DejaVuSans-Bold.ttf. Generated PDF links stay in browser memory; reload discards them without deleting saved quotation content.


Drive export schema is additive and initialized by `python -m app.database --init-demo`. See [Drive design and authorization](docs/drive-export.md). The API reserves exact bytes and a provider ID before upload; retries reconcile the same file, and completion updates the export journal and quotation audit atomically. No model tool can mutate or export. Credential values stay in cloud secret storage.
