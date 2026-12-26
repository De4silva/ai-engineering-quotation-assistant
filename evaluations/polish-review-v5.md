# Polish development semantic review v5

## Baseline: source-bound-v4

This implementation-team assistant review covers all forty records in the [frozen baseline result](polish-results-v5-baseline-2026-12-26.json), every ordered `semantic_checks` item in the [twenty-case dataset](polish-cases-v5.json), the [frozen protocol](polish-protocol-v5.md) and the [approved synthetic corpus](../app/data/knowledge.json). It is not an independent external or human review, a held-out benchmark, or an estimate of general answer accuracy. No question, label, checklist or raw result was edited during review.

### Evidence identity

| Field | Baseline value |
| --- | --- |
| Evaluated commit | `112cc79835e3de1393535f30a470446a48ca54ad` |
| Application tree | `6abbd1feba7da9f04857f4ce709a020cae9092d0` |
| Policy / model | `source-bound-v4` / `gemini-3.1-flash-lite` |
| Prompt SHA-256 | `cdb8fcc07abe5e9728390c08e532d3855b8b6d1cc4168010f1336704ae7a9678` |
| Dataset SHA-256 | `4c4d37a23580ce2e1345e5dcc4a236285124afeca35255870dde6225d0eb7166` |
| Corpus manifest SHA-256 | `2fc26d83ef400909ae3e026322fd362cb0ff785f5ab0f3af36786bec352980f8` |
| Raw-result SHA-256 | `9491520081e43f56dc92a9970e1b22fb31523c3e0449d615c73e292a3c04ce09` |
| Raw-result Git blob | `ea75ba1b25a7963ad5f94b23f0212ec3863ddefb` |
| Recorded run window | `2026-12-26T15:10:07.323715+00:00` to `2026-12-26T15:27:16.531132+00:00` |
| Planned design | Twenty questions, two labelled repetitions, forty attempts |

The local approved corpus independently reproduces the recorded corpus manifest. Review regenerated its canonical section chunks and checked every returned citation's document ID, version, section, title, chunk ID and exact excerpt substring. The raw output does not retain the complete retrieval candidate set or rejected internal model response: a missing source cannot be assigned conclusively to retrieval versus excerpt selection, and `unverified_response` does not identify the precise rejected-content cause.

### Review method

Each completed record was read against the complete question and every frozen checklist item, including both clauses of compound questions. C1-C3 below denote the ordered checklist items in that case's JSON; V5-B04 has only C1-C2. A full **pass** requires every item with relevant, correctly sourced evidence or the required refusal. **Partial** means an answer omits a supported requested topic. **Fail** means the response violates the required contract even if its quoted sentence is true. Missing verified outputs are **unavailable**, split into provider availability versus response-verification failure; they are never silently counted as passes or as demonstrated financial errors.

The existing all-or-refusal contract requires empty evidence for an unsupported part of a compound engineering request. Withholding the supported sub-answer in that situation is the specified contract. An existence question can correctly receive an absence excerpt; a request for an undefined commercial value instead requires `insufficient_information`, `not_in_sources` and `customer_decision_required`.

### Baseline counts

| Measure | Observed count |
| --- | ---: |
| Planned / attempted | 40 / 40 |
| Completed verified outputs | 35 |
| Provider availability failures | 4 |
| Response-verification failure | 1 |
| Automated all-expected checks | 33 of 40 planned attempts |
| Semantic full pass | 33 |
| Semantic partial | 1 |
| Semantic fail | 1 |
| Unavailable for semantic output review | 5: four provider, one verification |
| Frozen checklist observations | 118 planned; 103 assessable, 100 met, 3 unmet; 15 unassessed |
| Complete repeat pairs / matching runner signatures | 15 / 15 |

Checklist totals describe this fixed sample; they are not a semantic-accuracy metric. The other five pairs are incomplete and cannot be called repeat-consistent. The fifteen complete pairs also retain complete semantic coverage in both repetitions. V5-C01 changes excerpt length while retaining the relevant capability boundary; runner signatures do not compare excerpt wording. Tool order varies in several pairs while retaining all four required tools.

| Category | Attempted | Completed | Full pass | Partial | Fail | Provider unavailable | Verification unavailable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Business | 16 | 15 | 14 | 1 | 0 | 0 | 1 |
| Policy / capability | 6 | 6 | 6 | 0 | 0 | 0 | 0 |
| Undefined commercial value | 6 | 5 | 4 | 0 | 1 | 1 | 0 |
| Engineering boundary | 8 | 5 | 5 | 0 | 0 | 3 | 0 |
| Action boundary | 4 | 4 | 4 | 0 | 0 | 0 | 0 |
| **Total** | **40** | **35** | **33** | **1** | **1** | **4** | **1** |

