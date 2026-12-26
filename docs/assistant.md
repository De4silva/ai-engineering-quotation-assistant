# Read-only quotation assistant

The quotation assistant uses LangChain `create_agent`, four server-bound tools and a Pydantic `GroundedDraft` through `ToolStrategy`. Chat uses `gemini-3.1-flash-lite`; retrieval uses `gemini-embedding-001`. An answered candidate now passes a separate, structured evidence-coverage check before it can be returned. This check uses the same configured provider and model, not an independent reviewer or a second provider.

The implementation and dated verification boundary are recorded in [the answer-coverage fix](answer-coverage-fix-2026-12-26.md). Historical provider and evaluation files remain evidence for their own source versions; their results do not establish the behavior of this architecture.

## Tool and quotation boundary

| Tool | Bound operation |
| --- | --- |
| `retrieve_service_knowledge` | Original question and recognized original clause spans, external embeddings and active, service-scoped pgvector retrieval |
| `get_pricing_context` | Exact saved revision prices, selected quantities, discounts and versions |
| `calculate_quote` | Existing Decimal calculation, including explicit missing discount decisions |
| `validate_quote` | Required project/customer fields, discount decisions and workflow status |

Tools have no model-supplied business parameters. They cannot write quotations, change quantities or discounts, approve content, send messages or export files. All four tools must have executed before a response passes validation. The authenticated API checks the requested revision before calling the provider and compares the saved quotation again before returning a result. A changed snapshot is rejected.

The request caches all four tool results. The initial generation phase permits at most eight tool invocations. If an answered candidate fails the coverage check, the server can open one correction phase with at most four additional **cached** tool calls, for at most twelve total. Correction cannot start without all four original cached results, reopen a second time, repeat source retrieval or compute missing tool data. A fifth correction call fails closed. This is answer correction, not replay of a quotation-changing operation.

## Retrieval and source validation

The retrieval helper keeps the original full question. For a recognized English or Hebrew conjoined interrogative it also searches at most two exact question spans, for at most three embedding/search pairs. Unrecognized or unsuitable phrasing keeps one search. Ranked results are interleaved by rank and deduplicated by chunk ID, returning at most five chunks. Every search retains the same active-version, selected-service/global-scope and similarity filters. See [RAG implementation](rag.md).

The model selects up to five exact source excerpts and citation chunk IDs, or returns `insufficient_information` with constrained reason codes and no answer excerpts. The server validates the original candidate's citations before applying a narrow source-bound policy, then validates the final excerpts again. Unknown chunk IDs and fabricated quotations fail closed with a sanitized error. Trusted document, version, section and title metadata come from retrieved sources rather than the model.

Financial results are attached separately from deterministic calculation of the saved quotation. A correct total cannot stand in for missing knowledge evidence. The assistant provides extractive draft assistance rather than free-form contractual commitments. No assistant output becomes approved customer-document content automatically; explicit quotation editing, revision and engineering approval remain separate application operations.

## Separate coverage check and one correction

After provenance and policy validation, every final `answered` candidate goes to a separate `create_agent` invocation with `ToolStrategy(CoverageReview)`. This reviewer has no tools. Its input contains the original question, already validated selected answer excerpts and retrieved source text. It must assess every requested fact using exact original question spans and zero-based references to **selected answer evidence**. A fact present only in a retrieved chunk, title or financial attachment does not count as covered in the answer.

The server rejects malformed or inconsistent reviews, rewritten question spans, omitted original letters/numbers, and references outside the selected evidence. These structural checks make omissions visible; they do not prove semantic entailment. An apparently relevant excerpt can still fail to answer a more specific distinction.

If the review marks a fact uncovered, the original agent receives only the uncovered original question spans and the instruction to reconsider the cached sources. It gets one correction attempt. The corrected candidate must pass the same provenance and policy checks; an answered correction must pass another coverage review. If it remains incomplete, the request fails as `unverified_response`. If the corrected candidate instead gives a valid whole-question refusal, no answered output is returned.

