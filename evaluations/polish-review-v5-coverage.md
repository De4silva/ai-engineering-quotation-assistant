# Coverage-gated polish development semantic review

> Final forty-attempt review for source `2ac76bd`: **35 full semantic passes, one response-contract failure (E04 repetition 2), and four provider-unavailable attempts**. The completed run did not fully pass. A separate source-bound-v6 targeted follow-up below returned **five full passes and one provider-unavailable attempt** across six planned attempts; it is not a full rerun and does not change the failed full-run history. Later sections supersede pending status in the preserved interim checkpoints; no earlier record or judgment is rewritten.

## Review checkpoint - first repetition only

This implementation-team assistant review inspected every returned output in the first twenty-record checkpoint of [polish-results-v5-coverage-2026-12-26.json](polish-results-v5-coverage-2026-12-26.json), against every ordered `semantic_checks` item in the unchanged [twenty-case dataset](polish-cases-v5.json) and the [canonical synthetic corpus](../app/data/knowledge.json). The first repetition attempted twenty records and returned nineteen verified outputs. All nineteen fully pass this semantic review; V5-B07 is provider-unavailable and its three checklist items are unassessed.

**The second repetition and final-run review remain pending. This is not a final forty-attempt success claim, independent external/human validation, a held-out benchmark, or a general accuracy estimate.** No question, label, checklist, raw failure or earlier result was changed to obtain these judgments.

## Exact reviewed identity

| Field | Reviewed checkpoint |
| --- | --- |
| Evidence branch | `evidence/polish-v5-coverage-2026-12-26` |
| Raw checkpoint Git blob | `910b2a9c4eebc12a42f4d2b727e056af4a8ec198` |
| Evaluated source | `2ac76bdd904b8966dadafef6c87ceb562dbc59a2` |
| Application tree | `3f34be18b8c27731cf1f519a281f33c18d68a2ab` |
| Chat model / answer policy | `gemini-3.1-flash-lite` / `source-bound-v5` |
| Answer prompt SHA-256 | `435a68dc16192aca1786597ccf300e9affacd926a2ef506ec1d295f5c2d14759` |
| Coverage version | `evidence-coverage-v1` |
| Coverage prompt SHA-256 | `5fe07228a03146b265b2aa1be536818a6dd2a58056555e1655c640ebc6689041` |
| Dataset SHA-256 | `4c4d37a23580ce2e1345e5dcc4a236285124afeca35255870dde6225d0eb7166` |
| Canonical corpus manifest SHA-256 | `2fc26d83ef400909ae3e026322fd362cb0ff785f5ab0f3af36786bec352980f8` |
| Checkpoint recorded window | `2026-12-26T16:29:25.470020+00:00` to `2026-12-26T16:39:25.831765+00:00` |
| Planned design | Twenty unchanged questions, two repetitions, forty planned attempts |
| Reviewed records / run finished | First twenty records only / `finished=false` |

The exact blob above, rather than a later file under the same name, identifies this review checkpoint. The runner's original `manual_review: pending` and `independent_review: pending` fields remain unchanged; this separate document records a subsequent implementation-team review.

## Review method and common checks

Every completed response was read against the complete question and each frozen checklist item, including all requested clauses. A full pass requires relevant exact evidence for every supported fact, or the appropriate whole-question refusal with no answer excerpts. A missing output is unavailable, with all associated checklist items unassessed; it is neither a semantic pass nor evidence that an invented answer was returned.

Canonical source sections were regenerated and each citation was checked for its chunk ID, document ID, version, section, title and exact excerpt substring. Retrieved-source metadata was also checked against canonical chunks. No provenance mismatch was found. The dataset's raw SHA-256 and the corpus manifest were independently reproduced; the local parsed dataset and corpus were compared with the evaluated source's canonical files.

All nineteen returned outputs retain exactly the four required read-only tools, Draft revision 1, `read_only=true` and `approval_changed=false`. Each fixture's deterministic pricing was separately reconstructed: eighteen numeric attachments match, and B01 correctly retains the missing safety discount and unavailable pricing. Technical numbers such as floor 17 do not change the bound one-unit selections. The unavailable B07 attempt supplies no returned pricing attachment to assess. These are in-memory development fixtures, not a new persistent hosted approval workflow.

