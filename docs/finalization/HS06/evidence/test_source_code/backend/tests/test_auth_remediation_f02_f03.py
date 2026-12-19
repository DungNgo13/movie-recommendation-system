"""Targeted regression tests for F-02 (reset token digest) and F-03 (suspect/inactive password oracle)."""

from __future__ import annotations

import secrets
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

_BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from app.core import api_errors, security  # noqa: E402
from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.user import User  # noqa: E402
from app.services import auth_service  # noqa: E402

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
    """File-backed SQLite engine + per-thread Session factory for concurrency tests."""
    db_path = tmp_path / "f02_concurrent_reset.db"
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
    email: str = "f02-user@example.com",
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


def test_f02_reset_token_stored_only_as_sha256_digest(isolated_db: Session):
    user = _create_user(isolated_db)
    raw = auth_service.create_password_reset_token(isolated_db, user.email)
    assert raw is not None
    isolated_db.refresh(user)

    assert user.password_reset_token == security.hash_token_value(raw)
    assert user.password_reset_token != raw
    assert len(user.password_reset_token) == 64


def test_f02_valid_reset_succeeds_and_revokes_old_access_token(isolated_db: Session):
    user = _create_user(isolated_db)
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    )
    assert login_res.status_code == 200
    old_token = login_res.json()["access_token"]

    raw = auth_service.create_password_reset_token(isolated_db, user.email)
    assert raw is not None

    reset_res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": raw, "new_password": "RecoveredPass1!"},
    )
    assert reset_res.status_code == 200

    assert (
        client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {old_token}"},
        ).status_code
        == 401
    )

    isolated_db.refresh(user)
    assert user.password_reset_token is None
    assert user.token_version == 1

    new_login = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "RecoveredPass1!"},
    )
    assert new_login.status_code == 200


def test_f02_invalid_expired_consumed_and_digest_tokens_fail(isolated_db: Session):
    user = _create_user(isolated_db)

    # Random invalid token
    r_bad = client.post(
        "/api/v1/auth/reset-password",
        json={"token": secrets.token_hex(32), "new_password": "RecoveredPass1!"},
    )
    assert r_bad.status_code == 400

    # Submitting the stored digest directly must fail (double-hash mismatch)
    raw = auth_service.create_password_reset_token(isolated_db, user.email)
    assert raw is not None
    isolated_db.refresh(user)
    stored_digest = user.password_reset_token
    assert stored_digest is not None

    r_digest = client.post(
        "/api/v1/auth/reset-password",
        json={"token": stored_digest, "new_password": "RecoveredPass1!"},
    )
    assert r_digest.status_code == 400

    # Consuming with raw succeeds once, then replay fails
    assert (
        client.post(
            "/api/v1/auth/reset-password",
            json={"token": raw, "new_password": "RecoveredPass1!"},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/auth/reset-password",
            json={"token": raw, "new_password": "AnotherPass1!"},
        ).status_code
        == 400
    )

    # Expired token fails and clears stored digest
    raw2 = auth_service.create_password_reset_token(isolated_db, user.email)
    assert raw2 is not None
    isolated_db.refresh(user)
    user.password_reset_expires = datetime.now(UTC).replace(tzinfo=None) - timedelta(minutes=5)
    isolated_db.commit()

    assert (
        client.post(
            "/api/v1/auth/reset-password",
            json={"token": raw2, "new_password": "ExpiredPass1!"},
        ).status_code
        == 400
    )
    isolated_db.refresh(user)
    assert user.password_reset_token is None


def test_f02_legacy_plaintext_reset_token_is_safely_rejected(isolated_db: Session):
    user = _create_user(isolated_db)
    legacy_raw = secrets.token_hex(32)
    user.password_reset_token = legacy_raw
    user.password_reset_expires = datetime.now(UTC).replace(tzinfo=None) + timedelta(minutes=30)
    isolated_db.commit()

    res = client.post(
        "/api/v1/auth/reset-password",
        json={"token": legacy_raw, "new_password": "ShouldNotWork1!"},
    )
    assert res.status_code == 400

    isolated_db.refresh(user)
    assert user.token_version == 0
    assert security.verify_password("StrongPass1!", user.password_hash)


