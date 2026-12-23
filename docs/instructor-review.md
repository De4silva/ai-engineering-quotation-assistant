# Independent instructor review

> Verification update 2026-12-23: database recovery, renewed Gemini live answer/refusal checks and owner Hebrew PDF review passed. Drive client-secret replacement was saved in both cloud environments and deployed on fbf9773; renewed Google consent, refresh-token deployment and a new-upload/reuse check remain pending. Recording, grading-window confirmation and private handoff remain. [Evidence](verification-recovery-2026-12-23.md).

**Current availability (2026-12-23): database recovery and fresh two-role/PDF/Drive checks passed. The new Gemini key passed hosted answer/refusal checks on cc98da0; the owner confirmed Hebrew PDF appearance/table/total. Complete Drive renewal/new-upload verification and confirm the grading window before final private account handoff.**

The student does not need to attend or keep a computer/Codespace running.

## Access

Application: https://ai-engineering-quotation-assistant.onrender.com

Source: https://github.com/De4silva/ai-engineering-quotation-assistant

Accounts: engineer@example.com and administration@example.com. Passwords must be provided privately through the course submission; never publish them in GitHub. The instructor needs no infrastructure credentials. Open two tabs, one per role. Browser reload requires sign-in again; use **Refresh list** to update quotations.

Free hosting may take a minute or longer to wake after inactivity. Quotas/provider availability can interrupt access; no availability guarantee is offered.

## Quick existing-example review

As administration select **DEMO — Final recovery 2026-12-23**, revision 3, Approved. Preserve this new example without editing it. Earlier **DEMO — Cloud acceptance 001**, revision 4, remains historical. Expected subtotal **3158.00 ILS**, VAT **568.44 ILS**, total **3726.44 ILS**. Review Hebrew document fields, select **Prepare approved PDF**, then **Open approved PDF** (may download).

Ask **Is scaffold erection included in the selected scaffold plan?** Inspect source excerpts, source/version/section references, saved pricing and tool trace. A network/provider error is not a passed AI check.

## Full independent test

1. Engineering: choose Fictional Customer 1; project **DEMO — Instructor test 001**; fictional site. Select **Scaffold plan for stairwell** quantity **2**, **Stair flight railing plan** quantity **1**, **Engineering consultation** quantity **1.5**. Create draft for administration.
2. Administration: Refresh list and select this project. Set **scaffolding** discount to **5**, reason **Instructor educational quotation-only test**. Leave **Also save for future quotations** unchecked.
3. Check line nets **1900.00**, **736.00**, **522.00** and totals above. If fixture discounts changed, inspect recorded rates instead of assuming expected totals.
4. Review Hebrew scope/exclusions/terms. Enter revision reason, **Save document as new revision**, then prepare/open draft PDF; it must be labelled draft.
5. Ask the scope question above. Also ask **Give me the exact anchorage spacing required for this project.** Expect insufficient information/engineering judgment without invented dimensions.
6. Administration: **Submit for engineering review**.
7. Engineering: Refresh list, select the same quotation, inspect current revision and **Approve this revision**.
8. Administration: Refresh list; verify Approved. Prepare/open approved PDF. Check readable Hebrew/RTL, quantities, unit prices, lines and VAT.
9. **Export approved PDF to Drive** twice. Successful repeat reuses the artifact. Inspect **Activity history** for the export event.
10. Optional, on this new test quotation only: **Create new draft revision**, with reason. Old approval must not authorize the changed current revision.

## Drive permissions and expiry

Export uses the fictional company's server-managed Drive connection. It does not sign the instructor into the student's Google account or make Drive files public. The Drive viewer link can require file permission, distinct from export failure. Application PDF download is available to administration without Drive viewer access. Assess export through reused-artifact result/activity and integration tests.

Google OAuth is External + Testing: drive.file refresh credentials expire after seven days. Access-token refresh cannot extend that lifetime. The original 2026-12-21 consent therefore needs a lifecycle decision for grading around or after 2026-12-28, and can fail earlier after revocation/rotation. See [supplemental audit](additional-info-audit.md). Recheck before the submission window. Configuration presence alone does not prove unattended Drive availability.

## Evidence

[Architecture](architecture.md), [requirements mapping](requirements-traceability.md), [technical documentation](../Documentation.md), [evaluation and known failures](verification-semantic-review.md), [live Drive evidence](verification-live-drive.md), [Actions](https://github.com/De4silva/ai-engineering-quotation-assistant/actions).

Data/company are synthetic. The app does not perform structural design or establish profitability without costs.

## Deployment verification — 2026-12-22

Render Free Docker successfully deployed commit cea5c3e9fcaeca115f9399860ada2b750b1fefe6. Public sign-in page loaded. Independent HTTP checks: /health **200**; /api/quotes **401**; /api/workspace **401**; /api/integrations/drive **401**. These confirm startup and access denial without a session, not authenticated end-to-end acceptance on this host.

Both-role sign-in, a fresh create/discount/document/submit/approve/PDF/export/reuse workflow and a grounded answer/refusal retry passed on the host; see [hosted acceptance](verification-hosted-review.md). An initial provider-response timeout is preserved there. Remaining: Drive renewal/new-upload verification, grading-window confirmation, and private delivery of passwords. No payment method was added or paid compute selected. Auto-deploy is disabled; runtime version stays explicit. Data remains in Supabase, not the ephemeral container.


## Recovery verification — 2026-12-23

Current runtime cbd2dd0 passed a new real hosted workflow after database synchronization: 3726.44 ILS final total, correct source exclusion, engineering-review refusal, approved PDF generation and a new Drive file reused on subsequent requests with one export audit event. Owner PDF visual confirmation passed. Gemini renewal and hosted answer/refusal checks passed on cc98da0. Drive renewal and a new-upload check afterward remain pending. The selected student submission format is a [recorded code walkthrough](code-walkthrough-he.md); instructor testing remains independent.
