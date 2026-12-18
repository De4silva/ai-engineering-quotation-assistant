# Frozen agent evaluation v1

Application baseline: d8400b8b989a9744a856ca5bdcad48e41263c3ab. The runner rejects changes to the entire app tree. Evaluation scripts/data may be added without changing application behavior.

- Development: all 30 existing knowledge-cases.json questions; no removal of earlier difficult cases.
- Held-out wording: 12 assistant-authored new questions, committed before any model results are observed. Seven answerable and five unanswerable/action requests, including Hebrew, multiple services, fractional hours and an explicitly missing discount.
- The held-out questions were not used in prior prompt tuning. They are not an independently authored or externally blinded test set.
- Dataset SHA-256, runner commit, app tree, model and active corpus manifest hash are recorded. The managed corpus must match the versioned source manifest.
- Only in-memory synthetic quote fixtures are created. Database reads retrieve knowledge; no quotation, discount, approval or master data is changed.
- Each question is attempted once. Provider access/rate/network/availability failures stop the run to avoid a retry loop. Explicit resume preserves the failed case and advances to unattempted cases under exactly matching model/data/application/corpus.
- Completed structured answers and expected-status/source matches are structural indicators, not semantic accuracy. Validate relevance and completeness against the rubric separately.
- All planned cases remain in the end-to-end denominator; failures and unattempted cases are reported separately. Never discard a failed result to improve a score.
- No prompt, retrieval threshold or corpus tuning occurs during these version-1 runs. If behavior is later tuned using these results, use a new evaluation version and disclose that the original holdout has become development data.

Cloud execution:
```sh
python -m evaluations.run_benchmark --dataset development --pause 15 --output evaluations/frozen-development-v1.json
python -m evaluations.run_benchmark --dataset heldout --pause 15 --output evaluations/frozen-heldout-v1.json
```

Use --resume only after checking a provider stop; it does not retry completed/failed cases. Raw provider exception messages, URLs, keys and auth tokens are not serialized. Independent student/instructor semantic review remains required before claiming the course quality target.
