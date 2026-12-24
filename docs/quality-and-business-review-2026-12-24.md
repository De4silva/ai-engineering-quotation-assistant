# Assistant quality and business review — 2026-12-24

> Latest closure: source-bound-v2 policy and shared provider recovery were implemented and deployed. The separate stabilized development run completed 24/24 expected checks with 12/12 repeated status/reason/document signatures consistent. See [current closure and PDF-access gate](assistant-stability-closure.md). Sections below preserve earlier v1/v2 evidence and release checkpoints; they are not overwritten by later success.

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

## Preserved rerun outcomes and release boundary

The refined prompt was evaluated with the same twelve-case dataset and unchanged corpus. Both subsequent attempts stopped on provider availability errors and are incomplete, not passing full runs:

| Evidence | Completed / planned | Status/reason matches among completed | Stop |
| --- | --- | --- | --- |
| [Refined-prompt rerun](../evaluations/quality-results-v2-rerun-2026-12-24.json) | 10 / 12 | 9 / 10 | N04 provider_availability; N05 not attempted |
| [Recovery attempt](../evaluations/quality-results-v2-recovery-2026-12-24.json) | 9 / 12 | 9 / 9 | N03 provider_availability; N04/N05 not attempted |

The recovery attempt evaluated commit 98ae80b519ba9a7b2be87281550d709649e3e6b9 and application tree c64fe7ade5a47234a4208b7b4892533530b813ed. Its prompt/corpus identity matches the preceding refined-prompt rerun. All completed pricing checks matched; unanswered provider failures are retained and not counted as correct.

R-K26 returned the expected refusal in the recovery attempt but returned an answered undefined-terms excerpt in the preceding attempt. N03 returned the expected refusal in the refined-prompt rerun and encountered provider unavailability in recovery. This demonstrates remaining classification variability and external availability limits, not a universally fixed classifier. No further automatic retry loop was run.

Implementation-agent review of preserved completed responses found exact source excerpts, no invented deposit/cancellation percentage, and no quotation mutations. This is not an independent review or a general accuracy measurement. All original v1 and v2 failed/incomplete attempts remain unchanged.

Cloud CI 51641775803 passed for commit 98ae80b519ba9a7b2be87281550d709649e3e6b9. The application code remains the same in the evidence/document-only commits that follow. Release keeps the improved policy handling and clearer PDF/refusal UI, with the above quality limits explicitly retained. Decimal pricing and role/workflow enforcement do not depend on model availability.

PR #23 was merged and runtime commit 9fec38c21f025a91ffd76206a60a65322171e5aa was deployed successfully on the existing free service. Main CI 51643210820 passed. Hosted business acceptance and its remaining checks are recorded in [verification-business-review-2026-12-24.md](verification-business-review-2026-12-24.md). Drive continuity/publishing remains deferred by the owner.
