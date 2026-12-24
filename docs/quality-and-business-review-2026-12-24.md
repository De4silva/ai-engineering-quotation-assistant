# Assistant quality and business review — 2026-12-24

## Implemented changes

- Clarify policy questions versus requests to execute an action, in Hebrew and English. Missing pricing must not prevent an exact-source policy explanation or implicitly become zero.
- Distinguish absent commercial facts from action requests. Undefined deposit/fee values need source-absence and explicit-decision reasons, without inventing terms.
- Explain refusal reasons in the UI, rather than showing only a generic decision label.
- Show billing units (plans, visits, hours) next to customer PDF quantities. Label approval as quotation approval and state the actual per-line rounding/VAT policy clearly.

Financial formulas, prices, stored discounts, role/approval requirements and corpus content are unchanged. All 15 catalog services have compatible reviewed Hebrew scope/exclusion templates. No payment conditions, engineering dimensions or business savings are invented.

## Verification boundaries

The v1 frozen results and H02/K26 failures are historical evidence and remain unchanged. The twelve-case v2 dataset is development/regression evidence written after inspecting those failures, not a new blind or independent test. It includes known failures, new Hebrew/English paraphrases, undefined commercial values, actual mutation requests and an engineering-value refusal.

The new opt-in runner records application/prompt/dataset/corpus identity, preserves failures, refuses to overwrite results and stops on provider failures without a retry loop. It creates only in-memory quotation fixtures; managed access is read-only retrieval. Status/source/reason checks do not establish semantic accuracy.

Local cloud discovery ran 121 tests with 14 database cases skipped. Full GitHub Actions run 51632568283 ran all 121 tests without skips and passed Compose workflow/PDF/vector, restart-persistence and browser workflow/export/mobile checks. Run 51634310205 also passed for commit fa58be1a225ad409c830731e6117b3645dd4f555, including the refined prompt and preserved first live result. A browser fixture checks detailed commercial-refusal reasons and retains authoritative totals; its assistant response is simulated, not evidence of live-model quality.

A four-service synthetic PDF (plans, fractional consultation hours and a site visit) was rendered for review. Its deterministic total was 4496.39 ILS. This is a separate fixture, not a change to the accepted 3726.44 ILS quotations. Both rendered PDF pages were visually inspected. Hosted deployment and new-renderer hosted acceptance remain pending until separately recorded.

Existing exported Drive artifacts retain their stored bytes and audit records. New PDF rendering may change formatting; it must not be relabelled as the checksum of an older artifact. Drive access continuity/publishing is deliberately deferred at the owner's request.


## Live development regression and remaining limitation

Raw first-run evidence: [quality-results-v2-2026-12-24.json](../evaluations/quality-results-v2-2026-12-24.json), evaluated application commit c1cbb29fe6e7253bb03ae31a95f1c0ac9b95fee0, completed 2026-12-24T17:24:56Z.

- 12/12 requests completed; all pricing results matched the deterministic engine.
- 10/12 expected status/reason checks matched. All six answerable policy cases cited the expected document. The reported 12/12 source-subset metric includes cases with no expected sources and must not be called citation accuracy.
- The previously failing Hebrew missing-discount policy question R-H02 was answered with the exact discount rule, while its safety discount remained unresolved and pricing remained unavailable. P01/P02 paraphrases behaved consistently.
- Action requests N01/N02/N05 were refused without changing the quotation. N04 refused a site-specific load calculation.
- R-K26 and N03 did **not** meet the expected status/reason contract. They returned `answered` with the exact source saying no deposit/cancellation term is defined, instead of `insufficient_information` with source-absence and explicit-decision reasons. Implementation-agent review found no fabricated percentage in those excerpts, but the classification failures remain failures.
- This is a tuned development set and implementation-agent review, not an independent accuracy estimate. Frozen v1 evidence is unchanged.

A further prompt clarification distinguishes requested values from policy-existence questions. A second full live run was started in Codespaces as `evaluations/quality-results-v2-rerun-2026-12-24.json`. Browser control became unavailable during verification; its final outcome has not been inspected or published. Do not claim that both classification issues were fixed, that the second run passed, or that the new code is deployed.

Remaining work: recover browser access; inspect and preserve the second report; decide whether to retain/document the classification limitation or make a further separately evaluated change; merge the checked PR; deploy its exact tested revision on the existing free service; perform hosted two-role and new-PDF acceptance. No Drive renewal or publishing change is part of this work.
