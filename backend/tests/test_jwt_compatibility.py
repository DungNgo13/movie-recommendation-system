"""
FIN-06B-R2 PyJWT migration, old-token compatibility, and strict JWT security regression tests.

Verifies:
  - Interoperability with HS256 tokens previously issued by python-jose==3.5.0
    using pre-recorded isolated fixtures (no python-jose runtime dependency).
  - Strict PyJWT 2.15.1 enforcement of algorithm allowlist (HS256 only),
    alg=none rejection, unsupported algorithm rejection, required claims (exp/iat),
    type validation (sub/iat/exp/ver), future nbf rejection, and structured API errors.
  - Purpose separation across access, change_password, and opaque password-reset tokens,
    plus disabled/suspect account and RBAC invariants.
"""

from __future__ import annotations

import base64
import hashlib
import json
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path

import jwt
import pytest
from app.core import api_errors, security
from app.core.rate_limit import auth_rate_limiter
from app.database import Base, get_db
from app.main import app
from app.models.user import User
from app.services import auth_service
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures" / "python_jose_compat_fixtures.json"
ISOLATED_COMPAT_SECRET = "fin06br2-isolated-test-only-hmac-key-for-jwt-compat-verification-001"  # noqa: S105

client = TestClient(app)


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _load_compat_fixtures() -> dict:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def _reassemble_fixture_token(entry: dict) -> str:
    token = f"{entry['header_b64']}.{entry['payload_b64']}.{entry['signature_b64']}"
    actual_sha = hashlib.sha256(token.encode("utf-8")).hexdigest()
    assert actual_sha == entry["sha256"]
    return token


@pytest.fixture
def isolated_db():
    eng = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    session_local = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    Base.metadata.create_all(bind=eng)
    db = session_local()

    def _override_get_db():
        yield db

    app.dependency_overrides[get_db] = _override_get_db
    auth_rate_limiter.reset()
    try:
        yield db
    finally:
        auth_rate_limiter.reset()
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=eng)
        eng.dispose()