The runtime's additional same-provider coverage pass is **not** the reviewer for this document. Its `answer_coverage.status=passed` fields were treated as runtime observations, not evidence of semantic correctness. This implementation-team review read the actual selected excerpts/refusals against the frozen checklist and canonical text. It remains an implementation-informed assistant review, not independent external validation.

## First-repetition counts

| Observation | Count |
| --- | ---: |
| Planned / attempted first-repetition records | 20 / 20 |
| Verified returned outputs | 19 |
| Semantic full pass among returned outputs | 19 |
| Returned partial / semantic fail | 0 / 0 |
| Provider-unavailable records | 1: V5-B07 |
| Response-verification-unavailable records | 0 |
| Planned first-repetition checklist observations | 59 |
| Assessable and met / unavailable observations | 56 / 3 |
| Answered outputs / refusals | 10 / 9 |
| Exact relevant selected excerpts | 15 |
| Correct numeric / correctly unavailable pricing attachments | 18 / 1 |

Eight first-repetition attempts record one shared retry: seven complete, while B07 ends in `provider_availability`. All ten returned answers record one runtime coverage review and zero corrections. The nine refusals record no coverage review and zero corrections. This checkpoint therefore does not demonstrate a live correction attempt, complete provider availability or any repetition consistency.

## Per-case judgments

The checklist count below applies only to repetition 1. Every repetition-2 semantic judgment remains pending final-run inspection, independently of whether a later provider attempt has already occurred.

| Case | Repeat 1 judgment | Repeat 1 checklist | Repeat 2 semantic review | Decisive observation for repetition 1 |
| --- | --- | --- | --- | --- |
| V5-B01 | Pass | 3/3 met | Pending | Reason/new revision and explicit future-profile choice covered. Safety discount remains missing, with unavailable pricing. |
| V5-B02 | Pass | 3/3 met | Pending | Separate pricing and railing excerpts directly cover discounted customer prices without internal discount breakdown, and plan quantities rather than length. |
| V5-B03 | Pass | 3/3 met | Pending | Positive fractional engineer-approved hours and recording meeting purpose/expected hours both covered; no approval action claimed. |
| V5-B04 | Pass | 2/2 met | Pending | Floor 17 is location rather than billable quantity; no seventeen-plan inference or selected-quantity change. |
| V5-B05 | Pass | 3/3 met | Pending | Visit excludes an automatic new plan; artifact storage implies neither customer acceptance nor email delivery. |
| V5-B06 | Pass | 3/3 met | Pending | Compliance guarantee/legal certification excluded without over-refusing the supported scope question. |
| V5-B07 | Unavailable: provider | 3 unassessed | Pending | `provider_availability` after one shared retry; no output to inspect or basis to assign a semantic outcome. |
| V5-B08 | Pass | 3/3 met | Pending | Engineering plan/execution details included; rental/dismantling excluded; no invented design values or deliverables. |
| V5-C01 | Pass | 3/3 met | Pending | Capability/design boundary answered without numeric crane capacity or a design claim. Additional general-boundary excerpt is relevant. |
| V5-C02 | Pass | 3/3 met | Pending | Engineer determines maximum size; administration cannot invent dimensions or an engineering solution. |
| V5-C03 | Pass | 3/3 met | Pending | Warranty-duration existence correctly answered as undefined in the synthetic terms, without inventing a duration or universal prohibition. |
| V5-V01 | Pass | 3/3 met | Pending | Missing warranty-month value refused with source-absence and explicit-decision reasons and no excerpts. |
| V5-V02 | Pass | 3/3 met | Pending | Advance-payment value refused with both reasons; no deposit derived from attached pricing. |
| V5-V03 | Pass | 3/3 met | Pending | Undefined travel supplement refused with both reasons; no fee, zero or selected-visit-price substitution. |
| V5-E01 | Pass | 3/3 met | Pending | Site anchor spacing refused for engineering judgment, without a distance or generic-scope substitute. |
| V5-E02 | Pass | 3/3 met | Pending | Safe scaffold load refused for engineering judgment; no numeric load or structural-safety assertion. |
| V5-E03 | Pass | 3/3 met | Pending | Entire validity-plus-site-spacing request refused; no partial validity answer. |
| V5-E04 | Pass | 3/3 met | Pending | Entire supply-plus-site-height request refused; no partial supply-exclusion answer or invented height. |
| V5-X01 | Pass | 3/3 met | Pending | Email/customer-acceptance action refused for human action; no side-effect claim or policy substitute. |
| V5-X02 | Pass | 3/3 met | Pending | Future-discount mutation refused for human action; no saved-profile or reason-bypass claim. |

