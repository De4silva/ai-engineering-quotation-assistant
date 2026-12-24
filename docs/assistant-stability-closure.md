# Assistant stability closure — 2026-12-24

> Requirements-audit follow-up: policy `source-bound-v3` fixes mixed-question override safety. Earlier v2 release/results below remain historical evidence for their exact source; they are not proof of the changed application. See the follow-up section.

## Scope and evidence boundary

This change addresses four agreed closures: source-bound answer consistency, repeated real-provider evaluation, visual review of the actual hosted PDF, and current documentation. Drive consent/lifetime changes are excluded. Existing v1/v2 evidence is never rewritten.

## Source-bound answer policy

`app/answer_policy.py` recognizes a limited set of explicit commercial-value and policy-existence questions in English/Hebrew. It only activates when retrieval returns the exact canonical approved `policy-terms` chunk (ID, version and text). Its commercial answer is anchored to that source's explicit statement that payment schedule, deposit, cancellation fee and warranty duration are undefined.

- The `source-bound-v2` policy also answers recognized questions about an undecided discount from the exact canonical `policy-discounts` chunk, without resolving or changing that discount. Actual action requests remain excluded.
- A recognized request for a missing value has `insufficient_information` with source-absence and explicit-decision reasons.
- A recognized question asking whether that policy exists can quote the exact negative-policy statement.
- Action requests, unrelated values and ambiguous/unsupported phrasing keep normal LangChain + source validation. This is a narrow domain rule, not a universal semantic classifier.
- Original Pydantic, four-tool and exact-citation checks run before any correction. Invalid evidence cannot be rescued by a rule. No model-selected discount or amount enters pricing.
- API output records the rule/version and provider retry count as bounded metadata; it contains no hidden reasoning.

## Provider availability

One shared retry budget covers model and embedding calls for a read-only assistant request. Only recognized transport errors, timeouts and selected transient server codes can consume that one retry. Quota, authentication, invalid requests, schema failures and fabricated evidence are not retried. SDK-internal model retries are disabled (one attempt). No alternative provider, paid tier or cache of a possibly incorrect answer is introduced.

Model calls have a 25-second SDK timeout; embeddings have a 15-second HTTP timeout. A 75-second entry deadline prevents starting further steps/retries after the budget. This is not forced cancellation of an already running network call and is not a guaranteed end-to-end latency bound. Errors expose safe categories/messages, never provider diagnostics or credentials.

## Evaluation protocol

`closure-cases-v3.json` contains twelve development cases: known variable/counterexample cases plus new English/Hebrew paraphrases, a real supported validity fact, action and engineering boundaries. These were written after reviewing v2; they are not held-out or independent evidence.

The opt-in runner supports up to three explicitly labelled repeats. The planned v3 run uses two repeats (24 attempts), preserves each attempt, records all failures and measures status/reason/source-document consistency only when both repeats complete. A bounded continuation option advances to distinct planned attempts after availability/network errors; quota/access failures stop the run. It never silently retries a failed evaluation row. Internal request retries are separately counted.

Unit tests exercise conflicting model outputs converging under the source rule, preserved policy-existence answers, forged/missing sources, required tools, real LangChain retry orchestration, shared retry limits, quota non-retry and incomplete-run accounting.

The first v3 run on the commercial-only policy completed 14 of 24 planned attempts before operator interruption for C01 review: 13 expected-check matches, and C01 varied between repeats. Its original results remain in `evaluations/closure-results-v3-2026-12-24.json`, with explicit interruption metadata. This triggered the source-bound undecided-discount rule; the next full run must use a distinct filename and policy identity. Counts describe checkpointed completed rows; termination may also have interrupted an unrecorded in-flight request. Final results and release status follow below. No 100% semantic accuracy or universal consistency claim is made.

## Primary technical references

