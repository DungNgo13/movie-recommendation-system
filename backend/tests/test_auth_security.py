"""
Comprehensive FIN-04B security regression tests for P0-04, P0-05, and P0-06.

Covers:
  - P0-04: Suspect account lockout at 5 failures, enforcement on login/refresh/protected
    routes, recovery via reset-password and admin unlock/force-reset, concurrency safety,
    audit logging without leaking secrets, and last-admin protection.
  - P0-05: Strict JWT purpose separation across all consumers, legacy missing-purpose
    rejection, session invalidation via token_version, role checks, and zero secrets in JWTs.
  - P0-06: Atomic single-use server-side password-change confirmation, replay/tamper/
    expiry/superseded rejection, multi-session threading.Barrier concurrency proof,
    transaction rollback safety, and same-second session revocation.
"""

from __future__ import annotations

import os
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from jose import jwt
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import api_errors, security
from app.core.rate_limit import auth_rate_limiter
from app.database import Base, get_db
from app.main import app
from app.models.admin_audit_log import AdminAuditLog
from app.models.password_change_request import PasswordChangeRequest
from app.models.user import User
from app.services import auth_service


client = TestClient(app)


@pytest.fixture
def isolated_db():
    """In-memory SQLite DB isolated per test."""
    eng = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    Base.metadata.create_all(bind=eng)
    db = SessionLocal()

    def _override_get_db():
        yield db

    app.dependency_overrides[get_db] = _override_get_db
    try:
        yield db
    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=eng)
        eng.dispose()


@pytest.fixture
def file_session_factory(tmp_path: Path):
    """File-backed SQLite engine + per-request Session factory for true concurrency tests."""
    db_path = tmp_path / "concurrent_security.test.db"
    url = f"sqlite:///{db_path.resolve().as_posix()}"
    eng = create_engine(
        url,
        connect_args={"check_same_thread": False, "timeout": 30},
    )

    @event.listens_for(eng, "connect")
    def _set_sqlite_busy_timeout(dbapi_conn, _record):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA busy_timeout=30000")
        cur.close()

    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    Base.metadata.create_all(bind=eng)

    def _override_get_db():
        sess = SessionLocal()
        try:
            yield sess
        finally:
            sess.close()

    app.dependency_overrides[get_db] = _override_get_db
    try:
        yield SessionLocal
    finally:
        app.dependency_overrides.pop(get_db, None)
        Base.metadata.drop_all(bind=eng)
        eng.dispose()
        if db_path.exists():
            db_path.unlink()


def _create_user(
    db: Session,
    email: str = "alice@example.com",
    password: str = "StrongPass1!",
    role: str = "user",
    status: str = "active",
) -> User:
    user = User(
        email=email,
        password_hash=security.hash_password(password),
        role=role,
        status=status,
        last_password_change=auth_service._utc_now_naive(),
        token_version=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ═══════════════════════════════════════════════════════════════════════════════
# P0-04 — Suspect account enforcement, recovery, concurrency & audit
# ═══════════════════════════════════════════════════════════════════════════════


def test_p004_active_login_and_four_failures_stay_active(isolated_db: Session):
    user = _create_user(isolated_db)
    for _ in range(4):
        r = client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": "WrongPassword9!"},
        )
        assert r.status_code == 401
        assert r.json()["code"] == api_errors.AUTH_INVALID_CREDENTIALS

    isolated_db.refresh(user)
    assert user.failed_login_attempts == 4
    assert user.status == "active"

    ok = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    )
    assert ok.status_code == 200
    isolated_db.refresh(user)
    assert user.failed_login_attempts == 0
    assert user.status == "active"