def test_f02_concurrent_reset_single_use_sqlite(file_session_factory):
    sess = file_session_factory()
    user = _create_user(sess, email="race-reset@example.com")
    uid = str(user.id)
    raw = auth_service.create_password_reset_token(sess, user.email)
    assert raw is not None
    sess.close()

    barrier = threading.Barrier(2)

    def _worker() -> bool:
        s = file_session_factory()
        try:
            barrier.wait(timeout=10)
            return auth_service.reset_password(s, raw, "ConcurrentReset1!")
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda _: _worker(), range(2)))

    assert outcomes.count(True) == 1
    assert outcomes.count(False) == 1

    verify_sess = file_session_factory()
    try:
        refreshed = auth_service.get_user_by_id(verify_sess, uid)
        assert refreshed is not None
        assert refreshed.token_version == 1
        assert refreshed.password_reset_token is None
        assert security.verify_password("ConcurrentReset1!", refreshed.password_hash)
    finally:
        verify_sess.close()


def test_f03_suspect_account_response_independent_of_password(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "50")
    user = _create_user(isolated_db, email="suspect-oracle@example.com")

    for idx in range(5):
        r = client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": f"WrongPass{idx}!"},
        )
        assert r.status_code == 401

    isolated_db.refresh(user)
    assert user.status == "suspect"

    resp_correct = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    )
    resp_wrong = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "DefinitelyWrong9!"},
    )

    assert resp_correct.status_code == 403
    assert resp_wrong.status_code == 403
    assert resp_correct.json() == resp_wrong.json()
    assert resp_correct.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT

    isolated_db.refresh(user)
    assert user.status == "suspect"


def test_f03_inactive_account_response_independent_of_password(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "50")
    user = _create_user(isolated_db, email="disabled-oracle@example.com", status="disabled")

    resp_correct = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    )
    resp_wrong = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "WrongPassword9!"},
    )

    assert resp_correct.status_code == 403
    assert resp_wrong.status_code == 403
    assert resp_correct.json() == resp_wrong.json()
    assert resp_correct.json()["code"] == api_errors.AUTH_ACCOUNT_INACTIVE


def test_f03_lockout_and_recovery_still_work(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "50")
    sent_tokens: list[str] = []
    monkeypatch.setattr(
        "app.routers.auth.send_password_reset_email",
        lambda _email, tok: sent_tokens.append(tok),
    )

    admin = _create_user(isolated_db, email="admin-rec@example.com", role="admin")
    user = _create_user(isolated_db, email="recover-flow@example.com")
    admin_tok = client.post(
        "/api/v1/auth/login",
        json={"email": admin.email, "password": "StrongPass1!"},
    ).json()["access_token"]

    # 4 failures keep account active
    for idx in range(4):
        assert (
            client.post(
                "/api/v1/auth/login",
                json={"email": user.email, "password": f"Bad{idx}!"},
            ).status_code
            == 401
        )
    isolated_db.refresh(user)
    assert user.status == "active"

    # 5th failure transitions to suspect
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": "Bad4!"},
        ).status_code
        == 401
    )
    isolated_db.refresh(user)
    assert user.status == "suspect"

    # Recovery via forgot-password -> reset-password
    assert client.post("/api/v1/auth/forgot-password", json={"email": user.email}).status_code == 200
    assert len(sent_tokens) == 1
    assert (
        client.post(
            "/api/v1/auth/reset-password",
            json={"token": sent_tokens[0], "new_password": "RecoveredPass1!"},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": "RecoveredPass1!"},
        ).status_code
        == 200
    )

    # Lock again and verify admin unlock recovery works
    for idx in range(5):
        client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": f"LockAgain{idx}!"},
        )
    isolated_db.refresh(user)
    assert user.status == "suspect"

    unlock_resp = client.post(
        f"/api/v1/admin/users/{user.id}/unlock",
        headers={"Authorization": f"Bearer {admin_tok}"},
    )
    assert unlock_resp.status_code == 200
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": "RecoveredPass1!"},
        ).status_code
        == 200
    )
