"""Risk-based API tests for admin user management endpoints (F01 / DEF-07)."""

from __future__ import annotations

import uuid

import pytest
from app.core import security
from app.database import Base, get_db
from app.main import app
from app.models.admin_audit_log import AdminAuditLog
from app.models.user import User
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@event.listens_for(engine, "connect")
def _enable_sqlite_fks(dbapi_conn, _record):
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA foreign_keys=ON")
    cur.close()


TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
client = TestClient(app)


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    app.dependency_overrides[get_db] = lambda: db
    try:
        yield db
    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)


def _create_user(
    db: Session,
    email: str,
    role: str = "user",
    status: str = "active",
    failed: int = 0,
    issue_token: bool = True,
) -> tuple[User, str]:
    pw = "StrongPass1!"
    u = User(
        email=email,
        password_hash=security.hash_password(pw),
        role=role,
        status=status,
        failed_login_attempts=failed,
        token_version=0,
    )
    db.add(u)
    db.commit()
    db.refresh(u)
    if not issue_token:
        return u, ""
    tok = client.post("/api/v1/auth/login", json={"email": u.email, "password": pw}).json().get("access_token", "")
    return u, tok


def test_admin_users_rbac_requires_auth_and_admin(db_session: Session):
    _, user_tok = _create_user(db_session, "plain_user@example.com", role="user")
    uid = uuid.uuid4()

    assert client.get("/api/v1/admin/users").status_code == 401
    assert client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {user_tok}"}).status_code == 403
    assert client.get("/api/v1/admin/users/security-audit", headers={"Authorization": f"Bearer {user_tok}"}).status_code == 403
    assert client.patch(f"/api/v1/admin/users/{uid}/role", json={"role": "admin"}, headers={"Authorization": f"Bearer {user_tok}"}).status_code == 403
    assert client.post(f"/api/v1/admin/users/{uid}/unlock", headers={"Authorization": f"Bearer {user_tok}"}).status_code == 403


def test_list_users_and_security_audit(db_session: Session):
    admin, admin_tok = _create_user(db_session, "admin@example.com", role="admin")
    u1, _ = _create_user(db_session, "member@example.com", role="user", failed=2, issue_token=False)
    hdr = {"Authorization": f"Bearer {admin_tok}"}

    r_list = client.get("/api/v1/admin/users", headers=hdr)
    assert r_list.status_code == 200
    emails = {item["email"] for item in r_list.json()}
    assert {admin.email, u1.email} <= emails

    r_audit = client.get("/api/v1/admin/users/security-audit", headers=hdr)
    assert r_audit.status_code == 200
    member_row = next(item for item in r_audit.json() if item["email"] == u1.email)
    assert member_row["failed_login_attempts"] == 2
    assert member_row["status"] == "active"


def test_update_user_role_promote_demote_and_last_admin_guard(db_session: Session):
    admin, admin_tok = _create_user(db_session, "sole_admin@example.com", role="admin")
    member, _ = _create_user(db_session, "promo_target@example.com", role="user")
    hdr = {"Authorization": f"Bearer {admin_tok}"}

    # Cannot demote last admin
    r_last = client.patch(f"/api/v1/admin/users/{admin.id}/role", json={"role": "user"}, headers=hdr)
    assert r_last.status_code == 400
    assert "last remaining admin" in r_last.json()["detail"]

    # Invalid role rejected
    r_bad = client.patch(f"/api/v1/admin/users/{member.id}/role", json={"role": "superuser"}, headers=hdr)
    assert r_bad.status_code == 400

    # Nonexistent user -> 404
    assert client.patch(f"/api/v1/admin/users/{uuid.uuid4()}/role", json={"role": "admin"}, headers=hdr).status_code == 404

    # Promote member -> creates audit log
    r_ok = client.patch(f"/api/v1/admin/users/{member.id}/role", json={"role": "admin"}, headers=hdr)
    assert r_ok.status_code == 200
    assert r_ok.json()["role"] == "admin"
    logs = db_session.query(AdminAuditLog).filter(AdminAuditLog.target_id == str(member.id)).all()
    assert len(logs) == 1
    assert logs[0].action_type == "role_change"


def test_force_reset_password_and_unlock_endpoints(db_session: Session):
    _, admin_tok = _create_user(db_session, "admin_ops@example.com", role="admin")
    suspect_user, _ = _create_user(db_session, "locked_user@example.com", role="user", status="suspect", failed=5)
    hdr = {"Authorization": f"Bearer {admin_tok}"}

    # 404 guards
    assert client.post(
        f"/api/v1/admin/users/{uuid.uuid4()}/force-reset-password",
        json={"new_password": "ResetPass2!"},
        headers=hdr,
    ).status_code == 404
    assert client.post(f"/api/v1/admin/users/{uuid.uuid4()}/unlock", headers=hdr).status_code == 404

    # Force reset works and allows login with new password
    r_reset = client.post(
        f"/api/v1/admin/users/{suspect_user.id}/force-reset-password",
        json={"new_password": "ResetPass2!"},
        headers=hdr,
    )
    assert r_reset.status_code == 200
    assert suspect_user.email in r_reset.json()["message"]

    # Unlock restores active status and clears failed attempts
    r_unlock = client.post(f"/api/v1/admin/users/{suspect_user.id}/unlock", headers=hdr)
    assert r_unlock.status_code == 200
    assert r_unlock.json()["status"] == "active"

    r_login = client.post("/api/v1/auth/login", json={"email": suspect_user.email, "password": "ResetPass2!"})
    assert r_login.status_code == 200
