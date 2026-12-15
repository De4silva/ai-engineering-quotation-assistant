"""Verify Supabase JWTs; never trust a caller-provided role or user_metadata."""
import os
from functools import lru_cache
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.workflow import Actor, Role

bearer = HTTPBearer(auto_error=False)


@lru_cache(maxsize=4)
def key_client(url: str) -> jwt.PyJWKClient:
    return jwt.PyJWKClient(url + "/auth/v1/.well-known/jwks.json",
                          cache_keys=True, lifespan=300)


def current_actor(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Actor:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(401, "Sign in required", headers={"WWW-Authenticate": "Bearer"})
    url = os.getenv("SUPABASE_URL", "").rstrip("/")
    if not url.startswith("https://"):
        raise HTTPException(503, "Authentication is not configured")
    try:
        token = credentials.credentials
        key = key_client(url).get_signing_key_from_jwt(token).key
        claims = jwt.decode(token, key, algorithms=["RS256", "ES256"],
                            issuer=url + "/auth/v1", audience="authenticated",
                            options={"require": ["exp", "iat", "sub", "iss", "aud"]})
        metadata = claims.get("app_metadata", {})
        role = Role(metadata.get("quotation_role"))
        subject = claims["sub"]
        if not isinstance(subject, str) or not subject.strip():
            raise ValueError("Invalid identity")
        return Actor(subject, role)
    except (jwt.PyJWTError, ValueError, TypeError, AttributeError):
        raise HTTPException(401, "Invalid session or missing assigned role",
                            headers={"WWW-Authenticate": "Bearer"}) from None
