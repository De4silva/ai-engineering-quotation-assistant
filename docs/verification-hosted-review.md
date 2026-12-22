# Hosted independent-review acceptance — 2026-12-22

## Runtime and scope

Application: https://ai-engineering-quotation-assistant.onrender.com

Render Free Docker runtime: cea5c3e9fcaeca115f9399860ada2b750b1fefe6. Auto-deploy is off. Subsequent documentation commits do not imply a runtime redeploy. Managed Supabase stores data; a student's computer or Codespace is not needed to serve the application.

## Observed checks

- Owner signed in through the hosted UI as administration and engineering in separate tabs. The assistant continued from each authenticated page without reading passwords or session tokens.
- Public sign-in page and /health returned normally; unauthenticated quotes/workspace/Drive status endpoints returned 401.
- Existing Cloud acceptance v4 remained unchanged. Its scope question returned the exact exclusion excerpt, source version/section and all four tool checks.
- Created **DEMO — Render acceptance 001**, quote **74e7cbdf-0807-42c8-beb7-e47896388e62**. Engineering selected SCF-001 x2, SAF-001 x1 and CON-001 x1.5.
- Administration changed scaffolding discount from the stored customer profile's 3% to 5% for this quotation only; save-to-profile remained unchecked. Revision 2 line nets: 1900.00 / 736.00 / 522.00. Subtotal 3158.00, VAT 568.44, total 3726.44 ILS.
- Saved Hebrew document revision 3 with a reason; submitted for engineering review. Engineering inspected the current revision and approved it.
- Administration generated the approved PDF and exported a new private Drive artifact. Repeating export returned **Open existing Drive PDF** and the same file identity.
- Refreshed activity history showed one exported_to_drive event for revision 3 at 2026-12-22T06:26:31.335173+00:00.
- PDF filename: quotation-74e7cbdf-0807-42c8-beb7-e47896388e62-v3.pdf. SHA256 recorded in UI audit: 39391b007e120388a886e9d1ed9ed9b09843a82cf9aa04e2f35a86fc5206b331.
- Opened the new PDF in the owner's Drive viewer. Observed Hebrew RTL, approved revision/date, readable table, quantities, discounted unit/line prices and expected totals. This is visual acceptance of this single synthetic document, not an exhaustive multilingual/PDF review.
- Retried the site-specific anchorage question on the new quotation. Returned **Insufficient information in the approved sources**, **Engineering review**, trusted totals and all four tool checks. No engineering dimension was invented and no quotation was changed.

## Failure preserved

The first hosted anchorage request returned **Assistant could not produce a verified response; no quotation was changed**. A cloud reproduction recorded exception classes AssistantError -> ReadTimeout -> ReadTimeout -> TimeoutError, without printing provider diagnostics. That reproduction supports a provider timeout diagnosis for the reproduction; it is not direct proof of the original host exception. A later hosted retry succeeded. This is an observed transient failure, not a 100% success claim or a hidden corrected evaluation result. No model, prompt, timeout or source corpus was changed to obtain the retry.

## Remaining release gates

- Rotate credentials exposed by a deployment-tool form snapshot, update both cloud configurations, renew Google consent if needed, and recheck integration afterward. No credential values belong in GitHub.
- Deliver both demo-account passwords privately through the course's submission channel. No owner infrastructure credentials are needed.
- Confirm exact submission cutoff and expected grading access window. Check free quotas and OAuth expiry for that window.
- Free hosting may wake slowly or be quota-suspended. OAuth Testing refresh credentials may expire. A public repository does not grant Drive viewer access.
- Live stale-approval negative cases were not repeated on this host; the automated workflow/Compose tests cover them.
- Independent semantic review remains separate from this implementation-assistant acceptance.