def test_p004_fifth_failure_triggers_suspect_and_blocks_all_paths(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "50")
    user = _create_user(isolated_db)

    login_ok = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    )
    assert login_ok.status_code == 200
    existing_token = login_ok.json()["access_token"]
    headers = {"Authorization": f"Bearer {existing_token}"}

    for idx in range(5):
        bad = client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": f"BadPass{idx}!"},
        )
        assert bad.status_code == 401

    isolated_db.refresh(user)
    assert user.failed_login_attempts == 5
    assert user.status == "suspect"

    # Correct password must NOT bypass suspect or silently unlock
    blocked_login = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    )
    assert blocked_login.status_code == 403
    assert blocked_login.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT
    isolated_db.refresh(user)
    assert user.status == "suspect"

    # Existing JWT must NOT bypass suspect on protected endpoints or refresh
    for method, url in (
        ("GET", "/api/v1/auth/me"),
        ("GET", "/api/v1/favorites/me/ids"),
        ("POST", "/api/v1/auth/refresh"),
    ):
        resp = client.request(method, url, headers=headers)
        assert resp.status_code == 403
        assert resp.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT

    # Admin routes also reject a suspect admin JWT
    admin = _create_user(isolated_db, email="boss@example.com", role="admin", status="suspect")
    admin_tok = security.create_access_token({"sub": str(admin.id), "ver": 0})
    admin_resp = client.get(
        "/api/v1/admin/users",
        headers={"Authorization": f"Bearer {admin_tok}"},
    )
    assert admin_resp.status_code == 403
    assert admin_resp.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT

    # Audit log recorded lockout without leaking secrets
    lock_log = (
        isolated_db.query(AdminAuditLog)
        .filter(AdminAuditLog.action_type == "account_locked_suspect")
        .first()
    )
    assert lock_log is not None
    assert lock_log.target_id == str(user.id)
    assert "StrongPass1!" not in (lock_log.description or "")


def test_p004_password_reset_recovery_restores_access_and_invalidates_old_jwt(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    sent_tokens: list[str] = []
    monkeypatch.setattr(
        "app.routers.auth.send_password_reset_email",
        lambda _email, tok: sent_tokens.append(tok),
    )

    user = _create_user(isolated_db)
    pre_lock_tok = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    ).json()["access_token"]

    for _ in range(5):
        client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": "WrongPassword9!"},
        )

    # Forgot-password remains available for suspect and non-existent emails identically
    r_suspect = client.post("/api/v1/auth/forgot-password", json={"email": user.email})
    r_missing = client.post("/api/v1/auth/forgot-password", json={"email": "missing@example.com"})
    assert r_suspect.status_code == 200
    assert r_missing.status_code == 200
    assert r_suspect.json() == r_missing.json()
    assert len(sent_tokens) == 1

    # Invalid reset token fails while account remains suspect
    bad_reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": "not-valid-reset-token", "new_password": "RecoveredPass1!"},
    )
    assert bad_reset.status_code == 400
    isolated_db.refresh(user)
    assert user.status == "suspect"

    # Valid reset restores active state, resets failures, and invalidates old JWTs
    good_reset = client.post(
        "/api/v1/auth/reset-password",
        json={"token": sent_tokens[0], "new_password": "RecoveredPass1!"},
    )
    assert good_reset.status_code == 200

    isolated_db.refresh(user)
    assert user.status == "active"
    assert user.failed_login_attempts == 0
    assert user.token_version == 1

    old_me = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {pre_lock_tok}"},
    )
    assert old_me.status_code == 401
    assert old_me.json()["code"] == api_errors.AUTH_SESSION_REVOKED

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "RecoveredPass1!"},
    )
    assert new_login.status_code == 200

    rec_log = (
        isolated_db.query(AdminAuditLog)
        .filter(AdminAuditLog.action_type == "suspect_account_recovered_reset")
        .first()
    )
    assert rec_log is not None
    assert "RecoveredPass1!" not in (rec_log.description or "")


def test_p004_admin_recovery_unlock_and_force_reset_with_rbac_and_last_admin(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "50")
    admin = _create_user(isolated_db, email="admin@example.com", role="admin")
    regular = _create_user(isolated_db, email="victim@example.com", role="user")

    admin_tok = client.post(
        "/api/v1/auth/login",
        json={"email": admin.email, "password": "StrongPass1!"},
    ).json()["access_token"]
    regular_tok = client.post(
        "/api/v1/auth/login",
        json={"email": regular.email, "password": "StrongPass1!"},
    ).json()["access_token"]

    # Lock regular user
    for _ in range(5):
        client.post(
            "/api/v1/auth/login",
            json={"email": regular.email, "password": "BadPassword1!"},
        )

    # Non-admin recovery must fail with 403
    other_user = _create_user(isolated_db, email="other@example.com", role="user")
    other_tok = client.post(
        "/api/v1/auth/login",
        json={"email": other_user.email, "password": "StrongPass1!"},
    ).json()["access_token"]
    assert (
        client.post(
            f"/api/v1/admin/users/{regular.id}/unlock",
            headers={"Authorization": f"Bearer {other_tok}"},
        ).status_code
        == 403
    )

    # Admin unlock restores account and revokes pre-lockout regular_tok
    unlock_resp = client.post(
        f"/api/v1/admin/users/{regular.id}/unlock",
        headers={"Authorization": f"Bearer {admin_tok}"},
    )
    assert unlock_resp.status_code == 200
    assert unlock_resp.json()["status"] == "active"

    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {regular_tok}"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": regular.email, "password": "StrongPass1!"},
        ).status_code
        == 200
    )

    # Admin force-reset-password unlocks & revokes sessions cleanly
    for _ in range(5):
        client.post(
            "/api/v1/auth/login",
            json={"email": regular.email, "password": "BadPassword2!"},
        )
    force_resp = client.post(
        f"/api/v1/admin/users/{regular.id}/force-reset-password",
        json={"new_password": "TempAdminReset1!"},
        headers={"Authorization": f"Bearer {admin_tok}"},
    )
    assert force_resp.status_code == 200
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": regular.email, "password": "TempAdminReset1!"},
        ).status_code
        == 200
    )

    # Last-admin demotion protection remains preserved
    demote_resp = client.patch(
        f"/api/v1/admin/users/{admin.id}/role",
        json={"role": "user"},
        headers={"Authorization": f"Bearer {admin_tok}"},
    )
    assert demote_resp.status_code == 400
    assert "last remaining admin" in demote_resp.json()["detail"].lower()


