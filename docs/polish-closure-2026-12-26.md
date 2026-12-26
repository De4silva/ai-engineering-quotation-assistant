# Session and PDF polish — 2026-12-26

> Current correction follow-up - 2026-12-26: source `2018dc7` passed **183 no-skip cloud tests**, Compose/restart and Chromium acceptance. The [separate correction report](answer-coverage-fix-2026-12-26.md) identifies clause retrieval, coverage review, the preserved forty-attempt E04 counterexample and the later engineering-boundary checks. The actual owner-supplied hosted PDF passed [one-page file-based visual review](verification-hosted-pdf-2026-12-26.md). Initial deployed-source observations below remain historical; this follow-up has not merged or deployed the candidate.

## Checkpoint and evidence boundary

Current cloud-tested source: [`dbfb21de86cc3ded095adf767072488815e58ab0`](https://github.com/De4silva/ai-engineering-quotation-assistant/commit/dbfb21de86cc3ded095adf767072488815e58ab0). [Cloud CI 51968640516](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51968640516) passed **159 tests without skips**, JavaScript syntax, full Compose workflow/PDF/vector/restart checks and actual Chromium acceptance against disposable PostgreSQL and simulated providers. The full provider run finished with 40 attempts, 37 verified outputs, two response-verification failures and one provider failure. All 37 returned outputs passed the separately recorded implementation-team semantic review. Fresh hosted B02 returned a partial answer, so assistant quality acceptance remains open; see the [complete review](../evaluations/polish-review-v5.md) and [hosted observations](verification-hosted-polish-2026-12-26.md).

Historical component checkpoint: [`b88621bfd0e38d2e8079776b40ad656af33fc92b`](https://github.com/De4silva/ai-engineering-quotation-assistant/commit/b88621bfd0e38d2e8079776b40ad656af33fc92b), [CI 51966770047](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51966770047), passed **152 tests without skips**, Compose and actual Chromium, including the new session-recovery cases below. Later answer-policy/prompt corrections have their own source and evidence.

This checkpoint improves session re-entry and PDF spacing, and adds a broader development evaluation sample. Baseline, intermediate and complete provider results are preserved below. The deployment and both owner sign-ins are now separately verified. CI and synthetic PDF review do not establish fresh hosted PDF visual quality or a new Google Drive upload. Earlier hosted business and actual owner-PDF evidence remains separately dated in [assistant stability closure](assistant-stability-closure.md).

| Area | Recorded status at this checkpoint |
| --- | --- |
| Session re-entry and isolation | Implemented; disposable signed-session Chromium cases passed |
| Synthetic PDF layout | One-, four- and fifteen-service samples rendered and visually reviewed; exact results below |
| New development quality sample | Full run: 40 attempted, 37 verified and semantically reviewed outputs; two verification failures and one provider failure. Fresh hosted B02 is partial; quality acceptance remains open |
| Deployment and fresh hosted acceptance | Deployment is Live; both roles signed in and refreshed the same Approved v3 / 4463.35 ILS. Supported scope/unit and travel refusal passed; exact B02 is partial. Approved-PDF link generated; fresh visual inspection unverified |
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

### Complete full run and unresolved hosted defect

The [completed raw run](../evaluations/polish-results-v5-complete-2026-12-26.json) tested source `dbfb21de86cc3ded095adf767072488815e58ab0`, application tree `0030533803334ca8c188a82fd686940907561b44`, policy source-bound-v5 and the unchanged frozen dataset/corpus. It attempted all forty planned records and returned 37 verified outputs. B02 failed response verification in both repetitions; E01 repeat 1 ended in provider availability failure. No extra attempt replaces these records.

The [subsequent implementation-team semantic review](../evaluations/polish-review-v5.md) found all 37 returned outputs complete for their frozen checklists: 109 assessable checklist observations met, nine unavailable. Twenty answers contained 29 relevant exact excerpts; seventeen refusals had appropriate reasons and empty evidence. All 37 retained four tools, read-only Draft revision 1 and correct deterministic pricing attachments, including two correctly unavailable missing-discount attachments. This tuned development review is not independent validation.

Eighteen repeat pairs had two verified outputs; seventeen matched the runner signature. C01 differed by an additional relevant excerpt while both outputs passed semantic review. B02 and E01 have incomplete pairs. The full run therefore does not establish complete repetition consistency.

The [fresh hosted check](verification-hosted-polish-2026-12-26.md) returned a partial answered response for unchanged B02: customer discount display was covered, but railing plans-versus-metres evidence was missing. This is additional failure evidence on the same source. A differently phrased scope/unit question passed, and the undefined travel-supplement question correctly refused, but neither repairs B02. **The generic prompt change has not reliably resolved compound-question completeness; assistant quality acceptance remains open.** Previous baseline, intermediate and v1/v2/v4 artifacts remain unchanged.

## Release follow-up and paused integration

Render Free deployed source `dbfb21de86cc3ded095adf767072488815e58ab0`, application tree `0030533803334ca8c188a82fd686940907561b44`, as `dep-dcntvb5ckfvc73f1gjtg`. The dashboard confirmed **Deploy succeeded|Live**, the exact source link and a **50.8-second** duration. No paid resource, environment secret or permission changed.

The owner completed sign-in in both existing role-example tabs. Fresh observations confirmed engineer and administration roles, refreshed quotation lists, Approved revision 3 and unchanged 4463.35 ILS pricing, disabled approved-document fields and visible role-specific PDF controls. A supported scope/unit phrasing passed and undefined travel pricing correctly refused. The exact frozen B02 question returned a partial answer and prevents complete assistant acceptance. Administration generated a fresh approved-PDF link, but browser URL policy blocked opening its blob URL; fresh hosted bytes, page count and visual layout remain unverified. See [exact questions, excerpts and limits](verification-hosted-polish-2026-12-26.md).

No quotation was changed or approved in this check. Session recovery under expiry/concurrent changes remains covered by disposable Chromium CI; no expired credential was injected into the owner's live session. Historical actual hosted PDF and new synthetic layout results stay separately dated.

Drive consent/lifetime continuity remains paused by the owner's instruction. No OAuth renewal, sharing, secret rotation or new export was performed for this polish. Ordinary approved-PDF download remains a separate application path. The original course requirements and deliverables remain mapped in the existing assignment audit; this polish adds evidence and usability, not new course obligations or a grade guarantee.
