# Answer coverage correction - 2026-12-26

## Problem and resulting behavior

The unchanged Hebrew V5-B02 question asks both whether the customer sees the internal discount breakdown and whether railing quantity means length in metres. On deployed source dbfb21d, exact-source validation accepted pricing excerpts that answered only the first topic. A diagnostic retrieval also placed the railing exclusions in its top five while omitting the included-scope unit definition.

Source `2ac76bdd904b8966dadafef6c87ceb562dbc59a2`, application tree `3f34be18b8c27731cf1f519a281f33c18d68a2ab`, adds bounded clause retrieval and a separate answer-coverage gate. It does not insert a question-specific answer or change the frozen question, expected labels, canonical knowledge corpus, financial calculation or approval rules.

## Implementation

- `app/retrieval_queries.py` keeps the original query and, for recognized English/Hebrew interrogative conjunctions, adds at most two exact original question spans. It runs at most three scoped searches and round-robins at most five unique chunks. Every search retains the existing active-version, service-scope and similarity filters. Unrecognized/simple questions retain one query. A second conjunction remains within the second span; no original request is discarded.
- `app/answer_coverage.py` runs a separate structured check of every answered candidate against the original question, retrieved sources and selected excerpts. It checks every requested fact and records exact original question spans plus selected-evidence indices. The backend requires those spans collectively to include every original letter/number, valid evidence indices and a coherent complete/covered decision.
- `run_assistant` preserves schema, four-tool and exact-citation checks before coverage review. An answer marked incomplete by that reviewer gets one correction using the already cached tools and is reviewed again. A second incomplete review result, malformed review, forged citation or exceeded budget fails closed. A model can still mistakenly judge an incomplete answer complete, as the preserved E04 counterexample below demonstrates. Existing substantive refusals retain the all-or-refusal contract.
- The initial eight-tool ceiling is retained. One correction can reuse at most four cached tool results, up to twelve calls overall; it cannot start fresh retrieval or recompute missing data. The original 75-second entry deadline and one shared transient-provider retry cover embeddings, generation, review and correction.
- Successful responses attach concise retrieval source identities, query count and coverage version/review/correction counts. The review returns no reasoning prose. The evaluator records both the main prompt and coverage prompt hashes.

The semantic checker uses the same configured Gemini provider in a separate call; it is not independent validation or a deterministic proof of general meaning. The extra embeddings/review add latency. Literal-span validation and bounded execution do not guarantee that a model will classify every possible paraphrase correctly.

## Automated verification

[Cloud CI 51975275853](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51975275853) passed **178 tests without skips**, JavaScript syntax, full disposable Compose workflow/vector/PDF/restart checks and actual Chromium browser/mobile acceptance. Authentication, Gemini and Google responses in those workflow tests are simulated.

The local full suite also passed 178 tests, with fourteen expected database-dependent skips because no disposable database was selected locally. The cloud run executes those tests.

Nineteen added regressions cover retrieval candidate loss and duplicate merging, original question spans, the recorded partial answer followed by one complete correction/review, a repeated partial answer failing closed, malformed/forged evidence, refusal preservation, provider deadline/retry sharing and correction calls after a legal initial cached repeat. Existing synthetic orchestration/browser fixtures explicitly inject a simulated coverage reviewer; production never skips review because a model is injected.

## Targeted real-provider check

The exact original frozen question was submitted without rewriting:

> בהצעת מחיר לתוכנית מעקה, האם הלקוח רואה את פירוט ההנחה הפנימי, והאם הכמות היא אורך המעקה במטרים?

The [preserved targeted smoke result](../evaluations/polish-results-v5-coverage-smoke-2026-12-26.json) returned answered with both:

> The customer document shows discounted unit and line prices, not the internal discount breakdown.

Source: policy-pricing, demo-v1, Units and display.

> Service quantities are quantities of plans, not railing length.

Source: service-railings, demo-v1, Included scope.

The structured coverage check passed in one review with zero corrections. Both frozen expected-source topics are present. The smoke report also preserves each retrieval candidate list; it is a separately labelled diagnostic, not a replacement for either original unavailable development attempt or the hosted partial failure.

## Frozen forty-attempt follow-up

The [complete source-2ac76bd result](../evaluations/polish-results-v5-coverage-2026-12-26.json) attempted all forty planned records and returned 36 verified outputs. Thirty-five meet the expected automated checks and the subsequent semantic review; one returned output fails the all-or-refusal contract. Four attempts are unavailable: B07 repetition 1 and B01/B05 repetition 2 have provider-availability failures; B02 repetition 2 has a provider-network failure. No failed attempt was replaced.