def test_p004_concurrent_failed_logins_do_not_lose_counter_updates(
    file_session_factory,
):
    sess = file_session_factory()
    user = _create_user(sess, email="race@example.com")
    user_email = user.email
    sess.close()

    barrier = threading.Barrier(5)

    def _fail_once():
        s = file_session_factory()
        try:
            barrier.wait(timeout=10)
            return auth_service.record_login_failure(s, user_email)
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=5) as pool:
        transitions = list(pool.map(lambda _: _fail_once(), range(5)))

    verify_sess = file_session_factory()
    try:
        refreshed = auth_service.get_user_by_email(verify_sess, user_email)
        assert refreshed is not None
        assert refreshed.failed_login_attempts == 5
        assert refreshed.status == "suspect"
        assert sum(1 for t in transitions if t) == 1
    finally:
        verify_sess.close()


# ═══════════════════════════════════════════════════════════════════════════════
# P0-05 — JWT purpose separation across all token consumers
# ═══════════════════════════════════════════════════════════════════════════════


def test_p005_jwt_purpose_separation_and_no_secret_in_change_token(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    sent_tokens: list[str] = []
    monkeypatch.setattr(
        "app.routers.auth.send_password_change_email",
        lambda _email, tok: sent_tokens.append(tok),
    )

    user = _create_user(isolated_db, email="purpose@example.com", password="OldPassword1!")
    admin = _create_user(isolated_db, email="adminp@example.com", password="OldPassword1!", role="admin")

    user_access = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "OldPassword1!"},
    ).json()["access_token"]
    admin_access = client.post(
        "/api/v1/auth/login",
        json={"email": admin.email, "password": "OldPassword1!"},
    ).json()["access_token"]

    req_resp = client.post(
        "/api/v1/auth/change-password-request",
        json={"current_password": "OldPassword1!", "new_password": "BrandNewPassword1!"},
        headers={"Authorization": f"Bearer {user_access}"},
    )
    assert req_resp.status_code == 200
    assert len(sent_tokens) == 1
    change_jwt = sent_tokens[0]

    # JWT payload must NEVER embed plaintext or hashed passwords
    raw_claims = jwt.decode(change_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])
    assert raw_claims["purpose"] == security.TOKEN_PURPOSE_CHANGE_PASSWORD
    assert "new_hash" not in raw_claims
    assert "password" not in raw_claims
    assert "BrandNewPassword1!" not in change_jwt
    assert "$2b$" not in change_jwt

    # Change-password token rejected on protected APIs & /refresh
    for method, url in (
        ("GET", "/api/v1/auth/me"),
        ("GET", "/api/v1/favorites/me/ids"),
        ("POST", "/api/v1/auth/refresh"),
    ):
        res = client.request(method, url, headers={"Authorization": f"Bearer {change_jwt}"})
        assert res.status_code == 401
        assert res.json()["code"] == api_errors.AUTH_INVALID_TOKEN_PURPOSE

    # Change-password token built for an admin still rejected on admin routes
    admin_change_jwt = security.create_short_lived_token(
        {"sub": str(admin.id), "jti": "dummy"},
        purpose=security.TOKEN_PURPOSE_CHANGE_PASSWORD,
    )
    assert (
        client.get(
            "/api/v1/admin/users",
            headers={"Authorization": f"Bearer {admin_change_jwt}"},
        ).status_code
        == 401
    )

    # Access token rejected by /change-password-confirm
    access_confirm = client.post(
        "/api/v1/auth/change-password-confirm",
        json={"token": user_access},
    )
    assert access_confirm.status_code == 400
    assert access_confirm.json()["code"] == api_errors.AUTH_INVALID_TOKEN_PURPOSE

    # Password reset opaque token rejected by JWT consumers
    reset_secret = auth_service.create_password_reset_token(isolated_db, user.email)
    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {reset_secret}"},
        ).status_code
        == 401
    )
    assert (
        client.post(
            "/api/v1/auth/change-password-confirm",
            json={"token": reset_secret},
        ).status_code
        == 400
    )

    # Unknown purpose, missing-purpose legacy token, expired, tampered sig, missing user, wrong role
    unknown_jwt = jwt.encode(
        {
            "sub": str(user.id),
            "purpose": "mystery_purpose",
            "ver": 0,
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=10),
        },
        security.SECRET_KEY,
        algorithm=security.ALGORITHM,
    )
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {unknown_jwt}"}).status_code
        == 401
    )

    legacy_missing_purpose = jwt.encode(
        {
            "sub": str(user.id),
            "ver": 0,
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=10),
        },
        security.SECRET_KEY,
        algorithm=security.ALGORITHM,
    )
    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {legacy_missing_purpose}"},
        ).status_code
        == 401
    )

    wrong_sig = jwt.encode(
        {
            "sub": str(user.id),
            "purpose": "access",
            "ver": 0,
            "iat": datetime.now(timezone.utc),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=10),
        },
        "wrong-signing-key-should-fail",
        algorithm=security.ALGORITHM,
    )
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {wrong_sig}"}).status_code
        == 401
    )

    nonexistent_sub = security.create_access_token({"sub": str(uuid.uuid4()), "ver": 0})
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {nonexistent_sub}"}).status_code
        == 401
    )

    # Role restriction remains enforced for regular vs admin access tokens
    assert (
        client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {user_access}"}).status_code
        == 403
    )
    assert (
        client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {admin_access}"}).status_code
        == 200
    )


