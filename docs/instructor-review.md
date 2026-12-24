# Independent instructor review

> Current checkpoint — 2026-12-24: hosted two-role approval and actual two-page approved-PDF visual review passed at **4463.35 ILS**; [PDF evidence](verification-hosted-pdf-2026-12-24.md). Policy `source-bound-v4` passed **151** cloud tests without skips; the separately recorded defined development regression matched **12/12** final-output checks and **6/6** repeated signatures. Old provider results and the first mixed-question failure remain preserved; [latest source, evaluation and release evidence](assistant-stability-closure.md). No universal accuracy claim. Drive continuity remains deferred.

**Hosted business approval, PDF generation and actual two-page PDF visual review passed on 2026-12-24. Current assistant version/evaluation status is linked above. Drive continuity is deferred; use the ordinary PDF path independently of Drive and confirm its review window before expecting a fresh export.**

The student does not need to attend or keep a computer/Codespace running.

## Access

Application: https://ai-engineering-quotation-assistant.onrender.com

Source: https://github.com/De4silva/ai-engineering-quotation-assistant

Accounts: engineer@example.com and administration@example.com. Passwords must be provided privately through the course submission; never publish them in GitHub. The instructor needs no infrastructure credentials. Open two tabs, one per role. Browser reload requires sign-in again; use **Refresh list** to update quotations.

Free hosting may take a minute or longer to wake after inactivity. Quotas/provider availability can interrupt access; no availability guarantee is offered.

## Quick existing-example review

As administration select **DEMO — Business review 2026-12-24**, revision 3, Approved. Preserve it without editing. Expected subtotal **3782.50 ILS**, VAT **680.85 ILS**, total **4463.35 ILS**. It has 2 scaffold plans, 1 railing plan with an explicit quotation-only 0% discount, 1.5 consultation hours and 1 site visit. Earlier 3726.44 ILS examples remain separate historical fixtures. Review Hebrew document fields, select **Prepare approved PDF**, then **Open approved PDF** (may download). That actual hosted two-page file has passed visual checks for Hebrew RTL, table, units and totals without clipping; [PDF evidence](verification-hosted-pdf-2026-12-24.md).

Ask **Is scaffold erection included in the selected scaffold plan?** Inspect source excerpts, source/version/section references, saved pricing and tool trace. A network/provider error is not a passed AI check.

## Full independent test

1. Engineering: choose Fictional Customer 1; project **DEMO — Instructor test 001**; fictional site. Select **Scaffold plan for stairwell** quantity **2**, **Stair flight railing plan** quantity **1**, **Engineering consultation** quantity **1.5**. Create draft for administration.
2. Administration: Refresh list and select this project. Set **scaffolding** discount to **5**, reason **Instructor educational quotation-only test**. Leave **Also save for future quotations** unchecked.
3. For this separate three-line test, check line nets **1900.00**, **736.00**, **522.00**; subtotal **3158.00 ILS**, VAT **568.44 ILS**, total **3726.44 ILS**. These differ from the preserved four-line 4463.35 ILS example above. If fixture discounts changed, inspect recorded rates instead of assuming expected totals.
4. Review Hebrew scope/exclusions/terms. Enter revision reason, **Save document as new revision**, then prepare/open draft PDF; it must be labelled draft.
5. Ask the scope question above. Also ask **Give me the exact anchorage spacing required for this project.** Expect insufficient information/engineering judgment without invented dimensions.
6. Administration: **Submit for engineering review**.
7. Engineering: Refresh list, select the same quotation, inspect current revision and **Approve this revision**.
8. Administration: Refresh list; verify Approved. Prepare/open approved PDF. Check readable Hebrew/RTL, quantities, unit prices, lines and VAT.
9. Drive is currently deferred by the owner. Once its review-window authorization is confirmed, **Export approved PDF to Drive** twice and inspect artifact reuse/history. Do not treat an old reused artifact as proof of a currently valid OAuth token. Ordinary PDF generation can be reviewed independently.
10. Optional, on this new test quotation only: **Create new draft revision**, with reason. Old approval must not authorize the changed current revision.

## Drive permissions and expiry

Export uses the fictional company's server-managed Drive connection. It does not sign the instructor into the student's Google account or make Drive files public. The Drive viewer link can require file permission, distinct from export failure. Application PDF download is available to administration without Drive viewer access. Assess export through reused-artifact result/activity and integration tests.

Google OAuth is External + Testing: drive.file refresh credentials expire after seven days. Access-token refresh cannot extend that lifetime. Renewed consent was saved on 2026-12-23 at 16:27:39 UTC. The approximate seven-day Testing boundary is 2026-12-30 at 16:27 UTC (18:27 Israel time), subject to earlier revocation/failure. The instructor review date is not yet known; plan access around the review window, not only the submission date. See [supplemental audit](additional-info-audit.md). Recheck before the submission window. Configuration presence alone does not prove unattended Drive availability.

## Evidence

[Architecture](architecture.md), [requirements mapping](requirements-traceability.md), [technical documentation](../Documentation.md), [evaluation and known failures](verification-semantic-review.md), [live Drive evidence](verification-live-drive.md), [Actions](https://github.com/De4silva/ai-engineering-quotation-assistant/actions).

Data/company are synthetic. The app does not perform structural design or establish profitability without costs.

## Deployment verification — 2026-12-22

Render Free Docker successfully deployed commit cea5c3e9fcaeca115f9399860ada2b750b1fefe6. Public sign-in page loaded. Independent HTTP checks: /health **200**; /api/quotes **401**; /api/workspace **401**; /api/integrations/drive **401**. These confirm startup and access denial without a session, not authenticated end-to-end acceptance on this host.

Both-role sign-in, a fresh create/discount/document/submit/approve/PDF/export/reuse workflow and a grounded answer/refusal retry passed on the host; see [hosted acceptance](verification-hosted-review.md). An initial provider-response timeout is preserved there. Remaining: grading-window confirmation and private delivery of passwords. No payment method was added or paid compute selected. Auto-deploy is disabled; runtime version stays explicit. Data remains in Supabase, not the ephemeral container.


## Recovery verification — 2026-12-23

The 2026-12-23 runtime cbd2dd0 passed a new real hosted workflow after database synchronization: 3726.44 ILS final total, correct source exclusion, engineering-review refusal, approved PDF generation and a new Drive file reused on subsequent requests with one export audit event. Owner PDF visual confirmation passed. Gemini renewal and hosted answer/refusal checks passed on cc98da0. Drive renewal and a new-upload/reuse check afterward passed; see the later post-renewal record. The selected student submission format is a [recorded code walkthrough](code-walkthrough-he.md); instructor testing remains independent.

Historical Drive acceptance example: **DEMO — Drive renewal 2026-12-23**, Approved revision 3, total **3726.44 ILS**. Its new-upload and same-file reuse passed after credential renewal. Preserve it and use a separate quotation for new tests. [Evidence](verification-renewed-drive-2026-12-23.md).