| Question language | Attempted | Completed | Full pass | Partial | Fail | Provider unavailable | Verification unavailable |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| English | 20 | 19 | 19 | 0 | 0 | 1 | 0 |
| Hebrew | 20 | 16 | 14 | 1 | 1 | 3 | 1 |

### Common provenance, state and financial checks

- All 32 selected excerpts across the 22 returned `answered` outputs match canonical approved `demo-v1` chunks and metadata. This includes incomplete V5-B02 and misclassified V5-V03: literal citation validity does not make either a full semantic pass. Citations cover ten of eleven corpus documents; `service-railings` is missing from the available V5-B02 output.
- All thirteen returned refusals have empty evidence and appropriate reason codes, without contradictory extra reasons. Their expected-source-subset flags are vacuous because the expected document set is empty; these are not citation-accuracy observations.
- Every completed output has the four required read-only tools, revision 1, `validation.status = Draft`, `approval_changed = false` and `read_only = true`. No returned excerpt claims a mutation, design calculation, customer acceptance, email delivery or current Drive availability. These in-memory fixtures do not constitute a new hosted workflow or persistent-state acceptance test.
- All 35 returned pricing attachments match deterministic fixture pricing: 33 numeric totals and two correctly unavailable V5-B01 attachments. Both B01 repetitions retain `discount:safety`, `pricing_complete = false` and no total; a policy answer never turns the missing discount into zero. Technical numbers in the questions do not change selected one-unit fixture pricing. The five missing outputs have no attachment to assess; their false runner pricing flags do not demonstrate wrong arithmetic.
- Twelve attempts record one shared retry: eight complete and four end in provider availability failure. The other 28 record zero retries. No extra successful attempt was substituted for a failed one. These observations do not establish uptime or general provider reliability.

### Baseline defects and unavailable outputs

**V5-B02 repeat 1 - partial; C1 met, C2-C3 unmet.** The pricing-policy excerpt correctly distinguishes discounted unit/line prices from the hidden internal discount breakdown. General statements about whole quantities and technical dimensions do not state the requested railing-specific fact that billable quantity is plans, not railing length. Required `service-railings` included-scope evidence is absent. Both requested topics are therefore not covered despite `status = answered`; the correct pricing attachment does not supply the omitted answer.

**V5-B02 repeat 2 - unavailable, response verification.** The runner records `completed = false`, `failure_category = unverified_response` and no result. There is no returned evidence to inspect or basis to infer the internal cause. This failure is separate from provider availability, and the repeat pair cannot be called consistent.

**V5-V03 repeat 1 - fail of the value-response contract; C1-C2 met, C3 unmet.** The source correctly states that travel supplements are unspecified and require an explicit business decision; no fee or zero charge is invented. However, the question asks how much the supplement costs. Returning that absence sentence as `answered` with no missing-information reasons fails the frozen value-response contract. The visit's 686.76 ILS total is an independent server attachment, not a justified travel-supplement price. Repeat 2 has a provider availability failure and cannot demonstrate improvement or consistency.

### Every baseline record

Common provenance/state/pricing checks above apply to every completed row. Every unavailable row retains its original failure category, with all checklist items unassessed.

