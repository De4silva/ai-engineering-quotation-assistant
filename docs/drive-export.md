# Approved PDF export to Google Drive

## Implementation

Administration explicitly exports the current approved quotation through `POST /api/quotes/{id}/export-drive` with an expected revision. The LLM has no export or mutation tool. Missing document content, pricing decisions, approval or a current revision blocks export.

The backend reserves a Drive-generated file ID and the exact rendered PDF bytes in a committed private PostgreSQL journal before upload. A separate transaction locks the current quotation while uploading and completing its export audit event. A failure leaves a pending reservation. Retrying the same revision reuses the file ID and bytes, checks an existing Drive artifact's metadata, size and checksum, and avoids duplicate POSTs when the upload already succeeded. A Drive 409 is reconciled against that same ID. Mismatching or trashed artifacts are never overwritten. Completion is recorded once; repeated completed requests return the saved artifact link without a new upload.

The quotation remains Approved. Export is an artifact journal entry, not customer delivery, a new content revision or a signature. Creating a new draft invalidates export of the old revision through this current-only endpoint. Completed exports are not automatically recreated after a user deletes them in Drive.

## Authorization still required

Code and simulated API/database tests can run without a Google account. A real upload is not verified until the owner connects an account. Existing ChatGPT Drive connector consent does not automatically authorize this standalone application.

Configure one company-owned OAuth connection in cloud secret storage:

- GOOGLE_DRIVE_CLIENT_ID
- GOOGLE_DRIVE_CLIENT_SECRET
- GOOGLE_DRIVE_REFRESH_TOKEN
- Optional GOOGLE_DRIVE_FOLDER_ID for a folder accessible to that app's authorized connection; otherwise PDFs are created in that account's Drive root.

Use a Google Cloud OAuth client and an owner consent flow requesting `https://www.googleapis.com/auth/drive.file` with offline access. Enable the Drive API and register the exact authorization redirect used by that flow. Keep all tokens and client secrets out of Git, chat and logs. The runtime refreshes access tokens directly with Google over HTTPS; there is no token-entry form in the application. Google OAuth setup/consent is a remaining owner action, not an implemented automatic account-connection wizard.

The per-file scope supports files created by or explicitly opened/shared with the app. Supplying an arbitrary folder ID does not grant the app access to it. Do not broaden access to the whole Drive merely to work around folder permissions. Testing-mode consent may expire according to Google policy; handle reauthorization when required. No billing setup is required by this code.

After secrets are configured, restart the cloud runtime, initialize additive schema (`python -m app.database --init-demo`) and sign in as administration. Open an approved revision with reviewed document content; the Drive export button becomes available. Export twice and verify one file, one export audit event, matching Hebrew PDF and a working link. Repeat after a simulated interrupted request to exercise reconciliation. No artifact is sent to a customer or made public by this feature.

## Executed verification and limits

Unit tests simulate real HTTP request/response shapes for multipart upload, generated IDs, existing files, conflicts, invalid credentials, rate limiting, timeouts and metadata mismatch. Disposable PostgreSQL tests verify persisted bytes/ID after failure, retry without duplicate reservations/audit, completed reuse and stale revision rejection. CI run 50582096079 passed all 107 tests without skips, including the persisted retry test and the signed-session HTTP-to-PDF/export flow, plus the full Compose/restart smoke. A mocked Google response is not a real Google integration acceptance result.

External requests have a 15-second timeout and no automatic upload retries. The small-demo implementation holds a quotation lock during bounded network calls; concurrent edits can receive a busy/unavailable response. The export journal retains PDF bytes and needs a retention policy before real business use. Connection replacement, shared-drive-specific behavior, real provider consent and live upload remain acceptance items. The server never changes Drive sharing permissions.

Primary API references: [uploads and pre-generated IDs](https://developers.google.com/workspace/drive/api/guides/manage-uploads), [Drive scopes](https://developers.google.com/workspace/drive/api/guides/api-specific-auth), [OAuth web-server flow](https://developers.google.com/identity/protocols/oauth2/web-server).