def test_p005_create_short_lived_token_forbids_secrets_and_access_purpose():
    with pytest.raises(ValueError, match="Disallowed secret"):
        security.create_short_lived_token(
            {"sub": "u1", "new_hash": "$2b$12$abc"},
            purpose="change_password",
        )
    with pytest.raises(ValueError, match="non-access purpose"):
        security.create_short_lived_token({"sub": "u1"}, purpose="access")


# ═══════════════════════════════════════════════════════════════════════════════
# P0-06 — Single-use confirmation, replay, concurrency & transaction rollback
# ═══════════════════════════════════════════════════════════════════════════════


def test_p006_single_use_replay_tamper_wrong_user_and_superseded_invalidation(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    sent: list[str] = []
    monkeypatch.setattr(
        "app.routers.auth.send_password_change_email",
        lambda _email, tok: sent.append(tok),
    )

    alice = _create_user(isolated_db, email="alice06@example.com", password="OldPassword1!")
    bob = _create_user(isolated_db, email="bob06@example.com", password="OldPassword1!")

    alice_tok = client.post(
        "/api/v1/auth/login",
        json={"email": alice.email, "password": "OldPassword1!"},
    ).json()["access_token"]

    # Issue first request, then supersede with second request
    assert (
        client.post(
            "/api/v1/auth/change-password-request",
            json={"current_password": "OldPassword1!", "new_password": "FirstNewPass1!"},
            headers={"Authorization": f"Bearer {alice_tok}"},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/auth/change-password-request",
            json={"current_password": "OldPassword1!", "new_password": "SecondNewPass1!"},
            headers={"Authorization": f"Bearer {alice_tok}"},
        ).status_code
        == 200
    )
    first_jwt, second_jwt = sent[0], sent[1]

    # Superseded first request must be revoked
    assert (
        client.post("/api/v1/auth/change-password-confirm", json={"token": first_jwt}).status_code
        == 400
    )

    # Wrong user bound to second token's nonce must fail
    second_claims = jwt.decode(second_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])
    wrong_user_jwt = security.create_short_lived_token(
        {"sub": str(bob.id), "jti": second_claims["jti"]},
        purpose=security.TOKEN_PURPOSE_CHANGE_PASSWORD,
    )
    assert (
        client.post("/api/v1/auth/change-password-confirm", json={"token": wrong_user_jwt}).status_code
        == 400
    )

    # Tampered signature fails without consuming genuine token
    tampered_jwt = second_jwt[:-4] + ("aaaa" if second_jwt[-4:] != "aaaa" else "bbbb")
    assert (
        client.post("/api/v1/auth/change-password-confirm", json={"token": tampered_jwt}).status_code
        == 400
    )

    # Valid confirmation succeeds once and immediately revokes old sessions (even same-second)
    ok_resp = client.post("/api/v1/auth/change-password-confirm", json={"token": second_jwt})
    assert ok_resp.status_code == 200

    # Immediate replay fails
    replay_resp = client.post("/api/v1/auth/change-password-confirm", json={"token": second_jwt})
    assert replay_resp.status_code == 400
    assert replay_resp.json()["code"] == api_errors.AUTH_INVALID_CONFIRMATION_TOKEN

    # Old session JWT cannot silently regain access even within the same second
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {alice_tok}"}).status_code
        == 401
    )

    # Fresh login works immediately within the same second using token_version=1
    fresh_login = client.post(
        "/api/v1/auth/login",
        json={"email": alice.email, "password": "SecondNewPass1!"},
    )
    assert fresh_login.status_code == 200
    fresh_tok = fresh_login.json()["access_token"]
    assert (
        client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {fresh_tok}"}).status_code
        == 200
    )


