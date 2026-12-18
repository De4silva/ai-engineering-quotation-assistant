import os
import unittest
from unittest.mock import patch
import httpx
from fastapi.testclient import TestClient
from app.main import app


class SignInDiagnosticsTests(unittest.TestCase):
    def setUp(self):
        self.env = patch.dict(os.environ, {
            "SUPABASE_URL": "https://synthetic.example.invalid",
            "SUPABASE_PUBLISHABLE_KEY": "synthetic-public-key"})
        self.env.start()
        self.client = TestClient(app)

    def tearDown(self):
        self.env.stop()

    def request(self, response):
        with patch("app.quotation_api.httpx.post", return_value=response):
            return self.client.post("/api/session/login",
                json={"email": "administration@example.com", "password": "synthetic-password"})

    def test_known_errors_are_actionable_and_sanitized(self):
        for code, status, phrase in [
            ("invalid_credentials", 401, "Email or password"),
            ("email_not_confirmed", 403, "email confirmation"),
            ("email_provider_disabled", 503, "disabled"),
            ("user_banned", 403, "disabled"),
            ("over_request_rate_limit", 429, "Too many")]:
            with self.subTest(code=code):
                result = self.request(httpx.Response(400,
                    json={"error_code": code, "msg": "private-provider-diagnostic"}))
                self.assertEqual(result.status_code, status)
                self.assertIn(phrase, result.json()["detail"])
                self.assertNotIn("private-provider-diagnostic", result.text)

    def test_unknown_provider_error_does_not_blame_credentials_or_expose_body(self):
        for response in [httpx.Response(401, json={"message": "private-key-diagnostic"}),
                         httpx.Response(500, text="private internal diagnostic"),
                         httpx.Response(400, json=["private diagnostic"])]:
            result = self.request(response)
            self.assertEqual(result.status_code, 503)
            self.assertNotIn("private", result.text)
            self.assertIn("configuration", result.text)

    def test_status_only_rate_limit(self):
        self.assertEqual(self.request(httpx.Response(429, text="private")).status_code, 429)

    def test_success_only_returns_access_token_and_expiry_and_preserves_password(self):
        with patch("app.quotation_api.httpx.post", return_value=httpx.Response(200, json={
                "access_token": "synthetic-access-token", "expires_in": 3600,
                "refresh_token": "must-not-return"})) as post:
            result = self.client.post("/api/session/login", json={
                "email": " administration@example.com ", "password": " exact synthetic password "})
        self.assertEqual(result.json(), {"access_token": "synthetic-access-token", "expires_in": 3600})
        self.assertEqual(post.call_args.kwargs["json"]["email"], "administration@example.com")
        self.assertEqual(post.call_args.kwargs["json"]["password"], " exact synthetic password ")
        self.assertNotIn("must-not-return", result.text)

    def test_malformed_success_is_sanitized(self):
        for response in [httpx.Response(200, text="private"),
                         httpx.Response(200, json={}),
                         httpx.Response(200, json={"access_token": [], "expires_in": -1})]:
            result = self.request(response)
            self.assertEqual(result.status_code, 503)
            self.assertNotIn("private", result.text)

    def test_network_error_is_sanitized(self):
        with patch("app.quotation_api.httpx.post", side_effect=httpx.ConnectError(
                "private connection diagnostic")):
            result = self.client.post("/api/session/login", json={
                "email": "administration@example.com", "password": "synthetic-password"})
        self.assertEqual(result.status_code, 503)
        self.assertNotIn("private", result.text)
