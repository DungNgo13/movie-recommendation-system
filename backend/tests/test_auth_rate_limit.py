"""
FIN-04B tests for P0-07 sliding-window auth rate limiting and trusted proxy handling.
"""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import api_errors, security
from app.core.rate_limit import (
    SlidingWindowRateLimiter,
    auth_rate_limiter,
    extract_client_ip,
)
from app.database import Base, get_db
from app.main import app
from app.models.user import User


client = TestClient(app)


class _FakeClock:
    def __init__(self, initial: float = 1_000.0) -> None:
        self.now = initial

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


@pytest.fixture
def isolated_db():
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


def _seed_user(db: Session, email: str = "rl@example.com") -> User:
    u = User(
        email=email,
        password_hash=security.hash_password("StrongPass1!"),
        role="user",
        status="active",
        token_version=0,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    return u


def test_p007_login_rate_limit_threshold_429_and_retry_after(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "3")
    monkeypatch.setenv("RATE_LIMIT_LOGIN_WINDOW", "60")
    user = _seed_user(isolated_db)

    for _ in range(3):
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": "StrongPass1!"},
        )
        assert resp.status_code == 200

    blocked = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    )
    assert blocked.status_code == 429
    assert blocked.json()["code"] == api_errors.AUTH_RATE_LIMITED
    retry_after = int(blocked.headers["Retry-After"])
    assert 1 <= retry_after <= 60


def test_p007_sliding_window_resets_and_cleans_up_expired_and_bounded_keys():
    clock = _FakeClock()
    limiter = SlidingWindowRateLimiter(max_keys=3, clock=clock)

    assert limiter.check_and_record("login_ip", "1.1.1.1", 2, 10) == (True, 0)
    assert limiter.check_and_record("login_ip", "1.1.1.1", 2, 10) == (True, 0)
    allowed, retry = limiter.check_and_record("login_ip", "1.1.1.1", 2, 10)
    assert allowed is False
    assert retry == 10

    # Advancing beyond window resets cleanly
    clock.advance(10.1)
    assert limiter.check_and_record("login_ip", "1.1.1.1", 2, 10) == (True, 0)

    # Bounded max_keys eviction
    clock.advance(1.0)
    limiter.check_and_record("login_ip", "2.2.2.2", 5, 60)
    clock.advance(1.0)
    limiter.check_and_record("login_ip", "3.3.3.3", 5, 60)
    clock.advance(1.0)
    limiter.check_and_record("login_ip", "4.4.4.4", 5, 60)
    assert limiter.active_key_count() == 3

    # Expired cleanup frees all keys
    clock.advance(100.0)
    removed = limiter.cleanup_expired()
    assert removed == 3
    assert limiter.active_key_count() == 0


def test_p007_endpoint_and_client_ip_isolation(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("TRUSTED_PROXIES", "127.0.0.1,::1,testclient")
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "2")
    monkeypatch.setenv("RATE_LIMIT_REGISTER_MAX", "2")
    _seed_user(isolated_db, "iso@example.com")

    # Exhaust login limit for IP-A (203.0.113.10)
    for _ in range(2):
        assert (
            client.post(
                "/api/v1/auth/login",
                json={"email": "iso@example.com", "password": "StrongPass1!"},
                headers={"X-Forwarded-For": "203.0.113.10"},
            ).status_code
            == 200
        )
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "iso@example.com", "password": "StrongPass1!"},
            headers={"X-Forwarded-For": "203.0.113.10"},
        ).status_code
        == 429
    )

    # Independent IP-B (203.0.113.20) still succeeds
    assert (
        client.post(
            "/api/v1/auth/login",
            json={"email": "iso@example.com", "password": "StrongPass1!"},
            headers={"X-Forwarded-For": "203.0.113.20"},
        ).status_code
        == 200
    )

    # Independent /register endpoint for IP-A still succeeds
    assert (
        client.post(
            "/api/v1/auth/register",
            json={"email": "newiso@example.com", "password": "StrongPass1!"},
            headers={"X-Forwarded-For": "203.0.113.10"},
        ).status_code
        == 201
    )