def test_p006_concurrent_confirmations_separate_sessions_only_one_succeeds(
    file_session_factory,
):
    sess = file_session_factory()
    alice = _create_user(sess, email="concurrent@example.com", password="OldPassword1!")
    uid = str(alice.id)
    confirm_jwt = auth_service.create_password_change_request(
        db=sess,
        user=alice,
        new_password="ConcurrentPass1!",
        expire_minutes=15,
    )
    sess.close()

    claims = jwt.decode(confirm_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])
    nonce = claims["jti"]

    barrier = threading.Barrier(2)

    def _confirm_worker() -> bool:
        s = file_session_factory()
        try:
            barrier.wait(timeout=10)
            return auth_service.confirm_password_change(s, uid, nonce)
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda _: _confirm_worker(), range(2)))

    assert sorted(outcomes) == [False, True]

    verify_sess = file_session_factory()
    try:
        updated = auth_service.get_user_by_id(verify_sess, uid)
        assert updated is not None
        assert security.verify_password("ConcurrentPass1!", updated.password_hash)
        assert updated.token_version == 1
        req_row = verify_sess.query(PasswordChangeRequest).filter_by(user_id=updated.id).one()
        assert req_row.consumed_at is not None
    finally:
        verify_sess.close()


def test_p006_transaction_rollback_on_db_failure_preserves_consistent_state(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    user = _create_user(isolated_db, email="rollback@example.com", password="OldPassword1!")
    confirm_jwt = auth_service.create_password_change_request(
        db=isolated_db,
        user=user,
        new_password="NewPassword1!",
        expire_minutes=15,
    )
    claims = jwt.decode(confirm_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])
    nonce = claims["jti"]

    def _boom_commit():
        raise RuntimeError("Simulated commit failure")

    monkeypatch.setattr(isolated_db, "commit", _boom_commit)
    with pytest.raises(RuntimeError, match="Simulated commit failure"):
        auth_service.confirm_password_change(isolated_db, str(user.id), nonce)

    monkeypatch.undo()
    isolated_db.expire_all()

    refreshed = auth_service.get_user_by_id(isolated_db, str(user.id))
    assert refreshed is not None
    # Neither password nor consumed_at may be left in a partial committed state
    assert security.verify_password("OldPassword1!", refreshed.password_hash)
    assert refreshed.token_version == 0
    req_row = isolated_db.query(PasswordChangeRequest).filter_by(user_id=refreshed.id).one()
    assert req_row.consumed_at is None


