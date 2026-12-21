# Real Google Drive acceptance

Verified 2026-12-21 against application commit `0417a125582ba677f362eb2c7adb1e9b93ae43a9` in the existing private GitHub Codespace. This is a real Google/Supabase/application browser run, distinct from simulated-provider CI.

## Executed path

1. Owner created the Web OAuth client, enabled Drive API, configured testing users and entered credentials directly into Codespaces secrets. An incorrect Client ID was corrected; the original secret format was incompatible, so the owner created and stored a replacement. No credential value belongs in this record.
2. Codespace was stopped/restarted. Safe presence/format checks confirmed the intended Client ID and current secret without displaying secret values.
3. Owner completed Google consent for the sole `drive.file` scope. The helper reported authorization saved to `.env.drive`. File permissions were verified as 0600 and `git check-ignore .env.drive` succeeded. No callback code or token is intentionally recorded here.
4. FastAPI started with `uvicorn app.main:app --host 0.0.0.0 --port 8080 --env-file .env.drive`. The setup port 8096 was private; no Drive sharing permissions were changed.
5. Owner signed into the real administration account. Legacy synthetic quotation `d095b130-93d7-4dfe-a4fd-794dafa6b722` revision 2 had no document. A new draft and Hebrew educational template produced revision 4; administration submitted it for review.
6. Live LangChain assistance completed a scope/exclusions question with exact source excerpts and all four recorded checks: knowledge search, saved pricing, completeness and price calculation. This is one positive smoke, not a new semantic-quality score.
7. Owner signed into the real engineering account in a separate tab. The saved prices and Hebrew scope/exclusions/terms were inspected, and revision 4 was approved through the authenticated engineering UI.
8. Administration refreshed the quotation and exported its approved PDF. The UI returned an actual Drive link. A second export displayed **Open existing Drive PDF** and returned exactly the same file ID/link.
9. A read-only managed-database check scoped to this synthetic quote/revision found exactly one export row in complete status, exactly one exported_to_drive audit event, a matching persisted PDF SHA-256 and the same file ID as the UI. No managed data was modified by this check.
10. The Drive link opened under the intended owner account. The viewer displayed a one-page PDF, revision 4, correct Hebrew content and totals, and **private only to me** sharing. The file is `quotation-d095b130-93d7-4dfe-a4fd-794dafa6b722-v4.pdf`. Its private link is available from the application's export result; this repository does not publish account details or a credential-bearing URL.

## Exact financial check

| Service | Quantity | Customer quotation discount | Net line ILS |
| --- | --- | --- | --- |
| SCF-001 | 2 | 5% | 1900.00 |
| SAF-001 | 1 | 8% | 736.00 |
| CON-001 | 1.5 | 13% | 522.00 |

Subtotal **3158.00**, snapshotted demo VAT **568.44**, total **3726.44 ILS**. The customer PDF shows discounted unit prices 950.00, 736.00 and 348.00, quantities, line totals, Hebrew scope, exclusions and educational terms. Internal base prices/discount percentages are not shown in the customer PDF.

## Limits and next checks

- Repeated live requests returned the same link; the read-only managed-database check confirmed one completed export and one audit event. Ambiguous-upload reconciliation remains verified by disposable-database/provider-simulation tests rather than a live failure injection.
- No live network-failure injection, shared-drive setup, token-expiry recovery or production load test was performed.
- Browser access tokens are in memory. Keep the cloud app running for the demo; reload/expiry requires user sign-in. The private OAuth file is Codespace-specific and must not be copied into Git or logs.
- The owner still needs final acceptance of document wording/appearance and presentation rehearsal. Independent semantic review of the frozen 42 cases remains pending; do not relabel status agreement as full answer accuracy.
