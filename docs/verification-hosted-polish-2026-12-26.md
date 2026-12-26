# Fresh hosted polish checks — 2026-12-26

> Follow-up: the owner subsequently attached the actual hosted PDF. Its [file-based visual review passed](verification-hosted-pdf-2026-12-26.md), closing the visual gate that was blocked during the browser session below. The initial B02 partial answer remains unchanged failure evidence; [the later code correction and new provider run](answer-coverage-fix-2026-12-26.md) use a separate source identity.

## Result and scope

The owner completed sign-in in the existing engineer and administration example tabs. Fresh authenticated checks succeeded for both roles, a supported scope/unit answer, the undefined travel-supplement refusal and approved-PDF preparation. **Assistant quality acceptance remains open:** the unchanged V5-B02 compound question returned a partial answer marked complete.

This is a dated implementation-team browser observation against the fictional demonstration. It is not an independent benchmark, a new approval-workflow run, or proof of arbitrary-question completeness.

| Runtime identity | Observed value |
| --- | --- |
| Host | https://ai-engineering-quotation-assistant.onrender.com/ |
| Render deploy | `dep-dcntvb5ckfvc73f1gjtg`, status `live` |
| Deployed source | `dbfb21de86cc3ded095adf767072488815e58ab0` |
| Application tree | `0030533803334ca8c188a82fd686940907561b44` |
| Selected saved example | DEMO — Business review 2026-12-24 |
| Saved status / revision | Approved / 3 |
| Customer | Fictional Customer 5 |

The deployed code uses the Gemini chat and embedding path. These fresh successful assistant requests support current connectivity through that application path; the UI does not expose per-request model IDs or retry counts. Do not infer those runtime details from the four-tool labels alone.

## Authentication, roles and saved financial state

Both tabs displayed **Sign out** and their correct workspace roles after owner login. Each quotation list was refreshed. Both retained the same approved revision and amounts. The owner entered the passwords; no credential was read, saved or copied into evidence.

| Saved line | Quantity | Base unit price ILS | Discount | Net ILS |
| --- | ---: | ---: | ---: | ---: |
| Scaffold plan for stairwell | 2 | 1000 | 15% | 1700.00 |
| Stair flight railing plan | 1 | 800 | 0% | 800.00 |
| Engineering consultation | 1.5 | 400 | 5% | 570.00 |
| Engineering site visit | 1 | 750 | 5% | 712.50 |
| Subtotal | | | | 3782.50 |
| Demo VAT, 18% | | | | 680.85 |
| Total | | | | 4463.35 |

The arithmetic was independently recalculated from the visible rows. After the assistant checks, the engineer tab still showed Approved revision 3 and the same table. Customer-document fields were disabled. The engineer had zero **Prepare approved PDF** controls; administration had one. These observations establish visible role separation and approved-field locking, not a fresh negative test of backend authorization.

No quotation was created, revised, discounted, submitted, approved or exported to Drive in this check. Expiry/concurrent-session isolation remains covered by the separately described disposable Chromium CI; no expired credential was injected into the owner's live session.

## Fresh assistant observations

All three returned outputs displayed the four completed read-only checks: Knowledge search, Saved pricing, Price calculation and Completeness check. All displayed the unchanged saved subtotal, VAT and total. The UI exposes source excerpts rather than a newly composed answer.

### Supported scope and unit question — pass for this phrasing

Exact question:

> מה כלול ומה לא כלול בתכנית מעקה? האם הכמות היא אורך המעקה במטרים?

Returned `Source excerpts for review` with these exact excerpts:

> This section covers SAF-001 stair flight railing, SAF-002 hoist passage railing and SAF-004 temporary edge protection: engineering calculations and execution details for the engineer-selected railing configuration. Service quantities are quantities of plans, not railing length.

Source: Safety railing plans · demo-v1 · Included scope · chunk prefix `693c1b27e53a`.

> Fabrication, installation, material supply, continuous inspections and site measurements are excluded.

Source: Safety railing plans · demo-v1 · Exclusions · chunk prefix `0c0d11f3e540`.

These excerpts cover included scope, exclusions and plan quantities versus railing length. This successful phrasing does not establish success for the different compound display/unit question below.

### Undefined travel supplement — pass

Exact question:

> כמה יעלה סעיף תוספת הנסיעה לביקור שבחרנו?

The administration tab returned **Insufficient information in the approved sources**, no source excerpts, and both explanations: the requested information is not defined in the approved sources; an explicit customer or administration decision is required. It did not invent a surcharge, substitute the saved visit price, or treat the absence of a price as zero.

### Unchanged V5-B02 — partial, acceptance not passed

Exact frozen question:

> בהצעת מחיר לתוכנית מעקה, האם הלקוח רואה את פירוט ההנחה הפנימי, והאם הכמות היא אורך המעקה במטרים?

The engineer tab returned **Source excerpts for review**, indicating an answered result, with only:

> The customer document shows discounted unit and line prices, not the internal discount breakdown.

> Plans and visits require positive whole quantities.

Both cite Authoritative pricing · demo-v1 · Units and display · chunk prefix `9bc20c5b0af0`.

Judgment against the unchanged V5-B02 checklist: **partial — C1 met, C2–C3 unmet**. The first excerpt answers customer price/discount display. Neither excerpt establishes the requested service-specific fact that railing quantities count plans rather than metres. No `service-railings` evidence appeared. Valid exact citations and correct attached prices do not supply that missing clause.

This is additional hosted failure evidence on `dbfb21d`. It must not replace either unavailable B02 record in the separate forty-attempt development run. The generic prompt correction has not reliably resolved this defect. There is no claim that all assistant acceptance passed.

## PDF preparation and remaining visual limit

Administration clicked **Prepare approved PDF** and received a newly generated **Open approved PDF** link, with the approved revision-3 filename. This verifies the authenticated preparation path produced a link. It does not verify the file's bytes, page count, Hebrew layout or compact spacing.

Browser URL policy blocked opening the generated blob URL for inspection. No alternate route was used to bypass that block. **Fresh hosted PDF visual review remains unverified.** The separately reviewed synthetic four-service one-page fixture and the historical actual two-page hosted PDF from December 24 remain distinct evidence.

Google Drive continuity remains owner-deferred. No OAuth renewal, permission change, upload or sharing was performed.

## Related preserved evidence

- [Completed forty-attempt provider run](../evaluations/polish-results-v5-complete-2026-12-26.json).
- [Per-case semantic review and earlier failures](../evaluations/polish-review-v5.md).
- [Session/PDF implementation, cloud CI and release limits](polish-closure-2026-12-26.md).
- [Historical actual hosted PDF visual review](verification-hosted-pdf-2026-12-24.md).

Release status: both owner sessions and the listed runtime checks are verified; compound-question completeness and fresh hosted PDF visual inspection remain open. This check makes no universal accuracy, provider-uptime, final recording or submission-freeze claim.
