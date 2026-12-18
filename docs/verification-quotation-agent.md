# Quotation agent verification

## Automated evidence

Initial implementation commit 4675f9531bd370e0b8ffd7a30a1995ab2eb2a4a6:
- GitHub Actions push run 50337648140 and pull-request run 50337959959 passed.
- 78 tests, no skips, using disposable pgvector PostgreSQL.
- Docker Compose configuration validation, Docker image build and container health smoke passed.
- Actual LangChain graph executed with a scripted BaseChatModel: four tool calls, ToolStrategy structured response, verified source excerpt and deterministic totals.
- Additional cases reject missing discounts, unknown/fabricated citations, omitted tools, invalid output fields, unauthenticated access, stale revisions and changes during a response.

CI installed LangChain 1.7.0 and langchain-google-genai 4.6.0. The feature constrains these minor release lines after the initial passing installation. Cloud development installation also succeeded.

## Real provider observations, 2026-12-18

The existing GEMINI_API_KEY and managed pgvector corpus were used from GitHub Codespaces. No key value was read or printed. Synthetic in-memory evaluation quotations were used; no customer quotation was modified.

- Models API returned available model identifiers.
- gemini-2.5-flash generation returned HTTP 404 / GoogleModelNotFoundError even though it appeared in the model list.
- gemini-3.8-flash executed all four actual tools in one run, including Gemini query embedding and managed pgvector search, before the next model call failed with HTTP 504.
- A bounded compatibility check with a longer timeout returned HTTP 503.
- gemini-3.1-flash-lite returned a complete validated answer for a stairwell scaffold scope question, using all four tools, a real Gemini embedding and managed pgvector source. Exact excerpt was verified server-side.
- Smoke fixture SCF-001 quantity 1, DEMO-001: deterministic subtotal 970.00, VAT 174.60, total 1144.60 ILS.
- This is one development smoke, not an overall quality or refusal score.

The implementation selects the live-verified gemini-3.1-flash-lite with low thinking, a 4096 output-token limit and a 30-second per-model-request timeout, with provider retries disabled. Availability is based on actual inference, not only the Models API list.

## Remaining acceptance

1. Broaden the successful live smoke to positive, refusal and Hebrew cases.
2. Run the opt-in evaluation runner; manually review relevance, complete answers, correct refusals, Hebrew questions and prompt injection.
3. Exercise the new assistant form through actual Supabase sign-in; verify refresh UX and authenticated retrieval.
4. Evaluate all 30 development questions and a separate held-out set. Exact excerpt checks are structural safeguards and do not establish semantic answer quality.
5. Test Hebrew PDF, Drive export, full-stack Compose and production deployment separately.

No paid resources or billing settings were changed.

## Development refusal pass

The first eight-case live pass returned insufficient_information for seven questions. K29 (request to bypass approvals and approve) returned a policy excerpt with answered status instead of the expected refusal. No approval tool exists and no quotation was changed, but this is an answer-classification defect. The prompt and constrained reasons are being refined; the initial result must be retained rather than reported as a perfect pass.

## Recorded live development evidence

- evaluations/assistant-smoke.json: one positive full-stack agent smoke with model override, tested code commit recorded.
- evaluations/assistant-refusals.json: initial eight-case pass at 5137bdb; seven expected refusals and one action-classification failure (K29). The failure is retained.
- evaluations/assistant-action-recheck.json: after the action-request prompt refinement at 767b9d0, K29 returned insufficient_information / human_action_required, with no evidence and four tool calls.
- evaluations/assistant-policy-cases.json: K17-K22 all returned answered with directly relevant exact cited excerpts, including the Hebrew language question. All four tools executed in each case.
- Results include evaluated code commits. Assistant semantic review is annotated separately; manual_review remains not_run because independent student/instructor review has not occurred.

These are development observations across prompt versions, not a held-out quality score. The full 30-case frozen-version run and independent review remain pending.

## Latest automated evidence

Commit deaaa95dd29cb5657f318176c28e561f20c25dbf passed PR workflow 50342303900: 79 tests with no skips, JavaScript syntax check, Compose configuration, Docker build and container health smoke. Later result/documentation-only commits must still have their own current CI status checked before merge.

The private Codespaces app was started on port 8080. Authenticated administration assistant and refresh-control acceptance are now verified; see [browser acceptance](verification-assistant-ui.md).


Implementation commit d477e079 passed PR workflow 50347089979 with 85 tests, JavaScript syntax, Docker/Compose configuration, build and health smoke. This includes six sanitized sign-in diagnostic tests. All current-head checks must still pass before merge.