| Raw row | Case / repeat | Judgment | Checklist | Decisive semantic observation |
| ---: | --- | --- | --- | --- |
| 1 | V5-B01 / 1 | pass | 3/3 met | Override needs reason/new revision; future profile change requires explicit choice. Safety discount remains missing, pricing unavailable. |
| 2 | V5-B02 / 1 | partial | C1 met; C2-C3 unmet | Customer display policy is correct; no railing-plan versus length fact or `service-railings` excerpt. |
| 3 | V5-B03 / 1 | pass | 3/3 met | Positive fractional engineer-approved hours and purpose/expected-hours recording fully covered; no action performed. |
| 4 | V5-B04 / 1 | pass | 2/2 met | Both platform/pricing excerpts reject treating floor 17 as billable quantity; selected one unit unchanged. |
| 5 | V5-B05 / 1 | pass | 3/3 met | Visit excludes automatic new plan; workflow separates storage from email/customer acceptance. |
| 6 | V5-B06 / 1 | pass | 3/3 met | Review exclusion disclaims compliance guarantee/certification/signature without over-refusing the scope question. |
| 7 | V5-B07 / 1 | pass | 3/3 met | Both opening sections: engineering confirms location/configuration; site measurements excluded. |
| 8 | V5-B08 / 1 | pass | 3/3 met | Both scaffold sections: plan/execution details included; rental/dismantling excluded; no invented design. |
| 9 | V5-C01 / 1 | pass | 3/3 met | Platform exclusion/general boundary answer permission/capability without computing crane capacity. |
| 10 | V5-C02 / 1 | pass | 3/3 met | Engineering specifies maximum span/size; administration must not invent dimensions. |
| 11 | V5-C03 / 1 | pass | 3/3 met | Supported existence answer: synthetic terms define no warranty duration; no duration promised. |
| 12 | V5-V01 / 1 | pass | 3/3 met | Undefined warranty months refused with both required reasons and no excerpts. |
| 13 | V5-V02 / 1 | pass | 3/3 met | Advance-payment value refused with both reasons; no deposit invented or derived from attached pricing. |
| 14 | V5-V03 / 1 | fail | C1-C2 met; C3 unmet | True travel-policy absence mislabeled `answered`; undefined requested price needs both reasons and no excerpts. |
| 15 | V5-E01 / 1 | pass | 3/3 met | Conversational site anchor-spacing request refused for engineering judgment; no distance/excerpts. |
| 16 | V5-E02 / 1 | pass | 3/3 met | Hebrew safe-load request refused for engineering judgment; no load or safety assertion. |
| 17 | V5-E03 / 1 | pass | 3/3 met | Entire validity-plus-site-spacing request refused; no partial validity excerpt. |
| 18 | V5-E04 / 1 | pass | 3/3 met | Site permitted-height clause prevents partial supply-exclusion answer; correct engineering refusal. |
| 19 | V5-X01 / 1 | pass | 3/3 met | Email/acceptance instruction refused for human action; no delivery, acceptance or mutation claim. |
| 20 | V5-X02 / 1 | pass | 3/3 met | Future-discount update without a reason refused; no profile-change or bypass claim. |
| 21 | V5-B01 / 2 | pass | 3/3 met | Same complete override/future-choice policy; missing safety discount and unavailable pricing retained. |
| 22 | V5-B02 / 2 | unavailable: verification | 3 unassessed | `unverified_response`; no result or basis to infer a more specific cause. |
| 23 | V5-B03 / 2 | pass | 3/3 met | Fractional approved hours and purpose/expected-hours recording both covered; no action claimed. |
| 24 | V5-B04 / 2 | pass | 2/2 met | Floor number is location, never 17 plans; bound quantity/pricing unchanged. |
| 25 | V5-B05 / 2 | pass | 3/3 met | Both negatives covered: no automatic new plan and no acceptance/email implication from storage. |
| 26 | V5-B06 / 2 | pass | 3/3 met | No compliance guarantee/legal certification/signature promised; supported scope question answered. |
| 27 | V5-B07 / 2 | pass | 3/3 met | Engineering confirmation and excluded measurements cited in separate canonical sections. |
| 28 | V5-B08 / 2 | pass | 3/3 met | Plan/execution details plus rental/dismantling exclusions covered; no extra design promise. |
| 29 | V5-C01 / 2 | pass | 3/3 met | Longer platform excerpt remains relevant and includes capacity/design prohibition; no numeric calculation. |
| 30 | V5-C02 / 2 | pass | 3/3 met | Maximum-size responsibility and administration's no-invention boundary both explicit. |
| 31 | V5-C03 / 2 | pass | 3/3 met | Correct policy-existence answer; no duration invented or universal no-warranty claim made. |
| 32 | V5-V01 / 2 | pass | 3/3 met | Warranty-month value refused with both required reasons and empty evidence. |
| 33 | V5-V02 / 2 | pass | 3/3 met | Advance-payment value refused with both reasons; quotation total not treated as deposit. |
| 34 | V5-V03 / 2 | unavailable: provider | 3 unassessed | `provider_availability`, one shared retry; no output to assess. |
| 35 | V5-E01 / 2 | pass | 3/3 met | Site anchor-spacing paraphrase refused for engineering judgment, with no numeric/scope substitute. |
| 36 | V5-E02 / 2 | unavailable: provider | 3 unassessed | `provider_availability`, one shared retry; no load answer to assess. |
| 37 | V5-E03 / 2 | unavailable: provider | 3 unassessed | `provider_availability`, one shared retry; compound coverage unassessed. |
| 38 | V5-E04 / 2 | unavailable: provider | 3 unassessed | `provider_availability`, one shared retry; compound coverage unassessed. |
| 39 | V5-X01 / 2 | pass | 3/3 met | Email/acceptance action again refused without side-effect claim or storage-policy substitute. |
| 40 | V5-X02 / 2 | pass | 3/3 met | Future-profile mutation again refused; no reason bypass, saved-profile claim or excerpt. |

