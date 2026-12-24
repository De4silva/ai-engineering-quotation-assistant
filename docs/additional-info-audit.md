# Additional Info audit — 2026-12-22

> Current checkpoint — 2026-12-24: hosted two-role approval and actual two-page approved-PDF visual review passed at **4463.35 ILS**; [PDF evidence](verification-hosted-pdf-2026-12-24.md). Policy `source-bound-v4` passed **151** cloud tests without skips; the separately recorded defined development regression matched **12/12** final-output checks and **6/6** repeated signatures. Old provider results and the first mixed-question failure remain preserved; [latest source, evaluation and release evidence](assistant-stability-closure.md). No universal accuracy claim. Drive continuity remains deferred.

## Sources and interpretation

Reviewed the owner-supplied **Additional Info.pdf** (all pages), together with **Final Project: AI Business Assistant**. The supplemental file describes integration feasibility and operational constraints; it is not a requirement to implement every platform or to use langchain-mcp-adapters.

The original assignment permits replacement of its messaging/calendar examples and requires at least one external API **or** MCP tool plus one end-to-end external integration. This project uses an external Gemini embedding API inside the agent's retrieval tool and an explicit approved-PDF Drive API integration. It does not claim to implement MCP. The owner has clarified that scenario suitability is assessed in grading without an advance instructor-approval gate; no instructor endorsement is implied.

## Supplemental topics mapped to this project

| Supplemental topic | Applicability | Implementation or decision |
| --- | --- | --- |
| Telegram / Discord recommendation | Alternative integrations, not additional mandatory deliverables | Not implemented. Adding messaging would expand scope without solving the chosen pricing problem. |
| Slack workspace installation and history limits | Only if Slack is selected | Not selected; no workspace installation or permissions are needed. |
| Gmail quotas, MIME parsing, attachments and thread headers | Only if reading/sending email is selected | Not implemented. The system produces PDF bytes and uploads through the Drive API, not Gmail MIME/Base64 attachments. |
| Google OAuth credentials and consent | Applies to chosen Drive integration | Owner consent, server-only client ID/secret/refresh credential, per-file scope and private configuration; helper uses state/PKCE and exact callback. |
| Seven-day Testing refresh expiry | Applies to External + Testing OAuth used for Drive, not only Gmail | Explicit release gate and renewal instructions below. Existing token presence is not proof of validity. |
| WhatsApp official/unofficial routes, paid templates and account restrictions | Alternative integration only | Neither route is implemented; no phone number, Meta business account, card, template approval or WhatsApp session bridge is required. |
| Facebook / LinkedIn access restrictions | Alternative integrations only | Not selected; no private messaging, scraping or unofficial session integrations are added. |
| langchain-mcp-adapters | Optional implementation route | Current LangChain tools use direct APIs. No missing adapter requirement exists in the original assignment. |

## Corrections to assumptions in the supplemental file

The supplemental file is explanatory guidance, not a live provider specification. Its WhatsApp sections mix conversation and delivered-message allowances; do not use its numerical prices or allowances as a current billing guarantee. This audit does not validate every non-selected platform's current rates.

Telegram is not unlimited: official guidance documents per-chat/group/broadcast rate limits. This does not change the selected project scope.

Google scopes have distinct verification categories. The chosen drive.file scope is non-sensitive and per-file; it is not the same as restricted Gmail access or whole-Drive access. Do not infer a mandatory restricted-scope security assessment for this app from the Gmail discussion.

## OAuth lifetime and independent grading

External OAuth applications in **Testing** receive refresh credentials that expire after **seven days**, except for identity-only scopes. drive.file is not an identity-only exception. Automatic access-token refresh does not extend an expired refresh credential.

The first recorded consent was 2026-12-21. Renewed consent was recorded on 2026-12-23 at 16:27:39 UTC; its approximate seven-day Testing boundary is 2026-12-30 at 16:27 UTC (18:27 Israel time), subject to earlier revocation, rotation or failure. Historical new-upload/reuse evidence does not promise validity until that boundary. The grading date remains unknown, and the owner has explicitly deferred continuing Drive authorization while awaiting the review window.

When Drive continuity is resumed:

1. Confirm the grading access window and choose an explicit OAuth lifecycle plan. Testing-mode renewal only covers a bounded window; changing publishing status or permissions is not silently performed.
2. Use owner-operated consent/credential flows if renewal is required, keep credentials private and restart only the affected cloud runtime. Database connectivity and Gemini renewal already passed their dated recovery checks; repeat them only if their configuration changes or a new failure requires it.
3. Verify a **new** approved quotation upload. Reusing a completed artifact can return the database journal without contacting Google, so reuse alone does not prove current OAuth validity.
4. Verify same-file reuse and one completion event after the new upload. Preserve file privacy; the instructor can review the ordinary approved PDF without Drive viewer access.
5. Deliver the application passwords through a private course channel. No instructor Google Cloud, database or student Drive-account credentials are required.

Changing the OAuth audience to Production, broadening scope or publishing files is not part of this documentation correction. Production status would still require policy compliance and fresh verification; it is not an assertion of permanent token validity.

## Current release status — 2026-12-24

Hosted administration submission, engineer approval and approved-PDF generation passed for revision 3 of **DEMO — Business review 2026-12-24**, total **4463.35 ILS**; [business evidence](verification-business-review-2026-12-24.md). The owner supplied that actual hosted PDF. Both pages were rendered and visually inspected: Hebrew RTL, table layout, quantities/units and unclipped content passed, with subtotal 3782.50 ILS, VAT 680.85 ILS and total 4463.35 ILS; [PDF evidence](verification-hosted-pdf-2026-12-24.md). Earlier owner confirmation and separate renderer fixtures remain distinct historical evidence.

The previous source-bound-v2 source commit `5cf10f7e9e1aaaf440ba6daae663a6f4d0b5b126` was deployed to Render. That checkpoint passed **139 tests without skips**, Compose workflow/PDF/vector/restart and browser/mobile acceptance, plus **24/24** defined development status/reason/source-subset/pricing checks and **12/12** repeated signatures. These results remain historical. Source-bound-v4 subsequently passed **151** cloud tests without skips, including Compose and browser/mobile acceptance; latest separately recorded provider results and release identity are in the stability closure. These are tuned development results with explicit limits, not independent semantic accuracy or a guarantee of future provider availability; [exact release and evaluation evidence](assistant-stability-closure.md).

Database recovery, Gemini renewal and a renewed real Drive upload/reuse passed on 2026-12-23; [recovery evidence](verification-recovery-2026-12-23.md) and [post-renewal evidence](verification-renewed-drive-2026-12-23.md). The earlier password/IPv6 failures are historical, and token presence or an old reused artifact is not proof of current authorization. Drive continuity is now explicitly deferred; no new OAuth action is requested or claimed. Student recording/playback, private handoff and confirmation of the grading window remain separate operational steps.

## Primary provider references checked 2026-12-22

- [Google OAuth refresh-token expiration](https://developers.google.com/identity/protocols/oauth2)
- [Google Drive scope classification](https://developers.google.com/workspace/drive/api/guides/api-specific-auth)
- [Telegram rate limits](https://core.telegram.org/bots/faq)
- [Supabase password rotation / pooler cache](https://supabase.com/kb/troubleshooting/supavisor-error-password-authentication-failed-after-password-rotation)

Original PDF files remain the owner's source attachments. This document records the mapping without republishing those files or treating supplemental sample language as an instruction to create external accounts.
