import os
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock
from tools.authorize_drive import SCOPE, validate_base_url, save_credentials, complete_authorization


class DriveSetupTests(unittest.TestCase):
    def values(self):
        return {"GOOGLE_DRIVE_CLIENT_ID":"synthetic-client","GOOGLE_DRIVE_CLIENT_SECRET":"synthetic-secret",
                "GOOGLE_DRIVE_REFRESH_TOKEN":"synthetic-refresh"}
    def test_google_library_builds_exact_scope_state_and_pkce_flow(self):
        from google_auth_oauthlib.flow import Flow
        from urllib.parse import urlsplit,parse_qs
        flow=Flow.from_client_config({"web":{"client_id":"synthetic.apps.googleusercontent.com",
            "client_secret":"synthetic-only","auth_uri":"https://accounts.google.com/o/oauth2/auth",
            "token_uri":"https://oauth2.googleapis.com/token"}},scopes=[SCOPE],
            redirect_uri="https://synthetic-8096.app.github.dev/oauth/callback",autogenerate_code_verifier=True)
        url,state=flow.authorization_url(access_type="offline",prompt="consent select_account",include_granted_scopes="false")
        query=parse_qs(urlsplit(url).query)
        self.assertEqual(urlsplit(url).hostname,"accounts.google.com")
        self.assertEqual(query["scope"],[SCOPE])
        self.assertEqual(query["state"],[state])
        self.assertEqual(query["code_challenge_method"],["S256"])
        self.assertTrue(query["code_challenge"][0])
        self.assertEqual(query["access_type"],["offline"])
    def test_private_file_and_exclusive_create(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/".env.drive"
            save_credentials(path,self.values())
            self.assertEqual(path.stat().st_mode & 0o777,0o600)
            before=path.read_bytes()
            with self.assertRaises(FileExistsError):save_credentials(path,self.values())
            self.assertEqual(path.read_bytes(),before)
            self.assertEqual(len(list(Path(directory).iterdir())),1)
    def test_missing_or_control_character_credentials_not_saved(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/".env.drive"
            for value in ("",None,"bad\nvalue"):
                with self.subTest(value=value),self.assertRaises(ValueError):
                    save_credentials(path,{**self.values(),"GOOGLE_DRIVE_REFRESH_TOKEN":value})
                self.assertFalse(path.exists())
    def test_state_rejected_before_exchange_and_scope_checked(self):
        flow=Mock()
        with tempfile.TemporaryDirectory() as directory:
            target=Path(directory)/".env.drive"
            for query in ("state=wrong&code=x","state=expected&state=other&code=x","state=expected&error=access_denied"):
                with self.assertRaises(ValueError):
                    complete_authorization(query,flow,"expected","https://example.invalid/oauth/callback",target,"id","secret")
            flow.fetch_token.assert_not_called()
            flow.credentials=SimpleNamespace(granted_scopes=[SCOPE],scopes=[SCOPE],refresh_token="synthetic-refresh")
            complete_authorization("state=expected&code=synthetic",flow,"expected","https://example.invalid/oauth/callback",target,"id","secret")
            flow.fetch_token.assert_called_once_with(authorization_response="https://example.invalid/oauth/callback?state=expected&code=synthetic",timeout=15)
            self.assertTrue(target.exists())
    def test_broad_scope_and_untrusted_callback_rejected(self):
        flow=Mock(credentials=SimpleNamespace(granted_scopes=["https://www.googleapis.com/auth/drive"],scopes=[],refresh_token="synthetic"))
        with tempfile.TemporaryDirectory() as directory,self.assertRaises(ValueError):
            complete_authorization("state=expected&code=x",flow,"expected","https://example.invalid/oauth/callback",Path(directory)/".env.drive","id","secret")
        for url in ("http://localhost:8096","https://example.com","https://name-8096.app.github.dev/path","https://user:secret@name-8096.app.github.dev","https://name-8096.app.github.dev?x=1"):
            with self.subTest(url=url),self.assertRaises(ValueError):validate_base_url(url)
        self.assertEqual(validate_base_url("https://synthetic-8096.app.github.dev/"),"https://synthetic-8096.app.github.dev")