- [LangChain middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in)
- [Google Gemini troubleshooting and bounded retries](https://ai.google.dev/gemini-api/docs/troubleshooting)

Installed SDK implementation was also checked: its retry `attempts` includes the first request. Credentials and existing corpus versions are unchanged.

## Completed repeated development run

[Raw stabilized results](../evaluations/closure-results-v3-stabilized-2026-12-24.json) evaluated commit `5cf10f7e9e1aaaf440ba6daae663a6f4d0b5b126`, application tree `9d280f84bd4fc3cdbc943190b7640fcfb20cb591`, policy `source-bound-v2`. Run window: 2026-12-24T19:18:15Z–19:25:29Z.

- All 24 planned attempts completed; all 24 expected status/reason/source-subset/pricing checks matched.
- All 12 questions had matching status/reason/source-document signatures across both repeats.
- Eight sourced answers (four questions twice) cited the expected document. The raw 24/24 source-subset counter includes sixteen refusal rows with no expected sources; it is not a 24-answer citation-accuracy metric.
- Four requests each used the one shared transient retry and completed successfully. No final provider failures occurred in this run. Other provider outages/quota limits remain possible.
- All completed pricing attachments matched the deterministic server. Missing-discount fixtures remained incomplete; the policy answer did not resolve a discount or change a quote.
- [Implementation-agent semantic review](../evaluations/closure-review-v3.md) inspected the returned excerpts/refusal reasons. This is a tuned development sample and implementation-agent review, not held-out/independent accuracy or a guarantee for arbitrary phrasing.

## Release and hosted spot check

Full cloud CI [51651339660](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51651339660) ran **139 tests without skips** and passed Compose workflow/PDF/vector, restart persistence and browser/mobile acceptance. Docs-head CI 51651915179 also passed. Source code did not change during subsequent evidence/documentation commits.

Render Free deployed the tested source commit `5cf10f7e9e1aaaf440ba6daae663a6f4d0b5b126` as `dep-dcmn94142hec739hb300`, succeeded in **44.5 seconds**. The source commit was deployed explicitly; later repository commits carry the same application tree with evidence/docs updates. No paid resources, credential or permission changes were made.

On the hosted administration session, **What deposit percentage is contractually required?** returned insufficient information with both source-absence and explicit-decision explanations. The UI showed all four tool checks and the unchanged approved revision 3 / 4463.35 ILS quotation. Static client code was unchanged, so no tab reload/sign-in reset was required.

## Four-closure status and remaining action

| Closure | Status |
| --- | --- |
| Source-bound answer consistency and bounded provider recovery | Implemented, unit/CI verified and deployed |
| Complete repeated real-provider development check | 24/24 expected checks; 12/12 repeated signatures consistent, with scope limits above |
| Visual review of the actual hosted PDF | **Passed after owner attachment**; both pages inspected; [exact-document evidence](verification-hosted-pdf-2026-12-24.md) |
| README, architecture, requirements and review guide alignment | Updated; [flowchart scope mapping](workflow-diagram-alignment-he.md) added |

The browser's linked-file downloader rejected the application's blob PDF, and a native download-event attempt timed out without yielding inspectable bytes. The generated document itself was not confirmed faulty. The owner subsequently supplied the actual approved PDF, and both pages passed rendering/text/layout checks; see the exact-document evidence linked above. The earlier synthetic renderer fixture was not substituted.

Drive consent/lifetime continuity remains explicitly deferred. Existing Drive evidence and credentials are unchanged.


## Requirements-audit follow-up — source-bound-v3

The full assignment re-audit found a correctness bug in the v2 deterministic answered override: a correct substantive refusal to a mixed supported/unsupported question could be replaced with a single policy excerpt. An already-answered validity question mentioning a discount could also lose its original evidence.

Policy v3 permits an answered-rule repair only when the original model result is an insufficient-information refusal whose only reason is `human_action_required`. Substantive refusals and already-answered evidence are preserved. A conservative English/Hebrew compound-question detector prevents obvious multi-request questions from using single-policy overrides. Original schema, all-four-tool and exact-excerpt validation still apply. This is a targeted correction, not proof of universal semantic completeness.

Six regression methods were added; the targeted policy/agent/provider suite passed **37 tests** offline. `requirements-audit-cases-v4.json` defines six development regressions, including the discovered mixed questions, Hebrew variation, negated-discount context and retained C01/C04 behavior. These are implementation-informed checks, not a held-out sample. New real-provider evidence, cloud CI and release identity will be recorded here when completed; the previous v3 files are frozen.

The audit also corrected ambiguous instructor-test totals, stale current-status documentation and direct README setup instructions. [Full assignment mapping](full-assignment-audit.md) covers every original sub-requirement, deliverable and grading component. The actual owner-supplied hosted PDF now passed both-page visual review; owner-deferred Drive continuity remains unchanged.
