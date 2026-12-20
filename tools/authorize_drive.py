"""One-shot, owner-operated OAuth setup in a private cloud Codespace.

Never imported by the application. No token is printed or returned to the browser.
"""
import argparse
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import secrets
import tempfile
import time
from urllib.parse import parse_qs, urlsplit

SCOPE = "https://www.googleapis.com/auth/drive.file"
CALLBACK = "/oauth/callback"


def validate_base_url(value):
    parsed = urlsplit(value)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password
            or parsed.query or parsed.fragment or parsed.path not in ("", "/")
            or not parsed.hostname.endswith("-8096.app.github.dev") or parsed.port is not None):
        raise ValueError("Use the private HTTPS Codespaces forwarded URL for port 8096")
    return value.rstrip("/")


def save_credentials(target, values):
    """Create a private file atomically; refuse to overwrite an existing connection."""
    target = Path(target)
    for name in ("GOOGLE_DRIVE_CLIENT_ID", "GOOGLE_DRIVE_CLIENT_SECRET", "GOOGLE_DRIVE_REFRESH_TOKEN"):
        value = values.get(name)
        if not isinstance(value, str) or not value or any(ord(c) < 32 for c in value):
            raise ValueError("OAuth credentials are incomplete or invalid")
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=target.parent,
                                         prefix=".drive-oauth-", delete=False) as file:
            temp = Path(file.name)
            os.chmod(temp, 0o600)
            for name, value in values.items():
                if name not in ("GOOGLE_DRIVE_CLIENT_ID", "GOOGLE_DRIVE_CLIENT_SECRET", "GOOGLE_DRIVE_REFRESH_TOKEN"):
                    raise ValueError("Unexpected credential field")
                file.write(name + "=" + json.dumps(value) + "\n")
            file.flush()
            os.fsync(file.fileno())
        os.link(temp, target)  # Atomic exclusive create; also refuses a pre-existing symlink.
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def complete_authorization(query, flow, state, redirect_uri, target, client_id, client_secret):
    if len(query) > 8192:
        raise ValueError("Invalid authorization response")
    params = parse_qs(query, keep_blank_values=True)
    if (len(params.get("state", [])) != 1 or not secrets.compare_digest(params["state"][0], state)
            or len(params.get("code", [])) != 1 or not params["code"][0] or "error" in params):
        raise ValueError("Authorization was declined or its state is invalid")
    flow.fetch_token(authorization_response=redirect_uri + "?" + query, timeout=15)
    credentials = flow.credentials
    granted = credentials.granted_scopes or credentials.scopes
    if set(granted or ()) != {SCOPE}:
        raise ValueError("Only the requested per-file Drive scope is supported")
    save_credentials(target, {"GOOGLE_DRIVE_CLIENT_ID": client_id,
        "GOOGLE_DRIVE_CLIENT_SECRET": client_secret,
        "GOOGLE_DRIVE_REFRESH_TOKEN": credentials.refresh_token})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", required=True, help="Private HTTPS forwarded URL for port 8096")
    args = parser.parse_args()
    try:
        base = validate_base_url(args.base_url)
    except ValueError as exc:
        parser.error(str(exc))
    client_id, client_secret = (os.getenv("GOOGLE_DRIVE_CLIENT_ID", ""), os.getenv("GOOGLE_DRIVE_CLIENT_SECRET", ""))
    if not client_id or not client_secret:
        parser.error("Configure GOOGLE_DRIVE_CLIENT_ID and GOOGLE_DRIVE_CLIENT_SECRET in cloud secret storage first")
    target = Path(".env.drive")
    if target.exists() or target.is_symlink():
        parser.error(".env.drive already exists; this helper will not replace an existing connection")
    from google_auth_oauthlib.flow import Flow
    redirect_uri = base + CALLBACK
    flow = Flow.from_client_config({"web": {"client_id": client_id, "client_secret": client_secret,
        "auth_uri": "https://accounts.google.com/o/oauth2/auth", "token_uri": "https://oauth2.googleapis.com/token",
        "redirect_uris": [redirect_uri]}}, scopes=[SCOPE], redirect_uri=redirect_uri, autogenerate_code_verifier=True)
    auth_url, state = flow.authorization_url(access_type="offline", prompt="consent select_account",
        include_granted_scopes="false")
    entry = "/start/" + secrets.token_urlsafe(24)
    done = False
    succeeded = False
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Callback URLs contain authorization codes: never log them.
        def respond(self, status, message):
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(message.encode())
        def do_GET(self):
            nonlocal done, succeeded
            path = urlsplit(self.path)
            if path.path == entry:
                self.respond(200, '<!doctype html><html lang="en"><meta charset="utf-8"><title>Connect quotation Drive</title>'
                    '<h1>Connect Google Drive</h1><p>Choose the owner account. This grants per-file access for quotation PDFs.</p>'
                    '<p>Credentials stay in this private cloud workspace. No document is uploaded by setup.</p>'
                    '<a rel="noreferrer" href="' + escape(auth_url, quote=True) + '">Continue to Google consent</a></html>')
            elif path.path == CALLBACK:
                try:
                    complete_authorization(path.query, flow, state, redirect_uri, target, client_id, client_secret)
                    succeeded = True
                    self.respond(200, '<h1>Drive authorization saved</h1><p>You can close this page. No token is shown here.</p>')
                except Exception:
                    self.respond(400, '<h1>Authorization was not saved</h1><p>Check consent, callback configuration and requested scope, then restart setup.</p>')
                done = True
            else:
                self.respond(404, "Not found")
    with HTTPServer(("127.0.0.1", 8096), Handler) as server:
        server.timeout = 1
        print("Keep port 8096 PRIVATE. Register this exact OAuth callback:", redirect_uri, flush=True)
        print("Owner setup page:", base + entry, flush=True)
        deadline = time.monotonic() + 600
        while not done and time.monotonic() < deadline:
            server.handle_request()
    if not succeeded:
        raise SystemExit("Drive authorization not completed; no existing connection was replaced")
    print("Authorization saved to private .env.drive. Restart the app with --env-file .env.drive; never commit or print that file.")


if __name__ == "__main__":
    main()
