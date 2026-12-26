"""Isolated CI browser fixture; never imported by the production application."""
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
from email import policy
from email.parser import BytesParser
import hashlib
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric import rsa
import httpx
import jwt
from psycopg.conninfo import conninfo_to_dict
import uvicorn


def main():
    dsn = os.getenv("TEST_DATABASE_URL", "")
    settings = conninfo_to_dict(dsn) if dsn else {}
    if (os.getenv("CI_BROWSER_DISPOSABLE"), settings.get("host"), settings.get("dbname"), settings.get("user")) != (
            "1", "127.0.0.1", "quotation_test", "quotation_test"):
        raise SystemExit("Only the explicitly selected disposable CI database is allowed")
    from app.database import PostgresRepository
    from app.drive import DriveClient
    from app.main import app
    from app.quotation_api import repository
    from app.assistant import run_assistant
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tests"))
    from test_assistant import scripted_answer, Store, Embeddings, simulated_coverage_pass
    repo = PostgresRepository(dsn)
    repo.initialize()
    with repo.connect() as conn:
        conn.execute("TRUNCATE quotation_app.exports, quotation_app.quotations, quotation_app.master_catalog")
    repo.initialize(seed_demo=True)
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    issuer = "https://browser-auth.synthetic.invalid"
    # Extra identities exercise re-entry isolation only in this disposable fixture.
    identities = {"engineer@example.com": ("browser-engineer", "engineer"),
        "administration@example.com": ("browser-administration", "administration"),
        "administration2@example.com": ("browser-other-administration", "administration"),
        "changed-role@example.com": ("browser-administration", "engineer")}
    def login_provider(url, **kwargs):
        assert url == issuer + "/auth/v1/token?grant_type=password"
        data = kwargs["json"]
        if data.get("password") != "synthetic-browser-only" or data.get("email") not in identities:
            return httpx.Response(400, json={"error_code": "invalid_credentials"})
        user_id, role = identities[data["email"]]
        now = datetime.now(timezone.utc)
        token = jwt.encode({"sub": user_id, "iat": now, "exp": now + timedelta(minutes=20),
            "iss": issuer + "/auth/v1", "aud": "authenticated", "app_metadata": {"quotation_role": role}}, key, algorithm="RS256")
        return httpx.Response(200, json={"access_token": token, "expires_in": 1200})
    remote = {}
    def drive_provider(request):
        if request.url.host == "oauth2.googleapis.com":
            return httpx.Response(200, json={"access_token": "synthetic-drive-only"})
        if request.url.path.endswith("generateIds"):
            return httpx.Response(200, json={"ids": ["browser_fixture_file_123456"]})
        if request.method == "GET":
            return httpx.Response(200, json=remote) if remote else httpx.Response(404)
        message = BytesParser(policy=policy.default).parsebytes(b"Content-Type: " + request.headers["Content-Type"].encode()
            + b"\r\nMIME-Version: 1.0\r\n\r\n" + request.content)
        metadata_part, data_part = list(message.iter_parts())
        metadata, payload = json.loads(metadata_part.get_payload(decode=True)), data_part.get_payload(decode=True)
        remote.update(id=metadata["id"], mimeType="application/pdf", appProperties=metadata["appProperties"],
            size=str(len(payload)), md5Checksum=hashlib.md5(payload, usedforsecurity=False).hexdigest(), trashed=False)
        return httpx.Response(200, json=remote)
    def fixture_assistant(q, question, repository):
        return run_assistant(q, question, repository, model=scripted_answer(), store=Store(), embedder=Embeddings(),
                             coverage_reviewer=simulated_coverage_pass)
    app.dependency_overrides[repository] = lambda: repo
    with ExitStack() as stack:
        stack.enter_context(patch.dict(os.environ, {"SUPABASE_URL": issuer, "SUPABASE_PUBLISHABLE_KEY": "synthetic-public-only"}))
        stack.enter_context(patch("app.auth.key_client", return_value=SimpleNamespace(
            get_signing_key_from_jwt=lambda token: SimpleNamespace(key=key.public_key()))))
        stack.enter_context(patch("app.quotation_api.httpx.post", side_effect=login_provider))
        stack.enter_context(patch("app.export_api.configured", return_value=True))
        stack.enter_context(patch("app.export_api.DriveClient.from_environment", side_effect=lambda: DriveClient(
            "synthetic-client", "synthetic-secret", "synthetic-refresh", transport=httpx.MockTransport(drive_provider))))
        stack.enter_context(patch("app.assistant_api.run_assistant", side_effect=fixture_assistant))
        uvicorn.run(app, host="127.0.0.1", port=8095, access_log=False)


if __name__ == "__main__":
    main()
