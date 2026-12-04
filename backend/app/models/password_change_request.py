"""Server-side single-use password-change confirmation requests (P0-06)."""

import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Index, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from ..database import Base


class PasswordChangeRequest(Base):
    """Stores pending/consumed password-change confirmations server-side."""

    __tablename__ = "password_change_requests"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    token_hash = Column(String(64), nullable=False)
    new_password_hash = Column(String(255), nullable=False)
    created_at = Column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    expires_at = Column(DateTime, nullable=False)
    consumed_at = Column(DateTime, nullable=True)
    revoked_at = Column(DateTime, nullable=True)

    __table_args__ = (
        UniqueConstraint("token_hash", name="uq_password_change_requests_token_hash"),
        Index(
            "ix_password_change_requests_user_active",
            "user_id",
            "consumed_at",
            "revoked_at",
        ),
    )
