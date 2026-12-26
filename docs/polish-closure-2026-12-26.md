# Session and PDF polish — 2026-12-26

## Checkpoint and evidence boundary

Current cloud-tested source: [`dbfb21de86cc3ded095adf767072488815e58ab0`](https://github.com/De4silva/ai-engineering-quotation-assistant/commit/dbfb21de86cc3ded095adf767072488815e58ab0). [Cloud CI 51968640516](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51968640516) passed **159 tests without skips**, JavaScript syntax, full Compose workflow/PDF/vector/restart checks and actual Chromium acceptance against disposable PostgreSQL and simulated providers. The new full provider run is still in progress; its outcomes are not implied by CI.

Historical component checkpoint: [`b88621bfd0e38d2e8079776b40ad656af33fc92b`](https://github.com/De4silva/ai-engineering-quotation-assistant/commit/b88621bfd0e38d2e8079776b40ad656af33fc92b), [CI 51966770047](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51966770047), passed **152 tests without skips**, Compose and actual Chromium, including the new session-recovery cases below. Later answer-policy/prompt corrections have their own source and evidence.

This checkpoint improves session re-entry and PDF spacing, and adds a broader development evaluation sample. Baseline and intermediate provider failures/results are preserved below. CI and synthetic PDF review do not establish a successful new Render deployment, fresh owner login or fresh Google Drive upload. Earlier hosted business and actual owner-PDF evidence remains separately dated in [assistant stability closure](assistant-stability-closure.md).

| Area | Recorded status at this checkpoint |
| --- | --- |
| Session re-entry and isolation | Implemented; disposable signed-session Chromium cases passed |
| Synthetic PDF layout | One-, four- and fifteen-service samples rendered and visually reviewed; exact results below |
| New development quality sample | Baseline and stopped intermediate run reviewed and preserved; current source's full forty-attempt run in progress |
| Deployment and fresh hosted acceptance | Manual deployment `dep-dcntvb5ckfvc73f1gjtg` succeeded and is Live; both refreshed role tabs await owner sign-in for fresh authenticated acceptance |
| Drive continuity | Explicitly owner-deferred; no consent, credential or upload action performed |

## Session expiry and same-account re-entry

The existing backend still verifies the signed account and role. The client reads `user_id` and `role` from `/api/session/me`; an entered email address is not proof of identity. No backend permission or authentication rule was relaxed.

An authenticated HTTP 401 now shows a clear sign-in message instead of silently dropping the working context. The client holds only a whitelisted UI snapshot in this tab's JavaScript memory:

| Context | Values eligible for recovery |
| --- | --- |
| Identity and selected view | Verified user ID and role, email for sign-in prefill, selected quotation ID/revision/status |
| Unsaved engineering request | Customer selection, project name/location, service checkboxes and quantities keyed by service code |
| Unsaved administration inputs | Discount group/rate/reason and the explicit future-profile checkbox |
| Unsaved Hebrew document | Issue date, validity days, included scope/exclusions keyed by service code, terms and revision reason; the unsaved-document guard is retained |
| Assistant input | The typed question for the selected quotation |

The snapshot contains no password, access/refresh token, failed request body, PDF bytes or authoritative financial calculation. Credentials are not written to localStorage, sessionStorage, cookies or a recovery file. The sign-in password field is cleared on successful sign-in and when the active session is cleared.

After sign-in, the server identity and role must match the snapshot. The client reloads the workspace, quotation list and selected quotation. Quote-specific inputs return only when quotation ID, revision and status still match and the same input fields remain editable. This status check matters because submission/approval can change status without incrementing the content revision. Prices and totals always come from the newly fetched server quotation.

A different account or role discards the old snapshot. A newer quotation revision/status, unavailable quotation or changed editable-field structure discards its stale inputs rather than applying them to unverified content. A new-request form without a selected quotation can return for the same verified account/role, using the current catalog's controls.

**No failed POST is replayed.** Re-entry does not automatically create, save, discount, submit, approve or export anything. The message asks the user to inspect saved quotations/status before repeating an action: a lost or unauthorized response is not proof that no server-side work occurred. Restored form values require a new explicit user action and ordinary backend validation.

The **Discard unsaved inputs** action clears pending recovery, or reloads the saved quotation after discarding restored edits. Explicit **Sign out** clears the context. A session generation changes on expiry, sign-out and a new login attempt; obsolete API responses and raw PDF responses cannot log out the new session or repopulate its quotation view. Generation checks also precede asynchronous identity/view updates.

### Executed session acceptance

`evaluations/browser_fixture.py` uses signed synthetic identities only, including a second administration identity and a changed-role identity. `evaluations/browser_acceptance.py` exercises:

- A 401 during document-save and create POSTs, with exactly one attempted POST and no automatic replay after login.
- Same verified identity, role, revision and status: unsaved Hebrew wording, discount controls, question, request/customer fields and quantities return; saved quotation/audit/totals remain unchanged.
- Restored unsaved document wording still blocks submission until explicitly saved.
- Different identity with the same role, and the same identity with a different signed role: previous inputs do not return.
- A legitimate concurrent revision and a same-revision status transition: stale inputs are discarded and fresh server state is displayed.
- Explicit sign-out and discard, including discard on the sign-in screen.
- A delayed old-session 401 after another account signs in, and delayed old-session PDF bytes: the new session/view is preserved.

The completed CI uses disposable storage and simulated authentication/Google/model providers; it is not a new real Supabase/Google login acceptance. The offline actual-JavaScript checks also exercised field-only capture, credential exclusion, identity/revision isolation, sign-out and obsolete-response handling.

### Limits retained intentionally

Recovery is confined to one open tab. Reloading/closing that tab loses its unsaved snapshot; tabs do not share recovery. This is not autosave, a persistent draft store, token refresh, a keep-alive process or a longer-lived login. Legacy/unverifiable form structures can require manual re-entry. The tests cover the stated cases, not every possible browser/network interleaving.

## Hebrew PDF spacing and synthetic layout review

`app/pdf_document.py` retains the existing 8/9/10/12/16-point font sizes, margins, approval checks, fixed document-date metadata, automatic page breaks and page footer. The change reduces paragraph leading from 5 to 4.5 mm, table padding from 2 to 1.5 mm and small section gaps. It does not shrink fonts or change the financial snapshot/content.

Reproduce the fictional samples with:

```sh
python -m evaluations.render_polish_pdf_samples --output-dir tmp/pdfs/polish
```

The generator uses in-memory fictional quotations and performs no database write, provider call or owner-data access.

| Synthetic approved case | Before → after pages | Subtotal ILS | VAT ILS | Total ILS | Review outcome |
| --- | --- | --- | --- | --- | --- |
| One service, revision 2 | 1 → 1 | 850.00 | 153.00 | 1003.00 | Single-page Hebrew/mixed-text layout retained |
| Four services, Business review fixture, revision 3 | 2 → 1 | 3782.50 | 680.85 | 4463.35 | The complete document fits one page with the same content and totals |
| All fifteen services with extended Hebrew scope/terms, revision 2 | 6 → 6 | 11508.50 | 2071.53 | 13580.03 | Six-page continuation remains readable with retained table/service content |

All eight resulting pages were rendered and visually inspected. The compact sample was cross-checked with Poppler and PyMuPDF. Source scope, exclusions, terms and service-code rows were retained; no clipping or overlap was observed. PDF text extraction found the expected totals. The local document suite passed eleven tests; the historical component cloud result is the 152-test no-skip run linked above. The current combined source subsequently passed the separate 159-test cloud run.

These are synthetic renderer fixtures, not freshly downloaded hosted customer files. The four-service fixture shares the known 4463.35 ILS business amounts, but this one-page result must not rewrite the historical evidence for the owner's actual two-page PDF reviewed on 2026-12-24. A new hosted PDF check belongs with the new release's acceptance record.

## Broader development quality baseline

[`polish-cases-v5.json`](../evaluations/polish-cases-v5.json) and its [protocol](../evaluations/polish-protocol-v5.md) add twenty new question strings: ten English and ten Hebrew. They cover supported business scope, multi-part questions, capability/responsibility controls, undefined commercial values, engineering quantities and actual action requests. The eleven answerable cases collectively reference all eleven approved synthetic documents within their applicable service scopes.

Two labelled repeats define **forty planned attempts**. This is an implementation-informed development sample, not a held-out or independent benchmark. Each run retains its exact source/application tree, dataset/corpus/model/prompt/policy identifiers. Source, question labels and raw results are not silently edited to turn a failure into a pass.

The runner checks completion, expected status, required reason subset, minimum source-document subset, deterministic pricing and repeat signatures. It does not determine semantic completeness or whether an excerpt answers every clause. Empty expected-source lists on refusal cases make the source-subset check vacuous; they are not citation-accuracy successes. Each returned answer/refusal must be reviewed against the per-case `semantic_checks`, with an identified reviewer and pass/partial/fail/unavailable rationale.

### Frozen baseline: source-bound-v4

The [baseline raw result](../evaluations/polish-results-v5-baseline-2026-12-26.json) evaluated source `112cc79835e3de1393535f30a470446a48ca54ad`, policy `source-bound-v4`, on all forty planned attempts. The [full implementation-team semantic review](../evaluations/polish-review-v5.md) inspected every record and frozen per-case checklist against the approved corpus. This is not independent external/human review or a general answer-accuracy estimate.

| Baseline observation | Count |
| --- | ---: |
| Planned / attempted | 40 / 40 |
| Verified returned outputs | 35 |
| Full semantic pass | 33 |
| Partial answer | 1: V5-B02 repeat 1 |
| Wrong answered/refusal classification | 1: V5-V03 repeat 1 |
| Provider unavailable | 4 |
| Response verification unavailable | 1: V5-B02 repeat 2 |

The B02 answer covered customer price display but omitted the requested railing-specific plans-versus-length unit distinction. Its second repetition returned no verified output. The V03 answer quoted the correct statement that travel supplements are unspecified, but incorrectly labelled a request for the missing price as `answered`, with no missing-information reasons. It did not invent a fee; the defect was its response contract and classification. V03's second repetition was provider-unavailable. All 35 returned pricing attachments matched deterministic fixtures, including the two correctly unavailable missing-discount attachments. Missing outputs have no financial attachment to assess and are not evidence of arithmetic errors.

### Targeted corrections with preserved history

Policy `source-bound-v5` adds a narrow travel-value/existence guard in `app/answer_policy.py`. It requires the exact canonical retrieved `service-visits` absence chunk, including matching ID/version/text. A recognized request for an undefined travel amount returns `insufficient_information`, no answer excerpts, and `not_in_sources` plus `customer_decision_required`; a recognized policy-existence question can cite the approved absence statement. A selected visit's price is not a travel supplement. Compound/action/unsupported phrasing stays on normal model/source validation. Original schema, required-tool and citation checks still apply; this lexical rule is not a general semantic classifier.

The later generic `SYSTEM_PROMPT` correction in `app/assistant.py` requires evidence for every requested clause and a service-specific definition for billable-unit questions. A whole-quantity pricing constraint cannot substitute for evidence that the service is counted in plans rather than length. If any requested clause lacks support, the current all-or-refusal contract requires insufficient information rather than a partial answer marked complete. This changes general evidence-selection guidance; it does not hardcode a B02 answer, alter pricing, or establish that the model will always comply.

### Stopped intermediate run: travel rule only

The [intermediate raw checkpoint](../evaluations/polish-results-v5-corrected-2026-12-26.json) evaluated source `18bc1c3bafbc56a1126db072df37b906f7f40e38`, with the travel rule and the original baseline prompt. Despite `corrected` in its filename, it is not a passing forty-attempt result. The operator explicitly stopped it to prepare the generic prompt correction; `finished = false` and `stopped_for_provider = false`. The complete [semantic review](../evaluations/polish-review-v5.md) retains every stored row.

| Intermediate observation | Count |
| --- | ---: |
| Planned attempts / stored records | 40 / 13 |
| Verified returned outputs | 12 |
| Full semantic pass / partial | 11 / 1 |
| Provider unavailable / verification unavailable | 1 / 0 |
| Complete repeat pairs | 0 |

B02 remained partial, still missing the railing-specific unit fact. **V03 was not reached**, so this run provides no live-response proof of the travel correction. It also provides no engineering/action-case or second-repeat evidence on that source. An interrupted in-flight request might not appear in the checkpoint; thirteen stored records are not an exact count of all potentially billed provider calls. All twelve returned pricing attachments remained correct.

### Current full run: pending outcomes

A new forty-attempt run on cloud-tested source `dbfb21de86cc3ded095adf767072488815e58ab0` includes the travel rule and generic complete-clause/service-unit prompt guidance. Its output target is `evaluations/polish-results-v5-complete-2026-12-26.json`. The run is in progress at this checkpoint; completed counts, raw failures, repeat signatures and the identified semantic review remain **pending recording**. No current-source model success rate, complete repeat consistency or universal accuracy is claimed. Previous baseline, intermediate and v1/v2/v4 evidence remains unchanged and separately attributed.

## Release follow-up and paused integration

Render Free deployed source `dbfb21de86cc3ded095adf767072488815e58ab0`, application tree `0030533803334ca8c188a82fd686940907561b44`, as `dep-dcntvb5ckfvc73f1gjtg`. The dashboard confirmed **Deploy succeeded|Live**, the exact source link and a **50.8-second** duration. No paid resource, environment secret or permission changed.

Both existing role-example tabs were refreshed for the new static client and showed the sign-in form. The corresponding fictional emails were prefilled and the owner was asked to sign in; fresh authenticated hosted acceptance remains pending. It must check a supported answer, refusal boundary, unchanged saved pricing and new PDF behavior. Historical hosted checks remain dated observations; deployment success is not a substitute for authenticated runtime acceptance. Session recovery under expiry/concurrent changes is already covered by disposable Chromium CI, rather than injecting expired credentials into the owner's live session.

Drive consent/lifetime continuity remains paused by the owner's instruction. No OAuth renewal, sharing, secret rotation or new export was performed for this polish. Ordinary approved-PDF download remains a separate application path. The original course requirements and deliverables remain mapped in the existing assignment audit; this polish adds evidence and usability, not new course obligations or a grade guarantee.