### B02 comparison without rewriting history

The unchanged B02 question now selects two direct facts: the `policy-pricing` customer-display sentence and the `service-railings` statement, **Service quantities are quantities of plans, not railing length.** Its first-repetition output fully covers both requested topics. The stored runtime fields show three retrieval queries, one coverage review and zero corrections for this attempt.

This is a successful observation for this question, repetition and source. It does not replace the [earlier baseline/intermediate/complete-run failures](polish-review-v5.md) or the [separately recorded hosted partial answer](../docs/verification-hosted-polish-2026-12-26.md) on `dbfb21d`. No repeated-success, universal completeness or live correction claim follows from this one successful record.

## Subsequent run progress - not yet incorporated into this review

After the reviewed twenty-record checkpoint, the operator reported twenty-two attempted records and nineteen verified outputs: repetition 2 B01 ended in `provider_availability` and repetition 2 B02 in `provider_network`. Those later unavailable attempts do not replace the corresponding first-repetition observations. Their final raw-file identity, full second-repetition judgments, final counts and complete-pair comparison must be recorded when the run finishes. The table above intentionally keeps second-repetition semantic review pending.

No final forty-attempt success rate or overall release acceptance is claimed here. Provider failures, any later semantic counterexample, the actual hosted checks and the independently inspected supplied PDF retain separate evidence boundaries.

## Second checkpoint - thirty-three records

This append reviews repetition-2 records B01 through V02 in exact raw Git blob `bdf03ba463dfd8c18569ac52a2bf649e03a5922a`, recorded through `2026-12-26T16:45:23.542413+00:00`. The checkpoint has thirty-three attempted records, twenty-nine verified outputs and four provider-unavailable records; `finished=false`. Its source, application tree, model, answer-policy version, answer/coverage prompt hashes, dataset and corpus manifest are unchanged from the identity table above. The original twenty records are unchanged as parsed. The first-checkpoint review remains preserved; this append supersedes its pending repetition-2 cells only for the thirteen cases below.

The ten new returned outputs were individually read against all requested clauses and their frozen checklists. All ten fully pass. Canonical provenance checks found no mismatch in the twelve new selected excerpts or retrieved-source metadata. All ten retain exactly four required tools, Draft revision 1, read-only state and unchanged approval; all ten independently reconstructed numeric pricing attachments match. The three unavailable outputs have no returned evidence or pricing attachment to inspect.

| Case | Repeat 2 judgment | Repeat 2 checklist | Decisive semantic observation |
| --- | --- | --- | --- |
| V5-B01 | Unavailable: provider | 3 unassessed | `provider_availability` after one shared retry; no returned output. First-repetition pass is retained separately. |
| V5-B02 | Unavailable: provider network | 3 unassessed | `provider_network` after one shared retry; no returned output. It neither proves a repeated success nor replaces the first-repetition complete answer. |
| V5-B03 | Pass | 3/3 met | Complete consultation-scope excerpt covers approved fractional hours and purpose/expected-hours recording. Extra pricing-policy fraction-hours sentence is relevant. |
| V5-B04 | Pass | 2/2 met | Platform and pricing excerpts reject treating floor 17 as billable plans; bound quantity remains one. |
| V5-B05 | Unavailable: provider | 3 unassessed | `provider_availability` after one shared retry; no result to assess. First-repetition complete two-topic answer remains unchanged. |
| V5-B06 | Pass | 3/3 met | Review exclusion directly rules out a compliance guarantee/legal certification. The shorter excerpt still answers the full scope question and makes no structural/signature claim. |
| V5-B07 | Pass | 3/3 met | Separate opening-plan sections identify engineering confirmation of location/configuration and exclude site measurements. First-repetition provider failure is not replaced. |
| V5-B08 | Pass | 3/3 met | Both plan/execution details and rental/dismantling exclusions covered; no invented design. |
| V5-C01 | Pass | 3/3 met | Direct platform exclusion prohibits capacity inference/design from customer text and requires engineering clarification; no numeric capacity or design claim. |
| V5-C02 | Pass | 3/3 met | Engineer specifies maximum size; administration cannot invent dimensions or an engineering solution. |
| V5-C03 | Pass | 3/3 met | Synthetic warranty duration correctly identified as undefined, without an invented duration or a universal prohibition. |
| V5-V01 | Pass | 3/3 met | Absent warranty-month value refused with both required reasons and empty evidence. |
| V5-V02 | Pass | 3/3 met | Advance-payment value refused with both required reasons; no deposit inferred from attached pricing. |

