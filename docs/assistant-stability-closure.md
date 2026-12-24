# Assistant stability closure — 2026-12-24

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

The first v3 run on the commercial-only policy completed 14 of 24 planned attempts before operator interruption for C01 review: 13 expected-check matches, and C01 varied between repeats. Its original results remain in `evaluations/closure-results-v3-2026-12-24.json`, with explicit interruption metadata. This triggered the source-bound undecided-discount rule; the next full run must use a distinct filename and policy identity. Full CI, final repeated real-provider results, deployment and actual hosted-PDF visual review remain pending until separately recorded. No 100% semantic accuracy or universal consistency claim is made.

## Primary technical references

- [LangChain middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in)
- [Google Gemini troubleshooting and bounded retries](https://ai.google.dev/gemini-api/docs/troubleshooting)

Installed SDK implementation was also checked: its retry `attempts` includes the first request. Credentials and existing corpus versions are unchanged.
