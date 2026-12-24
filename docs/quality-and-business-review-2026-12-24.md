# Assistant quality and business review — 2026-12-24

## Changes under verification

- Clarify policy questions versus requests to execute an action, in Hebrew and English. Missing pricing must not prevent an exact-source policy explanation or implicitly become zero.
- Distinguish absent commercial facts from action requests. Undefined deposit/fee values need source-absence and explicit-decision reasons, without inventing terms.
- Explain refusal reasons in the UI, rather than showing only a generic decision label.
- Show billing units (plans, visits, hours) next to customer PDF quantities. Label approval as quotation approval and state the actual per-line rounding/VAT policy clearly.

Financial formulas, prices, stored discounts, role/approval requirements and corpus content are unchanged. All 15 catalog services have compatible reviewed Hebrew scope/exclusion templates. No payment conditions, engineering dimensions or business savings are invented.

## Verification boundaries

The v1 frozen results and H02/K26 failures are historical evidence and remain unchanged. The twelve-case v2 dataset is development/regression evidence written after inspecting those failures, not a new blind or independent test. It includes known failures, new Hebrew/English paraphrases, undefined commercial values, actual mutation requests and an engineering-value refusal.

The new opt-in runner records application/prompt/dataset/corpus identity, preserves failures, refuses to overwrite results and stops on provider failures without a retry loop. It creates only in-memory quotation fixtures; managed access is read-only retrieval. Status/source/reason checks do not establish semantic accuracy.

Local cloud verification: 121 tests passed, including 14 integration cases skipped because a disposable database was not configured there. Cloud CI must run those integration, Compose/restart and browser cases without skips before merge. A new browser fixture checks detailed commercial-refusal reasons and retains authoritative totals.

A four-service synthetic PDF (plans, fractional consultation hours and a site visit) was rendered for review. Its deterministic total was 4496.39 ILS. This is a separate fixture, not a change to the accepted 3726.44 ILS quotations. Live model reruns, hosted deployment and new-renderer hosted acceptance remain pending until separately recorded.

Existing exported Drive artifacts retain their stored bytes and audit records. New PDF rendering may change formatting; it must not be relabelled as the checksum of an older artifact. Drive access continuity/publishing is deliberately deferred at the owner's request.
