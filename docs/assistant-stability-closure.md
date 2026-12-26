# Assistant stability closure — 2026-12-24

> 2026-12-26 follow-up: session/PDF usability and the broader twenty-question development evaluation are recorded in [polish closure](polish-closure-2026-12-26.md). Results below remain historical evidence for their exact source and dataset; they do not validate later application changes automatically. Drive continuity remains deferred.

> Current audit follow-up: policy `source-bound-v4` adds a recognized engineering-quantity boundary after the v3 override fix and a separately preserved live model partial-answer failure. Earlier v2/v3 release/results below are historical evidence for their exact source. Latest verification/release follows at the end. Actual hosted-PDF visual review passed; Drive continuity remains deferred.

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

## Earlier four-closure checkpoint — before assignment re-audit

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


Cloud CI for the v3 correction: [51657856611](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51657856611), source `891fed24ce418e2e8c73b31d69a3e5809fab0cab`, passed **145 tests without skips**, JavaScript syntax, full Compose workflow/PDF/vector, restart persistence and browser/mobile acceptance. The scratch offline suite also passed145 with 14 database-dependent skips; the cloud result is the complete no-skip check. Live provider regression and release results follow when completed.


## Live regression finding and engineering quantity boundary — source-bound-v4

The first new six-case/two-repeat audit run completed 12/12 requests but matched 11/12 expected checks, with 5/6 repeated signatures consistent. A01 repeat 2 answered only missing-discount policy while omitting a site-specific anchorage-spacing request. This was a genuine model partial answer (`model_source_checked`), not the earlier override bug. All twelve raw attempts remain unchanged in [first audit results](../evaluations/requirements-audit-results-v4-2026-12-24.json); [failure review](../evaluations/requirements-audit-review-v4.md). Pricing matched 12/12; no final provider failures occurred. The 12/12 expected-source-subset counter includes empty expected-source sets and is not citation accuracy.

Policy v4 adds a server-side refusal boundary for recognized direct engineering quantity/design requests: site-specific anchor spacing and safe/maximum structural or crane loads/capacity, in English/Hebrew, including mixed questions. This applies independently of generic policy retrieval and before single-policy answer repairs, after original schema/tool/citation validation. It cannot turn forged citations into valid output. Capability, service scope and general policy questions are counterexamples in the regression tests. This lexical scope guard remains bounded and is not a universal semantic classifier. A separate complete repeat run and CI/release evidence will follow.


Cloud CI for policy v4: [51659643602](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51659643602), source `0b2fe308694b09ff3c52ca41d787ec1e61accde4`, passed **151 tests without skips**, JavaScript syntax, full Compose workflow/PDF/vector, restart persistence and browser/mobile acceptance. The offline targeted suite passed **43**; scratch full suite passed **151** with 14 database-dependent skips, separately from the full no-skip cloud result.


## Final policy-v4 evidence and release

[Complete stabilized raw results](../evaluations/requirements-audit-results-v4-stabilized-2026-12-24.json) evaluated source `0b2fe308694b09ff3c52ca41d787ec1e61accde4`, application tree `6abbd1feba7da9f04857f4ce709a020cae9092d0`, policy `source-bound-v4`, from 2026-12-24T20:14:59Z to 20:18:19Z.

- All 12 planned requests completed and matched expected status/reason/source-subset/pricing checks.
- All 6 questions had matching final status/reason/source-document signatures across two repeats.
- A01/A02/A03, including the discovered counterexample, were refused by the explicit server engineering boundary in both repeats. This is evidence of guarded application behavior, not proof that the raw model independently reasoned correctly.
- A04/A05/A06 yielded six sourced answers in total: thirty-day validity, undecided-discount policy and absent deposit/commercial schedule. All cited the expected exact source. The 12-row source-subset counter includes six refusal rows and is not twelve-answer citation accuracy.
- One request used the shared transient retry and succeeded; no final provider failures occurred. Every pricing attachment matched deterministic code; missing-discount fixtures remained unresolved.
- This is a tuned development regression on six known questions, not held-out/independent evaluation, universal model accuracy or future availability. [Implementation-team review and preserved earlier failure](../evaluations/requirements-audit-review-v4.md).

Render Free deployed the tested source as `dep-dcmns3ek1f9s73eb5p30`; dashboard status **Deploy succeeded|Live**, duration 1m 20s. Source identity was confirmed in the dashboard. No paid compute, secrets, scopes or OAuth continuity changes were made.

The first post-deployment administration request encountered the existing session-expiry boundary and returned the sign-in form. No assistant result was obtained from that request. After owner re-login on 2026-12-24, fresh authenticated administration checks passed: the mixed site-engineering request was refused, the supported validity question returned the exact thirty-day policy excerpt, and Approved revision 3 / 4463.35 ILS stayed unchanged. All four tool checks were displayed for both responses, and an approved-PDF link was generated again. These hosted spot checks are separate from the repeated development sample and the earlier exact-PDF visual review. [Hosted post-deployment evidence](verification-hosted-assistant-2026-12-24.md).

| Current closure | Result |
| --- | --- |
| Source-bound answer and provider safeguards | Implemented; 151-test no-skip cloud CI; recognized engineering-value boundary and substantive-refusal preservation |
| Complete repeated real-provider regression on current application | 12/12 defined final-output checks; 6/6 repeat signatures; limitations above |
| Exact hosted customer PDF | Owner attachment, both-page visual/business review passed; 4463.35 ILS |
| Requirements, README and code walkthrough | Complete mapping and corrected exact-source navigation; all original deliverables present |
| Drive continuity | Owner-deferred; no fresh consent/upload claimed |
| Fresh deployed UI assistant check | Passed after owner re-login: guarded refusal, supported sourced answer, all-four-tool checks and unchanged approved pricing |
