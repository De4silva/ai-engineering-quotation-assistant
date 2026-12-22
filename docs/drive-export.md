# Approved PDF export to Google Drive

## Implementation

Administration explicitly exports the current approved quotation through `POST /api/quotes/{id}/export-drive` with an expected revision. The LLM has no export or mutation tool. Missing document content, pricing decisions, approval or a current revision blocks export.

The backend reserves a Drive-generated file ID and the exact rendered PDF bytes in a committed private PostgreSQL journal before upload. A separate transaction locks the current quotation while uploading and completing its export audit event. A failure leaves a pending reservation. Retrying the same revision reuses the file ID and bytes, checks an existing Drive artifact's metadata, size and checksum, and avoids duplicate POSTs when the upload already succeeded. A Drive 409 is reconciled against that same ID. Mismatching or trashed artifacts are never overwritten. Completion is recorded once; repeated completed requests return the saved artifact link without a new upload.

The quotation remains Approved. Export is an artifact journal entry, not customer delivery, a new content revision or a signature. Creating a new draft invalidates export of the old revision through this current-only endpoint. Completed exports are not automatically recreated after a user deletes them in Drive.

## Authorization and verified connection

Code and simulated API/database tests can run without a Google account. The owner authorized the standalone application and a real approved upload, repeated-file reuse and private preview passed on 2026-12-21; see [live acceptance](verification-live-drive.md). Existing ChatGPT Drive connector consent does not automatically authorize this standalone application.

Configure one company-owned OAuth connection in cloud secret storage:

- GOOGLE_DRIVE_CLIENT_ID
- GOOGLE_DRIVE_CLIENT_SECRET
- GOOGLE_DRIVE_REFRESH_TOKEN
- Optional GOOGLE_DRIVE_FOLDER_ID for a folder accessible to that app's authorized connection; otherwise PDFs are created in that account's Drive root.

Use a Google Cloud OAuth client and an owner consent flow requesting `https://www.googleapis.com/auth/drive.file` with offline access. Enable the Drive API and register the exact authorization redirect used by that flow. Keep all tokens and client secrets out of Git, chat and logs. The runtime refreshes access tokens directly with Google over HTTPS; there is no token-entry form in the application. A new installation still requires its owner's explicit Google consent. The optional private setup helper below captures the refresh token directly in cloud storage; it does not automate owner consent.

The per-file scope supports files created by or explicitly opened/shared with the app. Supplying an arbitrary folder ID does not grant the app access to it. Do not broaden access to the whole Drive merely to work around folder permissions. For External OAuth apps in Testing, refresh credentials expire after seven days unless only identity scopes are requested. This app requests drive.file, so that exception does not apply. Automatic access-token refresh does not extend refresh-credential expiry. The original consent is dated 2026-12-21; confirm a supported authorization window for grading around or after 2026-12-28, and allow for earlier revocation/rotation. Renew owner consent when required. [Google policy](https://developers.google.com/identity/protocols/oauth2). [Operational audit](additional-info-audit.md). No billing setup is required by this code.

After secrets are configured, restart the cloud runtime, initialize additive schema (`python -m app.database --init-demo`) and sign in as administration. Open an approved revision with reviewed document content; the Drive export button becomes available. Use a new synthetic approved quotation for the first post-renewal upload, then export it twice and verify one file, one export audit event, matching Hebrew PDF and a working link. A completed historical export can be returned directly from the database journal without contacting Google; reuse alone is not a valid credential test. Repeat after a simulated interrupted request to exercise reconciliation. No artifact is sent to a customer or made public by this feature.

## Owner-operated setup helper in Codespaces

The optional `tools/authorize_drive.py` helper completes consent without copying a refresh token into chat, a notebook output or a browser form. It runs separately from the application, for a single owner session, and stops after consent or a ten-minute timeout. It does not upload any document.

1. Enable Google Drive API for the chosen Google Cloud project. Create a **Web application** OAuth client requesting only `https://www.googleapis.com/auth/drive.file`. Configure the consent audience/test account as Google requires. No billing or broader Drive access is authorized by this guide.
2. Register this exact callback for the existing Codespace: `https://symmetrical-system-5gpj5q4r67rr2vvq5-8096.app.github.dev/oauth/callback`. A different Codespace requires its own exact callback URL.
3. Store GOOGLE_DRIVE_CLIENT_ID and GOOGLE_DRIVE_CLIENT_SECRET in Codespaces secrets, then apply the Codespaces reload prompt or stop/restart the Codespace so new processes receive them. Never print them. In the current Google UI, **Information and summary → Additional information → Client secrets** contains secret management. Existing secret values cannot be viewed/downloaded; if lost, the owner creates a new secret and saves it directly in cloud secret storage. Keep the former secret until replacement works. The owner performs credential creation/entry. Test-user email addresses must match the account selected for consent exactly.
4. In the cloud terminal, install the optional setup libraries with `python -m pip install -e '.[drive-setup]'`. Run `python -m tools.authorize_drive --base-url https://symmetrical-system-5gpj5q4r67rr2vvq5-8096.app.github.dev` and keep port **8096 private**.
5. Open the one-time owner setup link printed by the helper. Choose the intended Google account and review/approve the per-file permission on Google's page. This is the required owner action; the agent must not assume or manufacture consent.
6. On success the helper atomically creates `.env.drive` with owner-only file permissions. It never prints the token, logs callback codes or overwrites an existing connection. The file and temporary credential files are ignored by Git and Docker.
7. Restart the application with `uvicorn app.main:app --host 0.0.0.0 --port 8080 --env-file .env.drive`. Existing database/Supabase/Gemini settings stay in their cloud environment. Use `docker compose --env-file .env.drive up --build --detach --wait` only when intentionally running the isolated Compose database; do not accidentally switch the managed preview to a different database.

The helper uses Google's established OAuth library for state, PKCE and token exchange. It checks the exact per-file scope, writes no credential on declined/invalid state, and refuses to replace an existing credential file. An existing file/connection requires an explicit operator maintenance decision. The private workspace file persists with that Codespace; use provider secret storage for any permanent deployment. Code/library/unit checks do not substitute for a real Google consent/upload acceptance.

## Executed verification and limits

Unit tests simulate real HTTP request/response shapes for multipart upload, generated IDs, existing files, conflicts, invalid credentials, rate limiting, timeouts and metadata mismatch. Disposable PostgreSQL tests verify persisted bytes/ID after failure, retry without duplicate reservations/audit, completed reuse and stale revision rejection. CI run 50582096079 passed all 107 tests without skips, including the persisted retry test and the signed-session HTTP-to-PDF/export flow, plus the full Compose/restart smoke. A mocked Google response is not a real Google integration acceptance result.

External requests have a 15-second timeout and no automatic upload retries. The small-demo implementation holds a quotation lock during bounded network calls; concurrent edits can receive a busy/unavailable response. The export journal retains PDF bytes and needs a retention policy before real business use. Connection replacement, shared-drive-specific behavior and live interrupted-upload recovery remain unverified; owner consent and a real upload/reused link are now verified. The server never changes Drive sharing permissions.

Primary API references: [uploads and pre-generated IDs](https://developers.google.com/workspace/drive/api/guides/manage-uploads), [Drive scopes](https://developers.google.com/workspace/drive/api/guides/api-specific-auth), [OAuth web-server flow](https://developers.google.com/identity/protocols/oauth2/web-server).