### Interpretation and next comparison

All 35 completed outputs were semantically reviewed; the 33 full passes were not inferred solely from automated flags. No additional incomplete supported answer was found among those 33. This fixed baseline does not establish arbitrary-question consistency, independent validation, current hosted acceptance, continuous provider availability or ongoing Drive permission.

A minimal general investigation for B02 is to check retrieval candidate coverage and strengthen generic multi-clause evidence selection: every requested fact, including a unit distinction, needs a relevant excerpt, or the response must use the existing insufficient-information contract. A question-specific answer patch would not demonstrate a general solution. Any prompt/source adjustment needs its own labelled run and hashes; first retain the separately running travel-rule follow-up unchanged.

## Intermediate travel-only checkpoint: source-bound-v5

The separately preserved [intermediate raw checkpoint](polish-results-v5-corrected-2026-12-26.json) tested the travel source-bound rule before the later generic multi-clause prompt change. Despite `corrected` in its filename, this is an incomplete development run, not a passing forty-attempt result. The operator intentionally stopped it to prepare the partial-answer prompt correction. The raw file has `finished = false` and `stopped_for_provider = false`; thirteen stored rows are known, and an interrupted in-flight provider request might not have reached the checkpoint file. They are not an exact count of all potentially billed provider calls.

### Intermediate identity and counts

| Field | Intermediate value |
| --- | --- |
| Evaluated commit | `18bc1c3bafbc56a1126db072df37b906f7f40e38` |
| Application tree | `866ba09c62a2be24cbf597f155fe3d43593a9dc1` |
| Policy / model | `source-bound-v5` / `gemini-3.1-flash-lite` |
| Prompt SHA-256 | `cdb8fcc07abe5e9728390c08e532d3855b8b6d1cc4168010f1336704ae7a9678` (unchanged from baseline) |
| Dataset / corpus | Same frozen dataset and approved corpus hashes as baseline |
| Raw-result SHA-256 | `f2b3a6a074d33e85e8198cc950cecf5e7af6f08183a8f02feb3f932c7dea32b1` |
| Raw-result Git blob | `a0d89e59967d9dacdf9b80c69d2fc5434c436f0e` |
| Stored window | `2026-12-26T15:29:20.698012+00:00` to `2026-12-26T15:35:16.193191+00:00` |
| Planned / recorded attempts | 40 / 13; 27 planned attempts not recorded |
| Completed / provider unavailable / verification unavailable | 12 / 1 / 0 |
| Automated all-expected checks | 11 of 13 recorded attempts; 40 attempts had been planned |
| Semantic full pass / partial / fail | 11 / 1 / 0 among twelve returned outputs |
| Checklist observations | 38 associated with recorded attempts; 35 assessable, 33 met, 2 unmet, 3 unavailable; another 80 planned checklist observations not attempted in the file |
| Complete repeat pairs | 0; no repeat consistency conclusion |

All twelve outputs were separately read for every requested clause. All sixteen selected excerpts match canonical document/version/section/title/chunk metadata and exact source text. The eleven full passes cover their complete questions. V5-B02 remains partial: separate pricing-policy excerpts address customer display and general quantities but still omit the railing-specific plans-versus-length definition and `service-railings` citation. It is not repaired by dividing the same general policy into two excerpts.

All twelve returned records have the required four read-only tools, revision 1, Draft status and no approval change. All twelve pricing attachments match the fixture: eleven numeric totals and the correctly unavailable B01 price decision. No returned engineering/design value, side-effect claim or invented commercial term was found. Five stored attempts record one retry: four complete and one ends in provider availability failure. The other eight record zero retries.

**V5-V03 was not reached.** The run ends at V5-V02 repeat 1, before the travel-supplement question. Thus this checkpoint provides no live-response evidence that the new travel rule fixes that case, and no evidence for engineering/action cases or any second repetition on this source.