def _seed_user(
    db: Session,
    *,
    user_id: uuid.UUID | None = None,
    email: str = "compat@example.com",
    role: str = "user",
    status: str = "active",
    token_version: int = 0,
    password: str = "CompatPass1!",
) -> User:
    user = User(
        id=user_id or uuid.uuid4(),
        email=email,
        password_hash=security.hash_password(password),
        role=role,
        status=status,
        last_password_change=auth_service._utc_now_naive(),
        token_version=token_version,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def test_python_jose_compat_valid_access_and_refresh_preserved(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    data = _load_compat_fixtures()
    assert data["provenance"]["generator_package"] == "python-jose==3.5.0"
    assert (
        data["provenance"]["isolated_hmac_digest_prefix"]
        == hashlib.sha256(ISOLATED_COMPAT_SECRET.encode("utf-8")).hexdigest()[:16]
    )
    monkeypatch.setattr(security, "SECRET_KEY", ISOLATED_COMPAT_SECRET)

    uid = uuid.UUID(data["provenance"]["test_user_id"])
    user = _seed_user(isolated_db, user_id=uid, email="jose-legacy@example.com")
    legacy_access = _reassemble_fixture_token(data["fixtures"]["valid_access"])

    decoded = security.decode_access_token(legacy_access)
    assert decoded is not None
    assert decoded["sub"] == str(uid)
    assert decoded["purpose"] == security.TOKEN_PURPOSE_ACCESS
    assert decoded["ver"] == 0

    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {legacy_access}"})
    assert me_res.status_code == 200
    assert me_res.json()["email"] == user.email

    refresh_res = client.post(
        "/api/v1/auth/refresh",
        headers={"Authorization": f"Bearer {legacy_access}"},
    )
    assert refresh_res.status_code == 200
    new_token = refresh_res.json()["access_token"]
    assert isinstance(new_token, str)
    new_claims = security.decode_access_token(new_token)
    assert new_claims is not None
    assert new_claims["sub"] == str(uid)


def test_python_jose_compat_change_password_and_negative_fixtures(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    from app.models.password_change_request import PasswordChangeRequest

    data = _load_compat_fixtures()
    monkeypatch.setattr(security, "SECRET_KEY", ISOLATED_COMPAT_SECRET)

    uid = uuid.UUID(data["provenance"]["test_user_id"])
    nonce = data["provenance"]["test_nonce"]
    user = _seed_user(isolated_db, user_id=uid, email="jose-change@example.com")

    # Seed matching pending server-side PasswordChangeRequest for the old change_password JWT
    now = auth_service._utc_now_naive()
    isolated_db.add(
        PasswordChangeRequest(
            user_id=uid,
            token_hash=security.hash_token_value(nonce),
            new_password_hash=security.hash_password("NewAfterMigration1!"),
            created_at=now,
            expires_at=now + timedelta(minutes=15),
        )
    )
    isolated_db.commit()

    fixtures = data["fixtures"]
    # Rejected old negative fixtures before version bump
    for bad_name in ("expired_access", "wrong_key_signature", "tampered_signature", "invalid_iat_string"):
        bad_tok = _reassemble_fixture_token(fixtures[bad_name])
        assert security.decode_jwt_raw(bad_tok) is None
        res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {bad_tok}"})
        assert res.status_code == 401
        assert res.json()["code"] == api_errors.AUTH_INVALID_TOKEN

    for bad_purpose in ("wrong_purpose_access", "missing_purpose_legacy"):
        tok = _reassemble_fixture_token(fixtures[bad_purpose])
        assert security.decode_access_token(tok) is None
        res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {tok}"})
        assert res.status_code == 401
        assert res.json()["code"] == api_errors.AUTH_INVALID_TOKEN_PURPOSE

    empty_sub_tok = _reassemble_fixture_token(fixtures["invalid_sub_empty"])
    res_empty_sub = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {empty_sub_tok}"})
    assert res_empty_sub.status_code == 401
    assert res_empty_sub.json()["code"] == api_errors.AUTH_INVALID_TOKEN

    wrong_ver_tok = _reassemble_fixture_token(fixtures["wrong_version_access"])
    res_wrong_ver = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {wrong_ver_tok}"})
    assert res_wrong_ver.status_code == 401
    assert res_wrong_ver.json()["code"] == api_errors.AUTH_SESSION_REVOKED

    # Valid legacy change_password JWT completes confirmation and revokes pre-existing valid_access
    change_tok = _reassemble_fixture_token(fixtures["valid_change_password"])
    confirm_res = client.post("/api/v1/auth/change-password-confirm", json={"token": change_tok})
    assert confirm_res.status_code == 200

    isolated_db.refresh(user)
    assert user.token_version == 1

    old_access_tok = _reassemble_fixture_token(fixtures["valid_access"])
    revoked_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {old_access_tok}"})
    assert revoked_res.status_code == 401
    assert revoked_res.json()["code"] == api_errors.AUTH_SESSION_REVOKED


def test_pyjwt_rejects_alg_none_unsupported_algorithms_and_malformed_tokens(isolated_db: Session):
    user = _seed_user(isolated_db, email="alg-check@example.com")
    now = datetime.now(UTC)
    claims = {
        "sub": str(user.id),
        "purpose": security.TOKEN_PURPOSE_ACCESS,
        "ver": 0,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=10)).timestamp()),
    }

    # Unsigned and non-empty-sig alg=none tokens must both fail closed
    alg_none_header = _b64url_encode(json.dumps({"alg": "none", "typ": "JWT"}).encode("utf-8"))
    claims_b64 = _b64url_encode(json.dumps(claims).encode("utf-8"))
    unsigned_none = f"{alg_none_header}.{claims_b64}."
    signed_none = f"{alg_none_header}.{claims_b64}.fakesig"

    # HS384 / HS512 / forged RS256 headers must be rejected by HS256-only allowlist
    hs384_tok = jwt.encode(claims, security.SECRET_KEY, algorithm="HS384")
    hs512_tok = jwt.encode(claims, security.SECRET_KEY, algorithm="HS512")
    rs256_header = _b64url_encode(json.dumps({"alg": "RS256", "typ": "JWT"}).encode("utf-8"))
    rs256_confused = f"{rs256_header}.{claims_b64}.forged"

    malformed_tokens = [
        "",
        "single-segment",
        "two.segments",
        "!!!.not-base64.sig",
        unsigned_none,
        signed_none,
        hs384_tok,
        hs512_tok,
        rs256_confused,
    ]
    for bad in malformed_tokens:
        assert security.decode_jwt_raw(bad) is None
        res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {bad}"})
        assert res.status_code == 401
        assert res.json()["code"] == api_errors.AUTH_INVALID_TOKEN


