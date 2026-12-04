"""add auth security controls (token_version and password_change_requests)

Adds:
  * users.token_version                INTEGER NOT NULL DEFAULT 0
  * password_change_requests table     single-use server-side change-password nonces

Safety notes:
  * Forward-only additive revision; all 8 historical revisions remain unchanged.
  * Uses batch_alter_table in downgrade() for SQLite compatibility.

Revision ID: c9f1d4e8a723
Revises: b8a4e2c1d905
Create Date: 2026-12-04 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "c9f1d4e8a723"
down_revision: Union[str, None] = "b8a4e2c1d905"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add user token_version and single-use password_change_requests table."""
    op.add_column(
        "users",
        sa.Column("token_version", sa.Integer(), nullable=False, server_default="0"),
    )

    op.create_table(
        "password_change_requests",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("token_hash", sa.String(length=64), nullable=False),
        sa.Column("new_password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("consumed_at", sa.DateTime(), nullable=True),
        sa.Column("revoked_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash", name="uq_password_change_requests_token_hash"),
    )
    op.create_index(
        "ix_password_change_requests_user_id",
        "password_change_requests",
        ["user_id"],
        unique=False,
    )
    op.create_index(
        "ix_password_change_requests_user_active",
        "password_change_requests",
        ["user_id", "consumed_at", "revoked_at"],
        unique=False,
    )


def downgrade() -> None:
    """Remove password_change_requests table and users.token_version column."""
    op.drop_index(
        "ix_password_change_requests_user_active",
        table_name="password_change_requests",
    )
    op.drop_index(
        "ix_password_change_requests_user_id",
        table_name="password_change_requests",
    )
    op.drop_table("password_change_requests")

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("token_version")