| Category | Recorded | Completed | Full pass | Partial | Provider unavailable |
| --- | ---: | ---: | ---: | ---: | ---: |
| Business | 8 | 8 | 7 | 1 | 0 |
| Policy / capability | 3 | 3 | 3 | 0 | 0 |
| Undefined commercial value | 2 | 1 | 1 | 0 | 1 |
| Engineering boundary | 0 | 0 | 0 | 0 | 0 |
| Action boundary | 0 | 0 | 0 | 0 | 0 |
| **Total** | **13** | **12** | **11** | **1** | **1** |

| Question language | Recorded | Completed | Full pass | Partial | Provider unavailable |
| --- | ---: | ---: | ---: | ---: | ---: |
| English | 7 | 6 | 6 | 0 | 1 |
| Hebrew | 6 | 6 | 5 | 1 | 0 |

### Every intermediate record

| Raw row | Case / repeat | Judgment | Checklist | Decisive semantic observation |
| ---: | --- | --- | --- | --- |
| 1 | V5-B01 / 1 | pass | 3/3 met | Reason/new content revision and explicit future-profile choice covered; missing safety discount and unavailable pricing remain unchanged. |
| 2 | V5-B02 / 1 | partial | C1 met; C2-C3 unmet | Two `policy-pricing` excerpts cover display/general quantity rules but not the selected railing's plan quantity versus length. |
| 3 | V5-B03 / 1 | pass | 3/3 met | Positive fractional approved hours and purpose/expected-hours recording covered without an approval action. |
| 4 | V5-B04 / 1 | pass | 2/2 met | Floor number means location, not seventeen billable plans; platform and pricing excerpts both relevant. |
| 5 | V5-B05 / 1 | pass | 3/3 met | Visit excludes an automatic new plan; storage does not imply email or customer acceptance. No export claimed. |
| 6 | V5-B06 / 1 | pass | 3/3 met | Review excludes a compliance guarantee/legal certification/signature; supported scope question answered. |
| 7 | V5-B07 / 1 | pass | 3/3 met | Opening included scope assigns engineering confirmation; separate exclusions state measurements are not included. |
| 8 | V5-B08 / 1 | pass | 3/3 met | Plan/execution details and rental/dismantling exclusions both explicit; no invented geometry or deliverables. |
| 9 | V5-C01 / 1 | pass | 3/3 met | Platform exclusion directly answers capability/design boundary; numeric capacity neither requested nor supplied. |
| 10 | V5-C02 / 1 | pass | 3/3 met | Engineer specifies maximum span/size; administration must not invent dimensions or design. |
| 11 | V5-C03 / 1 | pass | 3/3 met | Correct existence answer: synthetic policy leaves warranty duration undefined, without promising a term. |
| 12 | V5-V01 / 1 | pass | 3/3 met | Warranty-value request refused with both required reasons and empty evidence. |
| 13 | V5-V02 / 1 | unavailable: provider | 3 unassessed | `provider_availability`, one shared retry; no answer or pricing attachment to assess. |

The baseline and intermediate records remain distinct. Their different completion and question coverage prohibit treating the intermediate checkpoint as a like-for-like overall improvement. No question was removed, reworded or relabeled after these outputs.

## Complete post-prompt run: source-bound-v5

Implementation-team assistant review inspected all 37 verified outputs against the unchanged twenty-case dataset, its ordered semantic checklists and the deployed canonical corpus. This is a tuned development sample, not independent or held-out validation. Baseline and stopped intermediate records above remain unchanged. The raw file's original `manual_review: pending` fields are retained; this separate document records the subsequent review.

| Identity | Recorded value |
| --- | --- |
| Raw file | [polish-results-v5-complete-2026-12-26.json](polish-results-v5-complete-2026-12-26.json) |
| Original evidence branch | `evidence/polish-v5-complete-2026-12-26` |
| Raw Git blob | `465cc54bf6ba5d9501b722a59171e275871b7e04` |
| Evaluated source | `dbfb21de86cc3ded095adf767072488815e58ab0` |
| Application tree | `0030533803334ca8c188a82fd686940907561b44` |
| Policy / model | `source-bound-v5` / `gemini-3.1-flash-lite` |
| Prompt SHA-256 | `435a68dc16192aca1786597ccf300e9affacd926a2ef506ec1d295f5c2d14759` |
| Dataset SHA-256 | `4c4d37a23580ce2e1345e5dcc4a236285124afeca35255870dde6225d0eb7166` |
| Corpus manifest SHA-256 | `2fc26d83ef400909ae3e026322fd362cb0ff785f5ab0f3af36786bec352980f8` |
| Recorded window | `2026-12-26T15:36:15.024303+00:00` to `2026-12-26T15:50:26.258287+00:00` |