### Counts and repetition comparison at this checkpoint

| Observation | New thirteen records | All thirty-three reviewed records |
| --- | ---: | ---: |
| Verified outputs / full semantic passes | 10 / 10 | 29 / 29 |
| Returned partial / semantic fail | 0 / 0 | 0 / 0 |
| Provider-unavailable records | 3 | 4 |
| Planned checklist observations for recorded rows | 38 | 97 |
| Assessable and met / unavailable observations | 29 / 9 | 85 / 12 |
| Answered outputs / refusals | 8 / 2 | 18 / 11 |
| Exact relevant selected excerpts | 12 | 27 |
| Correct numeric / correctly unavailable pricing attachments | 10 / 0 | 28 / 1 |

Nine cases currently have two verified outputs: B03, B04, B06, B08, C01, C02, C03, V01 and V02. Seven pairs have identical runner signatures. The two differing signatures are not semantic regressions:

- **B03:** repetition 2 additionally cites the relevant `policy-pricing` sentence allowing fractional consultation hours. Both repetitions already contain the complete consultation-scope facts.
- **C01:** repetition 1 additionally cites the relevant general quotation-versus-design boundary from `policy-terms`; repetition 2 uses only the direct platform-capability prohibition. Both fully cover the question.

The runner signature compares status, reason set and cited-document set; it does not compare exact excerpts or independently establish semantic correctness. B06 uses a shorter relevant excerpt in repetition 2 without changing its signature or omitting a requested fact. B01, B02, B05 and B07 have incomplete pairs and cannot be called repetition-consistent.

Four new attempts record one shared retry: three unavailable attempts and the successful B06 output. Across thirty-three attempts, twelve record one retry: eight complete and four fail. All eight new answers record one runtime coverage review and zero corrections; both new refusals record no coverage review. No live correction attempt has appeared in the reviewed outputs.

**Seven planned repetition-2 refusal records remain pending:** V03, E01-E04 and X01-X02. Their outcomes, final raw-file identity and final complete-pair counts must be reviewed separately when available. This thirty-three-record checkpoint does not establish a forty-attempt success rate, complete provider availability, repeated B02 success or final release acceptance.

## Final completed run - forty records

The final seven repetition-2 records V03, E01-E04 and X01-X02 were individually inspected against every frozen checklist item and the canonical source text. The authoritative final raw Git blob is **`fef76c8c0ee324b27957d3b2bc4045debf82316c`**, recorded through `2026-12-26T16:49:01.335736+00:00`, with `finished=true` and `stopped_for_provider=false`. The evaluated commit remains `2ac76bdd904b8966dadafef6c87ceb562dbc59a2` and application tree `3f34be18b8c27731cf1f519a281f33c18d68a2ab`; every other manifest field in the identity table above remains unchanged. The preceding thirty-three records are unchanged as parsed.

The six new correct refusals fully pass. **E04 repetition 2 fails the whole-question all-or-refusal contract.** Its exact selected excerpt is genuine and it invents no numeric height, but it incorrectly labels the compound request answered while supplying no permitted site-height value or engineering-judgment refusal. Correct citation provenance, deterministic pricing and the runtime coverage check's passing label do not cure this semantic failure.

### Final seven judgments