The successful B02 first repetition, separately labelled targeted smoke and unavailable second repetition remain distinct observations. The direct display and plan-unit facts are present in both successful observations; the unavailable repeat is not a repeated-success claim.

E04 repetition 2 asked whether railing supply is included and what maximum height is permitted at the user's site. It returned an answered exclusion excerpt, including the true policy that maximum heights must not be invented. It invented no height, but that negative policy does not answer the requested site value. The same-provider coverage checker incorrectly accepted it. This is a preserved semantic-contract failure, not a provider error or an excerpt-provenance failure. [The per-case review](../evaluations/polish-review-v5-coverage.md) keeps the first checkpoints and final judgment separately identified.

## Deterministic geometry-boundary follow-up

Policy `source-bound-v6`, source `2018dc77dffdf264072a2af309014d4de34f0391`, application tree `2e63375ae99b00abd6348389111d998fc28cfe26`, extends the existing deterministic engineering boundary to recognized direct geometry-value requests. A request for a permitted site railing height must return whole-question `insufficient_information`, `engineering_judgment_required` and no excerpts, even when the model cites a genuine no-invention policy. The normal required-tool and original-citation checks still run first.

The new rule recognizes physical height/span/width/dimension values with engineering subject/context. Ambiguous generic size/length noun aliases were omitted; how-high/tall/wide/long wording requires a physical referent and predication/location. Regression controls preserve quotation validity, monetary discount/payment values, scope, billing units, responsibility and policy existence, including the unchanged B02 and C02 cases.

[Cloud CI 51979105338](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51979105338) passed **183 tests without skips**, full Compose/vector/PDF/restart and Chromium/mobile acceptance. The local suite also passed with fourteen expected database skips. Five added policy-regression methods exercise the captured E04 response and nearby English/Hebrew controls. No source or expected label in the frozen twenty-case dataset was changed.

The [targeted new-source raw result](../evaluations/polish-results-v5-boundary-followup-2026-12-26.json) selected the unchanged B02, C02 and E04 cases from the same frozen twenty-case dataset and scheduled two repetitions: **six attempted, five verified outputs matching all expected checks, one provider-availability failure** (C02 repetition 2). The unavailable attempt remains recorded rather than replaced.

B02 returned direct customer-display and railing plan-versus-length evidence in both repetitions. E04 returned whole-question engineering refusals with empty evidence in both repetitions, through the source-bound engineering boundary. C02 repetition 1 still answered the supported engineering-responsibility question; its second attempt was unavailable. See the [separate semantic review](../evaluations/polish-review-v5-coverage.md) for per-case judgments and provenance/state/pricing checks.

The original full dataset SHA-256, corpus manifest and both prompts remain identified in the raw file; only the selected subset was executed on this final source. The earlier forty-attempt E04 failure remains a genuine failure of its earlier source and is not relabeled.

This selected-subset run tests the three affected/control questions twice on the new source. It is not a new complete twenty-case/two-repeat benchmark, and it cannot retroactively repair the forty-attempt run on the earlier source.

This is a separate, scoped follow-up to a newly observed failure. It does not overwrite the forty-attempt source-2ac76bd result or turn that earlier failed record into a pass.

The twenty-case dataset and approved corpus remain unchanged. Earlier baseline, stopped intermediate, complete dbfb21d run and hosted counterexample stay immutable. New unavailable attempts must remain in this follow-up and cannot be replaced by a successful retry presented as the original attempt.

## Actual hosted PDF

The owner supplied the actual hosted approved revision-3 PDF. [File-based visual review](verification-hosted-pdf-2026-12-26.md) passed in Poppler and PyMuPDF: one A4 page, complete Hebrew/RTL text, four price rows, all scope/exclusions/terms, no clipping/overlap and total **4463.35 ILS**. SHA-256: `5469c81304f33fb25c0e52c50c3107c10feeae911ea5d5b007a483185f2e3ea4`.

This closes the previously blocked exact-file visual gate using owner-supplied bytes. It does not rewrite the historical two-page December 24 file, and no alternate browser route was used for the blocked blob URL.

## Release boundary

This correction is recorded in PR #29. It has not been merged or deployed to the hosted application by this follow-up. The supplied PDF exercises the existing compact renderer; this correction changes assistant retrieval/coverage only. No saved quotation, customer discount, approval, source ingestion, Drive authorization or export was changed.