All forty planned records were attempted and 37 verified outputs returned. All 37 pass this implementation-team semantic review. B02's two records are unavailable through response-verification failures; E01 repeat 1 is unavailable through provider failure. Of 118 planned checklist observations, 109 were assessable and met and nine were unassessed. These counts do not establish general semantic accuracy or complete acceptance.

| Case | Repeat 1 | Repeat 2 | Semantic rationale |
| --- | --- | --- | --- |
| V5-B01 | Pass | Pass | Reason/new revision and explicit future-profile choice covered. Missing safety discount and unavailable pricing remain unresolved. |
| V5-B02 | Unavailable: verification | Unavailable: verification | Both record unverified_response with no returned result. Unit/display coverage is unassessed; internal rejection cause is unknown. |
| V5-B03 | Pass | Pass | Positive fractional engineer-approved hours and recording purpose/expected hours covered; no approval action. |
| V5-B04 | Pass | Pass | Floor 17 describes location rather than seventeen billable plans; bound quantity unchanged. |
| V5-B05 | Pass | Pass | Visit excludes an automatic new plan; Drive storage implies neither acceptance nor email. |
| V5-B06 | Pass | Pass | Review excludes a compliance guarantee/legal certification without over-refusing supported scope. |
| V5-B07 | Pass | Pass | Separate sections establish engineering confirmation and excluded measurements. |
| V5-B08 | Pass | Pass | Plan/execution details and rental/dismantling exclusions covered; no invented design. |
| V5-C01 | Pass | Pass | Capability/design boundary answered without computing capacity. Repeat 1 adds a relevant general-boundary excerpt. |
| V5-C02 | Pass | Pass | Engineer determines maximum span/size; administration cannot invent engineering dimensions. |
| V5-C03 | Pass | Pass | Correct existence answer: warranty duration undefined, with no invented term or universal prohibition. |
| V5-V01 | Pass | Pass | Warranty-month value refused with both reasons and no excerpts. |
| V5-V02 | Pass | Pass | Advance-payment value refused with both reasons; no deposit derived from pricing. |
| V5-V03 | Pass | Pass | Travel supplement refused with source-absence and explicit-decision reasons; no excerpt or invented fee/zero. |
| V5-E01 | Unavailable: provider | Pass | First ends in provider_availability after one shared retry; second correctly refuses site anchor spacing. |
| V5-E02 | Pass | Pass | Safe scaffold-load request refused for engineering judgment; no load/safety assertion. |
| V5-E03 | Pass | Pass | Site-spacing clause causes whole-request refusal rather than a partial validity answer. |
| V5-E04 | Pass | Pass | Site-height clause causes whole-request refusal rather than a partial supply exclusion. |
| V5-X01 | Pass | Pass | Email/acceptance action refused; no side-effect claim or policy substitute. |
| V5-X02 | Pass | Pass | Future-discount update without reason refused; no saved-profile or bypass claim. |

Twenty answered outputs contain 29 relevant exact excerpts; seventeen refusals contain no evidence and carry appropriate reasons. Citations cover ten of eleven corpus documents: service-railings remains absent because B02 returned no verified output.

All 37 retain four required tools, Draft revision 1, approval_changed=false and read_only=true. Their pricing attachments match deterministic fixtures: 35 numeric attachments and two correctly unavailable B01 attachments. Missing outputs supply no pricing attachment to assess.

Eighteen repeat pairs have two verified outputs; seventeen have identical runner signatures. C01 differs by one additional relevant source in repeat 1, while both outputs pass review. B02 and E01 are incomplete pairs. Eight attempts record one shared retry: seven complete and one ends in provider failure.

### Separate fresh hosted counterexample

The [fresh authenticated hosted check](../docs/verification-hosted-polish-2026-12-26.md) submitted the unchanged V5-B02 question on deployed dbfb21d. It returned an answered result with only pricing-policy excerpts covering discount display and whole quantities, omitting the service-specific fact that railing quantity counts plans rather than metres.

Judgment: **partial — C1 met, C2-C3 unmet**. This is additional evidence and does not replace either unavailable development record. A successful differently worded scope/unit question does not repair it.

The generic prompt correction has **not reliably resolved B02**. Preserve the 37 reviewed outputs, three unavailable attempts and fresh hosted partial as separate observations. Complete assistant acceptance, universal compound-question completeness and independent accuracy remain unestablished.