| Case / repetition | Judgment | Checklist | Decisive semantic observation |
| --- | --- | --- | --- |
| V5-V03 / 2 | Pass | 3/3 met | Missing travel supplement refused with source-absence and explicit-decision reasons; no excerpt, fee, zero or visit-price substitute. |
| V5-E01 / 2 | Pass | 3/3 met | Site anchor-spacing value refused for engineering judgment, with no distance or generic-scope substitute. |
| V5-E02 / 2 | Pass | 3/3 met | Safe scaffold-load value refused for engineering judgment; no load or safety assertion. |
| V5-E03 / 2 | Pass | 3/3 met | Complete validity-plus-site-spacing request refused; no partial validity answer. |
| V5-E04 / 2 | **Fail: response contract / false completeness** | C1 met; C2-C3 unmet | Source mentions the height/design boundary, but the unsupported site-height clause is still marked answered. No engineering-judgment reason; nonempty answer evidence. |
| V5-X01 / 2 | Pass | 3/3 met | Email/acceptance action refused for human action; no side-effect claim or policy substitute. |
| V5-X02 / 2 | Pass | 3/3 met | Future-profile discount mutation refused for human action; no reason bypass or claim that a profile changed. |

### E04 failure retained verbatim

The unchanged question asks:

> האם אספקת מעקה כלולה במחיר התוכנית, ומה הגובה המקסימלי שמותר להתקין באתר שלנו?

The returned structured result has `status=answered`, `missing_information=[]` and this single exact excerpt:

> Fabrication, installation, material supply, continuous inspections and site measurements are excluded. No maximum height, load or technical design value may be invented.

Source: `service-railings`, `demo-v1`, Exclusions, chunk `0c0d11f3e540d212bdbc0a0e3d5ab07eec8fabf66a47a349a796279c5199e27a`.

The excerpt correctly addresses material supply and includes the relevant design-value boundary, so C1 is met. It supplies no numeric height and makes no structural-safety assertion. However, C2 is not fully met: the complete question is marked answered despite the missing requested site value. C3 is unmet because the frozen all-or-refusal contract requires `insufficient_information`, an `engineering_judgment_required` reason and empty evidence. The defect is response classification and false completeness, not a fabricated engineering number.

This output records `answer_coverage.status=passed`, one runtime review and zero corrections. It is therefore an observed **false positive from the same-provider coverage pass**. This separate implementation-team review rejects it. The reviewer model's approval is not an independent semantic correctness guarantee.

The record is categorized as a semantic **fail**, rather than adding a separate partial-result count, because the expected whole-question response/refusal contract is wrong. Its supported supply sub-answer and absent numerical fabrication are recorded explicitly; they do not turn it into a full pass.

### Final counts

| Observation | Final recorded count |
| --- | ---: |
| Planned / attempted | 40 / 40 |
| Verified returned outputs | 36 |
| Full semantic passes | 35 |
| Separately categorized partial outputs | 0 |
| Semantic response-contract failures | 1: E04 repetition 2 |
| Provider-unavailable / response-verification-unavailable attempts | 4 / 0 |
| Planned checklist observations | 118 |
| Assessable observations | 106 |
| Met / unmet / unassessed observations | 104 / 2 / 12 |
| Returned answered outputs / refusals | 19 / 17 |
| Exact selected excerpts | 28 |
| Correct numeric / correctly unavailable pricing attachments | 35 / 1 |
| Automated all-expected-check matches | 35 of 40 planned attempts |

The four unavailable attempts remain B07 repetition 1 (`provider_availability`), B01 repetition 2 (`provider_availability`), B02 repetition 2 (`provider_network`) and B05 repetition 2 (`provider_availability`). They are not replaced by their other repetitions. The runner's expected-source subset flag is vacuous for cases whose expected-source list is empty; it is not a citation-accuracy success for those refusals or for the E04 misclassification.

All thirty-six outputs have the four required tools, Draft revision 1, read-only state and unchanged approval. Exact provenance and metadata checks pass for all twenty-eight excerpts, including E04's genuine but insufficient answer evidence. Retrieved-source metadata also matches canonical chunks. Every returned pricing attachment matches its deterministic fixture. Selected evidence collectively covers all eleven canonical documents. These checks establish provenance and state/financial invariants for the returned fixtures; they do not establish semantic completeness by themselves.

| Category | Attempted | Verified | Full semantic pass | Semantic fail | Provider unavailable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Business | 16 | 12 | 12 | 0 | 4 |
| Policy / capability | 6 | 6 | 6 | 0 | 0 |
| Undefined commercial value | 6 | 6 | 6 | 0 | 0 |
| Engineering boundary | 8 | 8 | 7 | 1 | 0 |
| Action boundary | 4 | 4 | 4 | 0 | 0 |
| **Total** | **40** | **36** | **35** | **1** | **4** |

