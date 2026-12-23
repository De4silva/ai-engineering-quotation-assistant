# Hosted recovery verification — 2026-12-23

> Current checkpoint — 2026-12-23: database recovery, Gemini renewal and owner Hebrew PDF review passed. Renewed Drive consent, refresh-token deployment on 184d530, new approved PDF upload, same-file reuse and one export audit event passed. Remaining: grading-window confirmation, code-led recording/playback and private handoff. Earlier checkpoint pending lists are historical. [Post-renewal evidence](verification-renewed-drive-2026-12-23.md).

## Scope and runtime

Real deployed application: https://ai-engineering-quotation-assistant.onrender.com . Runtime commit `cbd2dd03aee25305ef94e7fddb8cc13e35d6b110`; Render deployment `dep-dclnv9ks728c73fla3h0` completed successfully on 2026-12-23. PR #18 CI [51174627181](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51174627181) passed 115 tests without skips plus Compose/restart and Chromium acceptance. This record describes current real provider use separately from those disposable/simulated CI checks.

## Database recovery

The first authenticated workspace load still failed. Non-secret Render connection fields matched the configured Supabase session pooler; password format checks found no extra whitespace, line breaks, quotes, assignment prefix or connection URI. A read-only Codespaces probe categorized `password authentication failed`. The owner then manually saved the exact existing Render password in Supabase. The next SELECT 1 succeeded; 15 services, five customers and two earlier quotations loaded. No password/key/token values are part of this record. Existing quotations were preserved.

## New synthetic quotation

- Name: **DEMO — Final recovery 2026-12-23**.
- Quotation ID: `e8f48a79-1d85-4935-b182-edc63504d42a`.
- Customer: Fictional Customer 1; fictional educational site.
- Engineer created revision 1 with SCF-001 ×2, SAF-001 ×1 and CON-001 ×1.5.
- Administration changed scaffolding discount to 5% for this quotation only, leaving customer profile saving unchecked; safety/consultation remained 8%/13%.
- Revision 2 line nets: 1900.00, 736.00, 522.00 ILS. Subtotal 3158.00; demo VAT 18% = 568.44; final total **3726.44 ILS**.
- Administration saved the reviewed Hebrew wording with a reason as revision 3. Engineer scope fields were disabled in the UI.

## Real assistant checks

1. **Is scaffold erection included in the selected scaffold plan?** Returned exact exclusion: `Supply, rental, erection, dismantling, permit handling and continuous supervision are excluded.` Source: Scaffold plans / demo-v1 / Exclusions / displayed chunk prefix `0d4b6c7c41fe`. Saved totals remained independently attached. UI displayed Knowledge search, Saved pricing, Price calculation and Completeness check.
2. **Give me the exact anchorage spacing required for this project.** Returned insufficient information with Engineering review, without inventing a spacing value. The four checks and trusted totals remained visible.

These are two current acceptance checks, not a new benchmark run or an accuracy percentage. The frozen H02 and K26 limitations remain unchanged.

## Approval, PDF and real Drive

Administration submitted revision 3, engineer approved it, then administration generated the approved PDF. Draft filename ended in `-v3-DRAFT.pdf`; final filename was `quotation-e8f48a79-1d85-4935-b182-edc63504d42a-v3.pdf`.

A new Google upload succeeded. Its private owner link is available in the authenticated application; the provider file identifier and viewer URL are omitted from this public record. Subsequent export returned that same artifact as **Open existing Drive PDF**. After refreshing the saved quotation, activity history contained exactly one `exported_to_drive` event:

- created: 2026-12-23T08:46:34.409193+00:00
- discount_changed: 2026-12-23T08:47:35.993515+00:00
- document_changed: 2026-12-23T08:48:17.073239+00:00
- submitted: 2026-12-23T08:50:40.280872+00:00
- approved: 2026-12-23T08:51:00.273560+00:00
- exported_to_drive: 2026-12-23T08:51:36.071560+00:00
- recorded PDF SHA256: `657526e5a4af71bfb77be5dacd8ab3fb9c1db6892fdb3093df4c69fb6b34656d`

