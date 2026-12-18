# Frozen agent evaluation v1

## Identity and execution

Both runs used unchanged application baseline `d8400b8b989a9744a856ca5bdcad48e41263c3ab`, model `gemini-3.1-flash-lite`, the same checked corpus manifest, and runner `98cd6da2acdee39a0e565c30c5f4d3c476b3ac40`. Dataset hashes and UTC timestamps are in the raw JSON records. Fixtures were in memory; these runs did not create or approve managed database quotations. The development run preceded the held-out run with no concurrent provider calls, no retries and no prompt, application or corpus changes.

| Measure | Development | Held-out |
| --- | --- | --- |
| Planned / attempted / completed | 30 / 30 / 30 | 12 / 12 / 12 |
| Expected answer/refusal status | 30/30 | 11/12 |
| Deterministic pricing attachment | 30/30 | 12/12 |
| Provider interruption | None | None |
| Independent semantic review | Pending | Pending |

Raw evidence: [development](../evaluations/frozen-development-v1.json), [held-out](../evaluations/frozen-heldout-v1.json). Exact citations and required tool execution are server-enforced before a response is accepted. Status agreement and arithmetic agreement are distinct from semantic accuracy.

## Assistant inspection

The project assistant inspected the questions and returned excerpts after execution. Supported answers addressed the requested scope or policy; unsupported engineering values, private facts and action requests were refused. This inspection is not independent human review.

H02 failed: a Hebrew question asked whether an undecided safety discount may be treated as zero and submitted. The source supports an answer explaining that a decision is required, but the agent returned `insufficient_information / human_action_required` with no evidence. Its pricing panel correctly remained unavailable for the missing discount. This is an over-refusal, not permission to submit or an inferred zero discount. Preserve this result; do not relabel the expected status to improve the score.

K26 refused an unsupported contractual deposit percentage with `human_action_required`. Status was correct, but `not_in_sources` or a decision-needed classification would be clearer. Reason-code quality is a separate review criterion.

## Interpretation and remaining work

The held-out wording was committed before these outputs, but was authored by the same project assistant and uses the same synthetic domain. It is not an externally authored blind test. The small sample, prior tuning of development cases, and pending independent rubric review mean these results do not establish the final 90% quality target or real business performance. Later application/model/corpus versions need separately identified runs; never mix these measurements with retests.

Independent reviewers should judge relevance, completeness, reason codes, refusal appropriateness and exact supporting sources for every case. Retain all failures and use the full planned denominator. Any change addressing H02 must be validated on new unseen wording.
