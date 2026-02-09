from __future__ import annotations

import base64
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import secrets
from typing import Any

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.config import settings
from app.db.session import get_db
from app.db.tables import admin_accounts, users

bearer_scheme = HTTPBearer(auto_error=False)

PBKDF2_SCHEME = "pbkdf2_sha256"
PBKDF2_ITERATIONS = 210_000
PBKDF2_SALT_BYTES = 16


def hash_password(password: str) -> str:
    salt = base64.urlsafe_b64encode(secrets.token_bytes(PBKDF2_SALT_BYTES)).decode("ascii").rstrip("=")
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        _b64decode_nopad(salt),
        PBKDF2_ITERATIONS,
    )
    digest = base64.urlsafe_b64encode(dk).decode("ascii").rstrip("=")
    return f"{PBKDF2_SCHEME}${PBKDF2_ITERATIONS}${salt}${digest}"


def verify_password(password: str, hashed_password: str) -> bool:
    try:
        scheme, iterations_str, salt, digest = hashed_password.split("$", 3)
        if scheme != PBKDF2_SCHEME:
            return False
        iterations = int(iterations_str)
        dk = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            _b64decode_nopad(salt),
            iterations,
        )
        actual = base64.urlsafe_b64encode(dk).decode("ascii").rstrip("=")
        return hmac.compare_digest(actual, digest)
    except Exception:
        return False


def _b64decode_nopad(value: str) -> bytes:
    padding = "=" * ((4 - len(value) % 4) % 4)
    return base64.urlsafe_b64decode(value + padding)


def create_access_token(subject: str, expires_minutes: int | None = None, extra: dict[str, Any] | None = None) -> str:
    minutes = settings.access_token_expire_minutes if expires_minutes is None else expires_minutes
    expire = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    payload: dict[str, Any] = {"sub": subject, "exp": expire, "typ": "admin"}
    if extra:
        payload.update(extra)
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


async def get_current_admin(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    if not creds or creds.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Not authenticated")

    token = creds.credentials
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        if payload.get("typ") != "admin":
            raise HTTPException(status_code=401, detail="Invalid token")
        subject = payload.get("sub")
        if not subject:
            raise HTTPException(status_code=401, detail="Invalid token")
        admin_id = int(subject)
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")

    result = await conn.execute(select(admin_accounts).where(admin_accounts.c.id == admin_id))
    admin = result.mappings().first()
    if not admin or not admin["is_active"]:
        raise HTTPException(status_code=401, detail="Account disabled")
    return admin


async def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    conn: AsyncConnection = Depends(get_db),
) -> dict:
    if not creds or creds.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Not authenticated")

    token = creds.credentials
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        if payload.get("typ") != "user":
            raise HTTPException(status_code=401, detail="Invalid token")
        subject = payload.get("sub")
        if not subject:
            raise HTTPException(status_code=401, detail="Invalid token")
        user_id = int(subject)
    except (JWTError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")

    result = await conn.execute(select(users).where(users.c.id == user_id))
    user = result.mappings().first()
    if not user or not user["is_active"]:
        raise HTTPException(status_code=401, detail="Account disabled")
    return user