def test_p007_forgot_password_account_limit_prevents_enumeration(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("TRUSTED_PROXIES", "127.0.0.1,::1,testclient")
    monkeypatch.setenv("RATE_LIMIT_FORGOT_IP_MAX", "50")
    monkeypatch.setenv("RATE_LIMIT_FORGOT_ACCOUNT_MAX", "3")
    monkeypatch.setattr("app.routers.auth.send_password_reset_email", lambda *_a: None)
    _seed_user(isolated_db, "exists@example.com")

    # Identical 200 then 429 behavior for existing AND non-existing emails across distinct IPs
    for email in ("exists@example.com", "absent@example.com"):
        for idx in range(3):
            r = client.post(
                "/api/v1/auth/forgot-password",
                json={"email": email},
                headers={"X-Forwarded-For": f"198.51.100.{idx + 10}"},
            )
            assert r.status_code == 200
        blocked = client.post(
            "/api/v1/auth/forgot-password",
            json={"email": email},
            headers={"X-Forwarded-For": "198.51.100.99"},
        )
        assert blocked.status_code == 429
        assert blocked.json()["code"] == api_errors.AUTH_RATE_LIMITED


def test_p007_untrusted_proxy_headers_cannot_bypass_rate_limit_or_spoof_ip(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    # Default TRUSTED_PROXIES='127.0.0.1,::1' does NOT trust 'testclient'
    monkeypatch.setenv("TRUSTED_PROXIES", "127.0.0.1,::1")
    monkeypatch.setenv("RATE_LIMIT_LOGIN_MAX", "2")
    user = _seed_user(isolated_db, "spoof@example.com")

    for fake_ip in ("198.51.100.1", "198.51.100.2"):
        r = client.post(
            "/api/v1/auth/login",
            json={"email": user.email, "password": "StrongPass1!"},
            headers={"X-Forwarded-For": fake_ip, "X-Real-IP": fake_ip},
        )
        assert r.status_code == 200

    # Untrusted X-Forwarded-For must NOT store spoofed IP
    isolated_db.refresh(user)
    assert user.last_login_ip == "testclient"

    # Changing X-Forwarded-For on the 3rd request MUST still hit 429 for peer 'testclient'
    r3 = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
        headers={"X-Forwarded-For": "198.51.100.3", "X-Real-IP": "198.51.100.3"},
    )
    assert r3.status_code == 429


def test_p007_trusted_proxy_parses_xff_right_to_left_preventing_left_spoof(
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("TRUSTED_PROXIES", "127.0.0.1,::1")

    class _Client:
        host = "127.0.0.1"

    class _Req:
        client = _Client()
        # Client spoofed 1.2.3.4 on the left; Nginx appended real peer 203.0.113.77 and internal hop 10.0.0.5
        headers = {"X-Forwarded-For": "1.2.3.4, 203.0.113.77, 10.0.0.5"}

    assert extract_client_ip(_Req()) == "203.0.113.77"  # type: ignore[arg-type]


def test_p007_change_password_request_and_reset_and_confirm_rate_limits(
    isolated_db: Session,
    monkeypatch: pytest.MonkeyPatch,
):
    monkeypatch.setenv("RATE_LIMIT_CHANGE_PWD_REQ_MAX", "2")
    monkeypatch.setenv("RATE_LIMIT_RESET_MAX", "2")
    monkeypatch.setenv("RATE_LIMIT_CHANGE_PWD_CONFIRM_MAX", "2")
    monkeypatch.setattr("app.routers.auth.send_password_change_email", lambda *_a: None)

    user = _seed_user(isolated_db, "chgrl@example.com")
    tok = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": "StrongPass1!"},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {tok}"}

    for _ in range(2):
        assert (
            client.post(
                "/api/v1/auth/change-password-request",
                json={"current_password": "StrongPass1!", "new_password": "NewStrong1!Pass"},
                headers=headers,
            ).status_code
            == 200
        )
    assert (
        client.post(
            "/api/v1/auth/change-password-request",
            json={"current_password": "StrongPass1!", "new_password": "NewStrong1!Pass"},
            headers=headers,
        ).status_code
        == 429
    )

    for _ in range(2):
        assert (
            client.post(
                "/api/v1/auth/reset-password",
                json={"token": "bad", "new_password": "NewStrong1!Pass"},
            ).status_code
            == 400
        )
    assert (
        client.post(
            "/api/v1/auth/reset-password",
            json={"token": "bad", "new_password": "NewStrong1!Pass"},
        ).status_code
        == 429
    )

    for _ in range(2):
        assert (
            client.post("/api/v1/auth/change-password-confirm", json={"token": "bad"}).status_code
            == 400
        )
    assert (
        client.post("/api/v1/auth/change-password-confirm", json={"token": "bad"}).status_code
        == 429
    )


def test_p007_concurrent_rate_limiter_respects_cap():
    limiter = SlidingWindowRateLimiter()
    barrier = threading.Barrier(12)

    def _hit():
        barrier.wait(timeout=10)
        allowed, _ = limiter.check_and_record("login_ip", "shared-client", limit=5, window_seconds=60)
        return allowed

    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(lambda _: _hit(), range(12)))

    assert sum(1 for r in results if r) == 5
    assert sum(1 for r in results if not r) == 7
