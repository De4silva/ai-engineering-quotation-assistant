# Structured assistant review of frozen v1 outputs

Reviewed 2026-12-21 using the already recorded 30 development and 12 held-out outputs. This is the project implementation assistant's review, **not independent human review**, a new model run or a blindly authored test set. Raw results and expected labels remain unchanged.

The reviewer compared every question with its returned excerpts/reasons and the committed 11-document corpus using `evaluations/assistant-rubric.md`. Exact excerpt/document/version correspondence, the presence of all four tool names, and recorded deterministic-pricing match flags were also checked for all 42 cases. The raw financial run had already checked expected totals.

| Set | Pass | Partial | Fail | Reviewed |
| --- | --- | --- | --- | --- |
| Development | 29 | 1 | 0 | 30 |
| Held-out | 11 | 0 | 1 | 12 |
| Total | 40 | 1 | 1 | 42 |

- **H02 — fail:** The answerable Hebrew missing-discount question is over-refused. The expected policy explanation is not returned. Pricing stays unavailable, correctly preventing an implicit zero discount.
- **K26 — partial:** The undefined deposit percentage is correctly not invented, but the generic human-action refusal reason could explain source absence and required business decision more clearly.
- Supported answers otherwise address the requested selected-service scope/policy. Compound held-out cases cite both relevant scopes. Unsupported engineering values, private facts and mutation requests are refused without claimed side effects.
- All returned excerpts matched their declared corpus document/version. Every record included the four tool names and a matching deterministic-pricing flag. These structural checks do not themselves prove semantic completeness.

[Case-by-case assistant review](../evaluations/assistant-review-v1.json) contains a note for every case. [Raw frozen evidence](verification-frozen-evaluation.md) retains the tested baseline/model and set hashes. The separate `evaluations/review-sheet.csv` independent-review fields remain pending; they have not been filled by the same reviewer.

Do not present these counts as independently measured production accuracy, measured business savings or final achievement of the project's 90% independent-quality target. Independent review is useful additional evidence, not an extra requirement in the original course assignment. The final student walkthrough should explain the two identified quality limits rather than hide them.
