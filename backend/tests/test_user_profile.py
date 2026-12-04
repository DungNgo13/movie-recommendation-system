"""Tests for user profile endpoints: avatar upload and server-side password change flow."""

import io
import uuid
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import (
    TOKEN_PURPOSE_CHANGE_PASSWORD,
    create_access_token,
    create_short_lived_token,
    hash_password,
    verify_password,
)
from app.database import Base, get_db
from app.main import app
from app.models.password_change_request import PasswordChangeRequest  # noqa: F401
from app.models.user import User
from app.routers.auth import get_current_user
from app.services import auth_service


engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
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


@pytest.fixture
def active_db_user(db_session: Session):
    user = User(
        id=uuid.UUID("a0000000-0000-4000-8000-000000000001"),
        email="test@example.com",
        password_hash=hash_password("OldPass123!"),
        role="user",
        status="active",
        token_version=0,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    app.dependency_overrides[get_current_user] = lambda: user
    try:
        yield user
    finally:
        app.dependency_overrides.pop(get_current_user, None)


@pytest.fixture
def override_auth():
    fake_user = _make_fake_user()
    app.dependency_overrides[get_current_user] = lambda: fake_user
    yield fake_user
    app.dependency_overrides.pop(get_current_user, None)


def _auth_headers(user_id: str = "a0000000-0000-4000-8000-000000000001") -> dict:
    """Create a valid access JWT Authorization header for testing."""
    token = create_access_token(data={"sub": user_id, "ver": 0})
    return {"Authorization": f"Bearer {token}"}


def _make_fake_user(**overrides):
    """Create a mock User object for non-DB avatar endpoint tests."""
    user = MagicMock()
    user.id = overrides.get("id", "a0000000-0000-4000-8000-000000000001")
    user.email = overrides.get("email", "test@example.com")
    user.password_hash = overrides.get(
        "password_hash", hash_password("OldPass123!")
    )
    user.role = overrides.get("role", "user")
    user.status = overrides.get("status", "active")
    user.token_version = overrides.get("token_version", 0)
    user.avatar_path = overrides.get("avatar_path", None)
    user.created_at = overrides.get("created_at", "2026-01-01T00:00:00")
    user.last_login_at = overrides.get("last_login_at", None)
    user.failed_login_attempts = overrides.get("failed_login_attempts", 0)
    return user


# ─── Avatar Upload Tests ─────────────────────────────────────────────────────


class TestAvatarUpload:

    @patch("app.services.avatar_service.upload_avatar")
    def test_upload_valid_avatar(self, mock_upload, override_auth):
        """A valid JPEG upload should succeed."""
        fake_user = override_auth
        mock_upload.return_value = fake_user

        file_data = io.BytesIO(b"\xff\xd8\xff\xe0" + b"\x00" * 100)
        response = client.post(
            "/api/v1/users/me/avatar",
            files={"file": ("avatar.jpg", file_data, "image/jpeg")},
            headers=_auth_headers(),
        )
        assert response.status_code == 200

    def test_upload_invalid_type_rejected(self, override_auth):
        """A non-image file type should be rejected with 400."""
        file_data = io.BytesIO(b"not an image")
        response = client.post(
            "/api/v1/users/me/avatar",
            files={"file": ("avatar.txt", file_data, "text/plain")},
            headers=_auth_headers(),
        )
        assert response.status_code == 400
        assert "Invalid file type" in response.json()["detail"]

    def test_upload_oversized_file_rejected(self, override_auth):
        """A file larger than 10 MB should be rejected with 400."""
        big_data = io.BytesIO(b"\x00" * (10 * 1024 * 1024 + 1))
        response = client.post(
            "/api/v1/users/me/avatar",
            files={"file": ("big.jpg", big_data, "image/jpeg")},
            headers=_auth_headers(),
        )
        assert response.status_code == 400
        assert "too large" in response.json()["detail"].lower()


# ─── Password Change Request Tests ───────────────────────────────────────────


class TestChangePasswordRequest:

    @patch("app.routers.auth.send_password_change_email")
    def test_valid_request(self, mock_mail, active_db_user, db_session):
        """A valid request stores a server-side request and sends a confirmation JWT without new_hash."""
        response = client.post(
            "/api/v1/auth/change-password-request",
            json={
                "current_password": "OldPass123!",
                "new_password": "NewStr0ng!Pass",
            },
            headers=_auth_headers(),
        )
        assert response.status_code == 200
        assert "Confirmation email sent" in response.json()["message"]
        mock_mail.assert_called_once()
        sent_token = mock_mail.call_args[0][1]
        assert "new_hash" not in sent_token
        assert db_session.query(PasswordChangeRequest).count() == 1

    def test_wrong_current_password(self, active_db_user):
        """Wrong current password should return 400."""
        response = client.post(
            "/api/v1/auth/change-password-request",
            json={
                "current_password": "WrongPass1!",
                "new_password": "NewStr0ng!Pass",
            },
            headers=_auth_headers(),
        )
        assert response.status_code == 400

    def test_weak_new_password_rejected(self, active_db_user):
        """A weak new password should fail Pydantic validation (422)."""
        response = client.post(
            "/api/v1/auth/change-password-request",
            json={
                "current_password": "anything",
                "new_password": "weak",
            },
            headers=_auth_headers(),
        )
        assert response.status_code == 422


# ─── Password Change Confirm Tests ───────────────────────────────────────────


class TestChangePasswordConfirm:

    def test_valid_confirmation(self, active_db_user, db_session):
        """A valid server-backed confirmation token applies the new password once."""
        token = auth_service.create_password_change_request(
            db=db_session,
            user=active_db_user,
            new_password="NewStr0ng!Pass",
            expire_minutes=15,
        )
        response = client.post(
            "/api/v1/auth/change-password-confirm",
            json={"token": token},
        )
        assert response.status_code == 200
        assert "successfully" in response.json()["message"].lower()

        db_session.refresh(active_db_user)
        assert verify_password("NewStr0ng!Pass", active_db_user.password_hash)
        assert active_db_user.token_version == 1

    def test_expired_token(self, active_db_user, db_session):
        """An expired token should be rejected with 400."""
        token = create_short_lived_token(
            data={
                "sub": str(active_db_user.id),
                "jti": "expirednonce",
            },
            expire_minutes=-1,
            purpose=TOKEN_PURPOSE_CHANGE_PASSWORD,
        )
        response = client.post(
            "/api/v1/auth/change-password-confirm",
            json={"token": token},
        )
        assert response.status_code == 400

    def test_wrong_purpose_token(self, db_session):
        """A token with wrong purpose should be rejected with 400."""
        token = create_short_lived_token(
            data={
                "sub": "00000000-0000-0000-0000-000000000001",
                "jti": "somenonce",
            },
            expire_minutes=15,
            purpose="wrong_purpose",
        )
        response = client.post(
            "/api/v1/auth/change-password-confirm",
            json={"token": token},
        )
        assert response.status_code == 400
        assert "purpose" in response.json()["detail"].lower()
