import os
import time
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
import jwt
from app.auth import current_actor
from app.workflow import Role


class AuthenticationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        cls.public = cls.private.public_key()

    def credentials(self, **changes):
        claims = {"sub": "user-123", "iat": int(time.time()), "exp": int(time.time()) + 300,
                  "iss": "https://project.example.invalid/auth/v1", "aud": "authenticated",
                  "app_metadata": {"quotation_role": "engineer"}}
        claims.update(changes)
        return HTTPAuthorizationCredentials(scheme="Bearer",
            credentials=jwt.encode(claims, self.private, algorithm="RS256", headers={"kid": "test"}))

    def verify(self, credentials):
        with patch.dict(os.environ, {"SUPABASE_URL": "https://project.example.invalid"}),              patch("app.auth.key_client") as client:
            client.return_value.get_signing_key_from_jwt.return_value = SimpleNamespace(key=self.public)
            return current_actor(credentials)

    def test_signed_engineer_claim(self):
        self.assertEqual(self.verify(self.credentials()).role, Role.ENGINEER)

    def test_user_metadata_cannot_assign_role(self):
        with self.assertRaises(HTTPException) as caught:
            self.verify(self.credentials(app_metadata={},
                user_metadata={"quotation_role": "engineer"}))
        self.assertEqual(caught.exception.status_code, 401)

    def test_expired_wrong_audience_and_issuer_rejected(self):
        for changes in [{"exp": int(time.time()) - 10}, {"aud": "other"}, {"iss": "https://evil.invalid"}]:
            with self.subTest(changes=changes), self.assertRaises(HTTPException):
                self.verify(self.credentials(**changes))

    def test_missing_token_and_unconfigured_auth(self):
        with self.assertRaises(HTTPException) as caught:
            current_actor(None)
        self.assertEqual(caught.exception.status_code, 401)
        with patch.dict(os.environ, {"SUPABASE_URL": ""}), self.assertRaises(HTTPException) as caught:
            current_actor(self.credentials())
        self.assertEqual(caught.exception.status_code, 503)

    def test_bad_signature(self):
        other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        token = self.credentials().credentials
        with patch.dict(os.environ, {"SUPABASE_URL": "https://project.example.invalid"}),              patch("app.auth.key_client") as client:
            client.return_value.get_signing_key_from_jwt.return_value = SimpleNamespace(key=other.public_key())
            with self.assertRaises(HTTPException):
                current_actor(HTTPAuthorizationCredentials(scheme="Bearer", credentials=token))