def test_pyjwt_rejects_missing_and_invalid_claims_and_future_nbf(isolated_db: Session):
    user = _seed_user(isolated_db, email="claims@example.com")
    now = datetime.now(UTC)
    base_iat = int(now.timestamp())
    base_exp = int((now + timedelta(minutes=10)).timestamp())

    raw_invalid_tokens = [
        # Missing exp
        jwt.encode({"sub": str(user.id), "purpose": "access", "ver": 0, "iat": base_iat}, security.SECRET_KEY, algorithm="HS256"),
        # Missing iat
        jwt.encode({"sub": str(user.id), "purpose": "access", "ver": 0, "exp": base_exp}, security.SECRET_KEY, algorithm="HS256"),
        # String iat
        jwt.encode({"sub": str(user.id), "purpose": "access", "ver": 0, "iat": "bad", "exp": base_exp}, security.SECRET_KEY, algorithm="HS256"),
        # Boolean iat
        jwt.encode({"sub": str(user.id), "purpose": "access", "ver": 0, "iat": True, "exp": base_exp}, security.SECRET_KEY, algorithm="HS256"),
        # Boolean exp
        jwt.encode({"sub": str(user.id), "purpose": "access", "ver": 0, "iat": base_iat, "exp": True}, security.SECRET_KEY, algorithm="HS256"),
        # Non-string numeric sub rejected by PyJWT sub validation
        jwt.encode({"sub": 12345, "purpose": "access", "ver": 0, "iat": base_iat, "exp": base_exp}, security.SECRET_KEY, algorithm="HS256"),
        # Future nbf
        jwt.encode(
            {
                "sub": str(user.id),
                "purpose": "access",
                "ver": 0,
                "iat": base_iat,
                "nbf": base_iat + 300,
                "exp": base_exp,
            },
            security.SECRET_KEY,
            algorithm="HS256",
        ),
    ]
    for bad in raw_invalid_tokens:
        assert security.decode_jwt_raw(bad) is None
        res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {bad}"})
        assert res.status_code == 401
        assert res.json()["code"] == api_errors.AUTH_INVALID_TOKEN

    # Missing sub passes raw decode but fails API payload validation
    missing_sub = jwt.encode(
        {"purpose": "access", "ver": 0, "iat": base_iat, "exp": base_exp},
        security.SECRET_KEY,
        algorithm="HS256",
    )
    res_no_sub = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {missing_sub}"})
    assert res_no_sub.status_code == 401
    assert res_no_sub.json()["code"] == api_errors.AUTH_INVALID_TOKEN

    # Missing ver fails revoked session guard
    missing_ver = jwt.encode(
        {"sub": str(user.id), "purpose": "access", "iat": base_iat, "exp": base_exp},
        security.SECRET_KEY,
        algorithm="HS256",
    )
    res_no_ver = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {missing_ver}"})
    assert res_no_ver.status_code == 401
    assert res_no_ver.json()["code"] == api_errors.AUTH_SESSION_REVOKED


def test_account_status_disabled_suspect_rbac_and_reset_token_isolation(isolated_db: Session):
    disabled = _seed_user(isolated_db, email="disabled@example.com", status="disabled")
    suspect = _seed_user(isolated_db, email="suspect@example.com", status="suspect")
    regular = _seed_user(isolated_db, email="regular@example.com", status="active", role="user")
    admin = _seed_user(isolated_db, email="admin-jwt@example.com", status="active", role="admin")

    disabled_tok = security.create_access_token({"sub": str(disabled.id), "ver": 0})
    suspect_tok = security.create_access_token({"sub": str(suspect.id), "ver": 0})
    regular_tok = security.create_access_token({"sub": str(regular.id), "ver": 0})
    admin_tok = security.create_access_token({"sub": str(admin.id), "ver": 0})

    res_dis = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {disabled_tok}"})
    assert res_dis.status_code == 403
    assert res_dis.json()["code"] == api_errors.AUTH_ACCOUNT_INACTIVE

    res_sus = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {suspect_tok}"})
    assert res_sus.status_code == 403
    assert res_sus.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT

    # RBAC checks
    assert (
        client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {regular_tok}"}).status_code
        == 403
    )
    assert (
        client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {admin_tok}"}).status_code
        == 200
    )

    # Reset-password stays strictly opaque-token based and rejects JWTs; opaque reset token stays invalid for JWT routes
    bad_reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": regular_tok, "new_password": "ShouldNotWork1!"},
    )
    assert bad_reset.status_code == 400
    opaque_reset = auth_service.create_password_reset_token(isolated_db, regular.email)
    assert opaque_reset is not None
    assert len(opaque_reset) == 64
    assert "." not in opaque_reset
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {opaque_reset}"}).status_code
        == 401
    )