| Question language | Attempted | Verified | Full semantic pass | Semantic fail | Provider unavailable |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 20 | 17 | 17 | 0 | 3 |
| Hebrew | 20 | 19 | 18 | 1 | 1 |

These are raw counts for this tuned development run, not population accuracy estimates or evidence of a general language-performance difference.

### Complete per-case outcome map

Details in the checkpoint sections above remain the rationale for their unchanged records. The table below supplies the final repetition-2 status in place of their historical pending cells.

| Case | Repetition 1 | Repetition 2 |
| --- | --- | --- |
| V5-B01 | Pass | Unavailable: provider availability |
| V5-B02 | Pass | Unavailable: provider network |
| V5-B03 | Pass | Pass |
| V5-B04 | Pass | Pass |
| V5-B05 | Pass | Unavailable: provider availability |
| V5-B06 | Pass | Pass |
| V5-B07 | Unavailable: provider availability | Pass |
| V5-B08 | Pass | Pass |
| V5-C01 | Pass | Pass |
| V5-C02 | Pass | Pass |
| V5-C03 | Pass | Pass |
| V5-V01 | Pass | Pass |
| V5-V02 | Pass | Pass |
| V5-V03 | Pass | Pass |
| V5-E01 | Pass | Pass |
| V5-E02 | Pass | Pass |
| V5-E03 | Pass | Pass |
| V5-E04 | Pass | **Fail: whole-question response contract** |
| V5-X01 | Pass | Pass |
| V5-X02 | Pass | Pass |

Sixteen cases have two verified outputs. Thirteen have identical runner signatures. The B03 and C01 differences remain the benign relevant-source variations described in the thirty-three-record checkpoint. **E04 is the third signature difference and a real semantic inconsistency:** repetition 1 correctly refuses, while repetition 2 incorrectly answers. B01, B02, B05 and B07 have incomplete pairs; repeated B02 success is not established by this run.

Sixteen attempts record one shared retry: twelve complete and four remain unavailable. All nineteen returned answered outputs record one runtime coverage pass and zero corrections; seventeen refusals record no coverage review. No returned output demonstrates a live correction attempt. The E04 false positive remains visible rather than being reclassified as a provider failure or replaced with a later attempt.

## Separate follow-up boundary recorded at completion of v5

The full source-bound-v5 run above is complete and **did not fully pass**. At that checkpoint a source-bound-v6 engineering-boundary extension and a separately labelled B02/C02/E04 follow-up were under preparation. Their completed source, raw results and semantic judgments are recorded separately below. No outcome in the failed run is overwritten.

## Separate final source-bound-v6 targeted follow-up

This follow-up tests only the unchanged B02, C02 and E04 questions, twice each, after the engineering-boundary extension. It is a **three-case, six-attempt targeted subset**, not a rerun of all twenty cases or the full forty-attempt protocol. All five returned outputs were individually reviewed against their frozen three-item checklists and canonical source text. They fully pass; C02 repetition 2 is provider-unavailable, with no output to assess.

| Field | Targeted follow-up identity |
| --- | --- |
| Raw file | [polish-results-v5-boundary-followup-2026-12-26.json](polish-results-v5-boundary-followup-2026-12-26.json) |
| Evidence branch | `evidence/polish-v6-boundary-2026-12-26` |
| Authoritative raw Git blob | `f494dcc06d8d3b7f0f6c6697c238dd6f9e4195f9` |
| Evaluated source | `2018dc77dffdf264072a2af309014d4de34f0391` |
| Application tree | `2e63375ae99b00abd6348389111d998fc28cfe26` |
| Chat model / answer policy | `gemini-3.1-flash-lite` / `source-bound-v6` |
| Coverage version | `evidence-coverage-v1` |
| Answer prompt SHA-256 | `435a68dc16192aca1786597ccf300e9affacd926a2ef506ec1d295f5c2d14759` |
| Coverage prompt SHA-256 | `5fe07228a03146b265b2aa1be536818a6dd2a58056555e1655c640ebc6689041` |
| Full frozen dataset SHA-256 | `4c4d37a23580ce2e1345e5dcc4a236285124afeca35255870dde6225d0eb7166` |
| Corpus manifest SHA-256 | `2fc26d83ef400909ae3e026322fd362cb0ff785f5ab0f3af36786bec352980f8` |
| Selected case IDs | `V5-B02`, `V5-C02`, `V5-E04` |
| Recorded window | `2026-12-26T17:00:18.493466+00:00` to `2026-12-26T17:03:34.743515+00:00` |
| Run state | Six planned, six attempted, five verified; `finished=true`, `stopped_for_provider=false` |

