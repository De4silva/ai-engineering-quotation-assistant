# Read-only quotation assistant

The agent uses LangChain create_agent, four server-bound tools and a Pydantic GroundedDraft through ToolStrategy. Initial chat model: gemini-3.1-flash-lite; complete live four-tool structured-answer smoke verified. Semantic quality must be measured separately.

## Tool boundary

- retrieve_service_knowledge: original question -> external Gemini embedding API -> active, service-scoped pgvector search.
- get_pricing_context: exact saved revision prices, quantities, discounts and versions.
- calculate_quote: existing Decimal calculation, including explicit missing decisions.
- validate_quote: required project/customer fields, discount decisions and workflow status.

Tools have no model-supplied business parameters and cannot write, approve or export. The server loads the quotation after authentication and rejects stale revisions before the provider call and changed snapshots before returning results. All four tools must execute for a response to pass validation. Repeated tool results are cached per request; maximum eight tool executions, graph recursion limit 12, model request timeout 30 seconds, provider retries disabled, two simultaneous requests per process. These are bounded development controls, not a complete production abuse or quota management system.

## Structured answer and grounding

The model selects exact source excerpts and citation chunk IDs, or returns insufficient_information with a constrained reason code. The server verifies each excerpt is an exact substring of a chunk retrieved in this request, and adds trusted document/version/section metadata. Unknown IDs and fabricated quotes fail closed with a sanitized error. No arbitrary generated monetary text is accepted; financial results are attached independently from the snapshot calculation.

This conservative first version provides extractive English draft assistance, not free-form contract drafting. Exact textual support does not prove that an excerpt answers the question: semantic relevance, completeness and correct refusal still require measured evaluation. A similarity threshold is not an answerability classifier. Financial-only questions use the deterministic pricing panel rather than model-written financial answers. Source text and user questions are untrusted data; neither can grant permissions.

No assistant output is saved as approved quotation content. PDF integration and reviewed scope selection will be separate changes.

## Execution

Install with `python -m pip install -e '.[test]'` in Codespaces. Keep GEMINI_API_KEY in Codespaces secrets. Start FastAPI as documented, sign in and open a quotation. The assistant form calls authenticated POST /api/quotes/{quote_id}/assist with question and expected_revision. There is no anonymous provider endpoint. A failed provider call or invalid answer never changes the quotation.

CI runs synthetic LangChain orchestration, citation, missing-discount, stale/concurrent-revision, authentication and sanitized-failure tests without external credentials. Real API results are recorded separately and must not be inferred from mocked tests.

## Primary implementation references

- https://docs.langchain.com/oss/python/langchain/agents
- https://docs.langchain.com/oss/python/langchain/structured-output
- https://docs.langchain.com/oss/python/integrations/chat/google_generative_ai

For execution evidence and limitations see [agent verification](verification-quotation-agent.md). Run real evaluation explicitly with `python -m evaluations.run_assistant --limit 3`; it stops at the first provider error and never writes stored quotations. The 30-case corpus is a development set, not held-out evidence.

- https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite

Schema validation errors may be returned to the model for correction within the existing graph recursion limit. The server still checks all citations and required tools after structured output; a failure never writes the quotation.