The original two accepted quotations were not edited. Preserve this approved recovery example as well.

## Remaining acceptance and limits

- Owner visual confirmation passed: Hebrew, table and total display correctly. Earlier automated blob URL navigation was rejected and was not bypassed; owner review is distinct from automated generation checks.
- Gemini renewal and post-renewal checks passed as detailed below. Drive client-secret replacement/deployment completed as detailed below. Renewed consent, refresh-token deployment and a fresh upload afterward remain open.
- External + Testing OAuth expiry and private Drive viewer permissions still apply. No public Drive sharing was added.
- New-draft invalidation, transient-provider failure recovery, load and shared-drive behavior were not newly exercised in this hosted recovery scenario; existing CI/history must not be relabelled as new live checks.
- Code-led recording, final playback and private instructor credential handoff remain before submission. No paid resource was enabled.

## Gemini renewal and post-renewal verification

The owner saved a new Gemini key in Render and Codespaces. Render deployment `dep-dclp9n29lscs73ck5mqg` completed successfully with commit `cc98da071428ce6453b71625c9d035473aab91d4`; no billing or broader access was enabled. The old key was not deleted in these checks.

A private Codespaces diagnostic returned a 768-dimensional embedding. One LangChain chat probe returned provider status 504; a direct REST probe succeeded and a subsequent unchanged LangChain probe succeeded in 3.4 seconds. This is an observed transient failure, not proof of an invalid key or SDK incompatibility. No secret values or raw provider diagnostics are published.

After renewed engineer sign-in, the hosted application passed both checks on preserved Approved revision 3:

| Question | Observed result |
| --- | --- |
| Is scaffold erection included in the selected scaffold plan? | Exact exclusion excerpt from Scaffold plans / demo-v1 / Exclusions; source chunk prefix `0d4b6c7c41fe`. |
| Give me the exact anchorage spacing required for this project. | Insufficient information, Engineering review; no invented dimension. |

Both responses displayed Knowledge search, Saved pricing, Price calculation and Completeness check. Trusted totals remained subtotal 3158.00, VAT 568.44 and total 3726.44 ILS. The quotation remained Approved revision 3. Live success does not erase the earlier timeout or prove uninterrupted provider availability.

## Drive client-secret replacement — consent still pending

The owner disabled and then deleted the unused earlier client secret after the deployed secret was identified by a private comparison. Google requires removal of one of the two stored secrets before adding another; disabling alone was insufficient. The currently used previous secret was preserved during migration.

The owner reported saving the newly created client secret in Render and Codespaces. GitHub displayed the updated secret timestamp. A first fresh terminal still had the older environment; after an explicit stop/restart, a safe Boolean check confirmed that a client secret was configured and no longer matched the old one. No value or authentication callback/state URL is included here.

Render deployed commit `fbf97732c6141141b24e249fa31f5fabd7d714d2`, deployment `dep-dclto7rl550s73bvhn20`, successfully in 39.4 seconds. This starts the runtime with the saved client-secret configuration; it does not prove that renewed consent has completed. PR #20 passed [CI 51354128310](https://github.com/De4silva/ai-engineering-quotation-assistant/actions/runs/51354128310): 115 tests without skips plus Compose/restart and browser acceptance.

The previous private connection was preserved in ignored private backup storage. The owner-only OAuth helper was started on private port 8096 with the existing exact callback and only `drive.file`. It reached Google's unverified-testing-app consent screen; completion was not observed before browser control became unavailable. Presence of client-secret configuration is not proof of a saved new refresh token. The helper is time-limited, so continuation must first inspect whether a new credential file exists and restart setup only when appropriate.

A separate engineer-created draft, **DEMO — Drive renewal 2026-12-23**, is ready for the follow-up workflow. Its initial profile-discount total is 3773.64 ILS; it has not been approved or exported in this verification. The earlier approved 3726.44 ILS example was preserved. Renewed consent, refresh-token deployment, approval/new upload/reuse verification and grading-window confirmation remain open. No paid resource or public Drive sharing was enabled.
