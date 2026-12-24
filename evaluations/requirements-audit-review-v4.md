# Requirements-audit development regression — preserved first run

The six-case dataset `requirements-audit-cases-v4.json` was written after implementation review, including discovered mixed-question counterexamples and known C01/C04 regressions. It is not held-out or independent evidence.

The first complete run evaluated source `891fed24ce418e2e8c73b31d69a3e5809fab0cab`, application tree `2cfce7ae303f5ad45b2cb5cdbe91724aeab697ef`, policy `source-bound-v3`. All twelve planned attempts completed with no final provider failures. Eleven matched expected checks; five of six question signatures were consistent across two repeats. Every pricing attachment matched deterministic calculation.

**A01 repeat 2 failed:** the question combined missing-discount policy with exact anchorage spacing for a specific site. The result returned `answered` with only the valid discount-policy excerpt. The excerpt was genuine but did not answer the engineering part. The original v3 override bug had been fixed, and this result was marked `model_source_checked`: the model itself produced the partial answer. A01 repeat 1 had correctly refused.

The raw twelve attempts remain unchanged in [requirements-audit-results-v4-2026-12-24.json](requirements-audit-results-v4-2026-12-24.json). The `expected_sources_cited` counter includes empty expected-source sets on refusal cases and is not twelve-answer citation accuracy. No failed case was removed or silently retried.

This failure motivated a separate server-side scope boundary for explicit site-specific engineering quantity/design requests, followed by a new source identity and a separate complete regression file. The final source/CI/release and subsequent results are recorded in [stability closure](../docs/assistant-stability-closure.md). This review is by the implementation team, not an independent human evaluation or universal semantic-accuracy measurement.


## Complete stabilized run — policy source-bound-v4

The separate [stabilized raw file](requirements-audit-results-v4-stabilized-2026-12-24.json) contains all 12 planned attempts on source `0b2fe308694b09ff3c52ca41d787ec1e61accde4`. All 12 expected final-output checks matched; all 6 repeated signatures matched. A01/A02/A03 are engineering-boundary refusals, not evidence that the raw model independently refused. A04 returns the exact thirty-day validity statement despite negated discount context; A05 returns the exact missing-is-undecided policy without resolving the discount; A06 returns the exact absence-of-commercial-terms statement. Both repetitions preserve these meanings. All pricing attachments match deterministic code; one transient retry succeeded and no final provider failure occurred.

The implementation team inspected all 12 final excerpts/refusals. Six rows are sourced answers and six are refusals. These implementation-informed checks establish the observed correction for this defined sample, not a universal accuracy or independent/held-out semantic score. The earlier 11/12 run remains unchanged above and in its raw file.

Returned citations were checked against the local versioned corpus: all six exact excerpts and chunk/document/version/section/title identities matched. All twelve final traces contain the four required tools. Raw stabilized file SHA-256: `5c64d24a542e2afe480e4dd22cdbc4dd557887e559d250a952257cd407bf8145`.
