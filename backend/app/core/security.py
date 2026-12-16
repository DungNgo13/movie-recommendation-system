import hashlib
import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from dotenv import load_dotenv
from jwt import PyJWTError

load_dotenv()

# SECRET_KEY MUST be set in the environment (via .env or OS env vars).
# No fallback — a missing or empty key is a fatal configuration error.
SECRET_KEY = os.getenv("SECRET_KEY", "").strip()
if not SECRET_KEY:
    raise RuntimeError(
        "FATAL: SECRET_KEY environment variable is not set or is empty. "
        "Create a backend/.env file with a strong random SECRET_KEY value. "
        "See backend/.env.example for the expected format."
    )
ALGORITHM = "HS256"
TOKEN_PURPOSE_ACCESS = "access"
TOKEN_PURPOSE_CHANGE_PASSWORD = "change_password"
_DISALLOWED_JWT_KEYS = frozenset({"password", "new_password", "new_hash", "password_hash"})

try:
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 480))
except ValueError:
    ACCESS_TOKEN_EXPIRE_MINUTES = 480  # 8 hours (sliding session extends on activity)


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode("utf-8"), hashed_password.encode("utf-8")
    )


def hash_token_value(raw_token: str) -> str:
    """Return lowercase SHA-256 hex digest of a sensitive one-time token/nonce."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def create_access_token(data: dict) -> str:
    to_encode = {k: v for k, v in data.items() if k not in _DISALLOWED_JWT_KEYS}
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode["purpose"] = TOKEN_PURPOSE_ACCESS
    if "ver" not in to_encode:
        to_encode["ver"] = 0
    to_encode.update({"exp": expire, "iat": now})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_jwt_raw(token: str) -> dict | None:
    """Decode and verify JWT signature/expiration without enforcing a specific purpose."""
    if not isinstance(token, str) or not token:
        return None
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
            options={
                "verify_signature": True,
                "verify_exp": True,
                "verify_nbf": True,
                "verify_iat": True,
                "require": ["exp", "iat"],
            },
        )
    except PyJWTError:
        return None
    if not isinstance(payload, dict):
        return None
    if isinstance(payload.get("exp"), bool) or isinstance(payload.get("iat"), bool):
        return None
    return payload


def decode_access_token(token: str) -> dict | None:
    """Decode a JWT and accept ONLY tokens with explicit ``purpose == 'access'``."""
    payload = decode_jwt_raw(token)
    if payload is None or payload.get("purpose") != TOKEN_PURPOSE_ACCESS:
        return None
    return payload


def create_short_lived_token(
    data: dict,
    expire_minutes: int = 15,
    purpose: str | None = None,
) -> str:
    """Create a short-lived JWT for single-purpose actions (never ``access`` or secrets)."""
    to_encode = data.copy()
    disallowed = _DISALLOWED_JWT_KEYS.intersection(to_encode.keys())
    if disallowed:
        raise ValueError(f"Disallowed secret fields in JWT payload: {sorted(disallowed)}")

    resolved_purpose = purpose or to_encode.get("purpose")
    if not resolved_purpose or resolved_purpose == TOKEN_PURPOSE_ACCESS:
        raise ValueError("Short-lived token requires an explicit non-access purpose")

    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=expire_minutes)
    to_encode["purpose"] = resolved_purpose
    to_encode.update({"exp": expire, "iat": now})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