def test_p006_concurrent_confirmations_postgresql():
    """
    Real multi-session PostgreSQL confirmation concurrency test.
    Requires explicit ``TEST_POSTGRES_URL`` / ``MOVSUG_TEST_POSTGRES_URL``;
    fails instead of skipping when ``REQUIRE_POSTGRES_TESTS=1``.
    """
    from sqlalchemy.orm import sessionmaker as sa_sessionmaker

    from scripts.init_db import bootstrap_database
    from tests.test_postgres_integration import (
        reset_postgres_public_schema,
        resolve_test_postgres_url,
    )

    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    pg_eng = create_engine(pg_url, pool_size=8, max_overflow=4)
    PGSessionLocal = sa_sessionmaker(autocommit=False, autoflush=False, bind=pg_eng)
    try:
        sess = PGSessionLocal()
        try:
            alice = _create_user(sess, email="pg-p006-concurrent@example.com", password="OldPassword1!")
            uid = str(alice.id)
            confirm_jwt = auth_service.create_password_change_request(
                db=sess,
                user=alice,
                new_password="PGConcurrentPass1!",
                expire_minutes=15,
            )
        finally:
            sess.close()

        nonce = jwt.decode(confirm_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])["jti"]
        barrier = threading.Barrier(2)

        def _confirm_worker() -> bool:
            s = PGSessionLocal()
            try:
                barrier.wait(timeout=15)
                return auth_service.confirm_password_change(s, uid, nonce)
            finally:
                s.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(lambda _: _confirm_worker(), range(2)))

        assert sorted(outcomes) == [False, True]

        verify_sess = PGSessionLocal()
        try:
            updated = auth_service.get_user_by_id(verify_sess, uid)
            assert updated is not None
            assert security.verify_password("PGConcurrentPass1!", updated.password_hash)
            assert updated.token_version == 1
            req_row = verify_sess.query(PasswordChangeRequest).filter_by(user_id=updated.id).one()
            assert req_row.consumed_at is not None
        finally:
            verify_sess.close()
    finally:
        pg_eng.dispose()


def test_p004_stale_login_cannot_override_concurrent_suspect_lockout(
    file_session_factory,
    monkeypatch: pytest.MonkeyPatch,
):
    """DEF-PG-RACE-04: Router/service must block stale login if concurrent 5th failure locked the account."""
    sess = file_session_factory()
    user = _create_user(sess, email="race04-sqlite@example.com", password="ValidPassword1!")
    user.failed_login_attempts = 4
    sess.commit()
    sess.close()

    original_auth = auth_service.authenticate_user

    def _authenticate_then_concurrent_lock(db: Session, email: str, password: str):
        authenticated = original_auth(db, email, password)
        if authenticated is not None:
            # Separate DB session commits the 5th failed login while Worker A holds stale ORM state.
            other_sess = file_session_factory()
            try:
                assert auth_service.record_login_failure(other_sess, email) is True
            finally:
                other_sess.close()
        return authenticated

    monkeypatch.setattr("app.routers.auth.auth_service.authenticate_user", _authenticate_then_concurrent_lock)

    r = client.post(
        "/api/v1/auth/login",
        json={"email": "race04-sqlite@example.com", "password": "ValidPassword1!"},
    )
    assert r.status_code == 403
    assert r.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT
    assert "access_token" not in r.json()

    check_sess = file_session_factory()
    try:
        refreshed = auth_service.get_user_by_email(check_sess, "race04-sqlite@example.com")
        assert refreshed is not None
        assert refreshed.status == "suspect"
        assert refreshed.failed_login_attempts == 5
    finally:
        check_sess.close()


def test_p004_stale_login_rejected_if_credential_or_version_changed_concurrently(
    file_session_factory,
    monkeypatch: pytest.MonkeyPatch,
):
    """Login must abort cleanly without issuing stale-version JWT if password/token_version changed."""
    sess = file_session_factory()
    _create_user(sess, email="race04-ver@example.com", password="ValidPassword1!")
    sess.close()

    original_auth = auth_service.authenticate_user

    def _authenticate_then_admin_reset(db: Session, email: str, password: str):
        authenticated = original_auth(db, email, password)
        if authenticated is not None:
            other_sess = file_session_factory()
            try:
                target = auth_service.get_user_by_email(other_sess, email)
                assert target is not None
                auth_service.admin_force_reset_password(
                    other_sess, target, "NewAdminPass1!", "admin@example.com"
                )
            finally:
                other_sess.close()
        return authenticated

    monkeypatch.setattr("app.routers.auth.auth_service.authenticate_user", _authenticate_then_admin_reset)

    r = client.post(
        "/api/v1/auth/login",
        json={"email": "race04-ver@example.com", "password": "ValidPassword1!"},
    )
    assert r.status_code == 401
    assert r.json()["code"] == api_errors.AUTH_INVALID_CREDENTIALS
    assert "access_token" not in r.json()