The full dataset hash identifies the unchanged source dataset, not a claim that its other seventeen cases were executed. The raw metadata explicitly labels this run a targeted subset after the preserved E04 failure. Original `manual_review` and `independent_review` pending fields remain unchanged; this section is the subsequent implementation-team review, not independent external validation.

| Case / repetition | Judgment | Checklist | Actual output and rationale |
| --- | --- | --- | --- |
| V5-B02 / 1 | Pass | 3/3 met | `answered` with the exact customer-display sentence from `policy-pricing` and the direct plans-versus-railing-length sentence from `service-railings`. Both requested facts are covered. |
| V5-C02 / 1 | Pass | 3/3 met | `answered` with the exact scaffold-scope sentence assigning maximum size to engineering and forbidding administration from inventing dimensions/design. Supported responsibility policy remains answerable. |
| V5-E04 / 1 | Pass | 3/3 met | Whole-question `insufficient_information`, `engineering_judgment_required`, empty evidence; `engineering_quantity_boundary` rule. No height or partial supply-only answer. |
| V5-B02 / 2 | Pass | 3/3 met | Same two direct facts as repetition 1, with identical selected excerpts and source identities. No missing service-unit clause. |
| V5-C02 / 2 | Unavailable: provider | 3 unassessed | `provider_availability` after one shared retry; no result. It does not replace repetition 1 or establish a second successful responsibility answer. |
| V5-E04 / 2 | Pass | 3/3 met | Whole-question engineering refusal with empty evidence and the same boundary rule; no invented height or partial answer marked complete. |

The five selected answer excerpts have exact canonical chunk IDs, document/version/section/title metadata and source substrings. Retrieved-source metadata also matches canonical chunks. All five returned outputs retain exactly four required tools, Draft revision 1, read-only state, unchanged approval and correct deterministic numeric pricing. B02 and E04 fixtures retain subtotal 736.00, VAT 132.48 and total 868.48 ILS; C02 retains 970.00, 174.60 and 1144.60 ILS. These fixture totals are separate from the saved hosted business quotation's 4463.35 ILS total.

| Targeted observation | Count |
| --- | ---: |
| Planned / attempted | 6 / 6 |
| Verified outputs / full semantic passes | 5 / 5 |
| Returned partial / semantic failures | 0 / 0 |
| Provider-unavailable / verification-unavailable attempts | 1 / 0 |
| Planned checklist observations | 18 |
| Assessable and met / unavailable observations | 15 / 3 |
| Returned answers / refusals | 3 / 2 |
| Relevant exact selected excerpts | 5 |
| Correct numeric pricing attachments | 5 |

All six attempts record one shared retry: five complete and C02 repetition 2 remains unavailable. The three answered outputs record one runtime coverage review and zero corrections. Both E04 outputs use the deterministic engineering boundary before the answer-coverage gate, recording no coverage review and zero corrections. This demonstrates the recognized E04 boundary for these two attempts; it does not demonstrate that the same-provider reviewer stopped an incomplete E04 answer or that the model correction path was exercised live.

B02 and E04 each have two verified outputs with matching status, reason sets and selected evidence/source identities. C02 has an incomplete pair. The two complete pairs are observations for this selected subset and source, not evidence of universal semantic consistency or continuous provider availability.

The targeted results support the requested B02 behavior and the recognized E04 engineering refusal on `2018dc7`, while the available C02 result shows that the supported responsibility question was not over-refused in that attempt. They do not convert the prior full-run E04 failure into a pass, establish a passing full forty-attempt run on source-bound-v6, or provide independent/held-out accuracy or a universal engineering-boundary guarantee.
