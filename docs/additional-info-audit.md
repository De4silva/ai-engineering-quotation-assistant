# Additional Info audit — 2026-12-22

> Current checkpoint — 2026-12-23: database recovery, Gemini renewal and owner Hebrew PDF review passed. Renewed Drive consent, refresh-token deployment on 184d530, new approved PDF upload, same-file reuse and one export audit event passed. Remaining: grading-window confirmation, code-led recording/playback and private handoff. Earlier checkpoint pending lists are historical. [Post-renewal evidence](verification-renewed-drive-2026-12-23.md).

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

The first recorded owner consent was 2026-12-21. If that original Testing authorization is still in use, treat around 2026-12-28 as a risk boundary, not a promised valid-until date: revocation, rotation and policy can invalidate it earlier. The instructor's grading date is not yet confirmed.

Before submission:
1. Restore database connectivity after credential rotation.
2. Replace exposed credentials using owner-operated provider flows; update Render and Codespaces/private setup configuration without publishing values.
3. Renew owner Drive consent if needed and verify a **new** approved quotation upload. Reusing a previously completed artifact can return the database journal without contacting Google, so it does not prove current OAuth validity.
4. Confirm the grading access window. Testing-mode renewal shortly before submission only covers a bounded window. A longer independent grading window needs an explicit OAuth lifecycle decision; changing publishing status or permissions is not silently performed.
5. Verify new upload, repeat reuse and one completion event after renewal; preserve Drive file privacy and supply instructor application passwords through a private course channel.

Changing the OAuth audience to Production, broadening scope or publishing files is not part of this documentation correction. Production status would still require policy compliance and fresh verification; it is not an assertion of permanent token validity.

## Current release status — 2026-12-23

**Database recovery confirmed; final lifecycle and owner-review gates remain.** The owner synchronized the exact deployment password in Supabase. SELECT 1 and current real hosted role/workflow/grounded answer/refusal/PDF-generation/new Drive upload/reuse checks passed on 2026-12-23; [evidence](verification-recovery-2026-12-23.md). The earlier password failure and IPv6-unreachable diagnostic remain historical, not the current connection state. A new success with existing credentials does not mean key/token renewal is complete.

PR #15 documentation/evidence was merged after CI run 50990720337 passed. Render now runs tested commit cc98da071428ce6453b71625c9d035473aab91d4 with the renewed Gemini key. A successful deployment/health endpoint does not prove database readiness. Drive renewal/new-upload tests, code recording, private account handoff and exact grading/deadline dates remain open.

## Primary provider references checked 2026-12-22

- [Google OAuth refresh-token expiration](https://developers.google.com/identity/protocols/oauth2)
- [Google Drive scope classification](https://developers.google.com/workspace/drive/api/guides/api-specific-auth)
- [Telegram rate limits](https://core.telegram.org/bots/faq)
- [Supabase password rotation / pooler cache](https://supabase.com/kb/troubleshooting/supavisor-error-password-authentication-failed-after-password-rotation)

Original PDF files remain the owner's source attachments. This document records the mapping without republishing those files or treating supplemental sample language as an instruction to create external accounts.