The same-provider checker can make a false-positive completeness decision: the preserved source-2ac76bd E04 result quoted a true no-invention policy instead of refusing a requested site height. Policy `source-bound-v6` therefore extends the existing deterministic engineering-value boundary to recognized explicit physical geometry requests. It requires an engineering subject and context plus a direct value request; nearby duration, monetary, policy-existence, responsibility and billing-unit controls remain on their existing paths. It is a bounded lexical safeguard, not a complete classifier of every engineering paraphrase. The failed run and separately labelled follow-up remain distinct in the dated evidence.

Substantive refusals retain the existing all-or-refusal contract and do not undergo answer-completeness review. Existing narrow engineering and source-bound commercial policies remain in force. The coverage reviewer cannot replace a refusal with an answer, invent evidence or perform an action.

Responses include concise `answer_coverage` version/status/review/correction counts, `retrieval_query_count`, and retrieved chunk/document/version/section identifiers. They do not include reviewer reasoning, raw provider diagnostics, credentials or an assertion of universal accuracy.

## Runtime bounds and limits

| Control | Bound |
| --- | --- |
| Application provider budget | One shared 75-second entry deadline for retrieval, generation, coverage review and correction |
| Transient retry | At most one application-layer retry shared across model, embedding and coverage calls; only classified network/availability failures qualify |
| Individual requests | Chat timeout 25 seconds; embedding timeout 15 seconds |
| Generation graphs | Recursion limit 12 per invocation; at most one initial and one correction invocation |
| Coverage graph | Recursion limit 3; invalid structured reviews are not automatically repaired |
| Concurrent API requests | Two per process |

The entry deadline prevents starting further calls after the budget expires; it does not forcibly cancel an in-flight SDK request. Such a request can run beyond the deadline until its own timeout. Coverage results are checked against the deadline again before acceptance. Authentication, quota, invalid-response and schema failures do not receive the application transient retry. Ordinary answer-schema repair inside the generation graph and the one semantic correction are separately bounded behaviors, not additional transient retries.

Clause searches and coverage calls increase provider usage and latency. A correction can require two coverage reviews in addition to generation turns. The lexical clause splitter does not recognize every paraphrase, top-five merging can still miss relevant sources, and the same-provider reviewer can make semantic mistakes or reject a valid answer. No similarity threshold, exact-quotation validator or model-assisted check guarantees complete answers to arbitrary questions. These are bounded development controls, not comprehensive production quota management or independent semantic validation.

## Execution and evaluation

Install with `python -m pip install -e '.[test]'` in Codespaces. Keep `GEMINI_API_KEY` in provider secret storage. Start FastAPI as documented, sign in and open a quotation. The form calls authenticated `POST /api/quotes/{quote_id}/assist` with `question` and `expected_revision`; there is no anonymous provider endpoint. A failed provider call, rejected coverage check or invalid answer never changes the quotation.

Deterministic tests inject a separate simulated coverage reviewer where appropriate. The new coverage tests exercise the recorded partial-answer shape, successful correction and recheck, repeated-partial rejection, malformed audits, missing spans, forged citations, cached tool limits, shared deadline/retry and refusal preservation. Simulated tests do not establish actual provider quality or availability. Real-provider attempts, per-case semantic review, hosted acceptance and PDF inspection are recorded separately in the dated fix report. Keep unsuccessful attempts and prior raw files unchanged.

Historical execution evidence remains in [agent verification](verification-quotation-agent.md), [assistant stability closure](assistant-stability-closure.md) and the separately labelled evaluation files. The earlier thirty-case development corpus is not held-out evidence.

## Implementation references

- https://docs.langchain.com/oss/python/langchain/agents
- https://docs.langchain.com/oss/python/langchain/structured-output
- https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai
- https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite
