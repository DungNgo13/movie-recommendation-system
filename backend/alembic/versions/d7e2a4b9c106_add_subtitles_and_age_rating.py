"""add webvtt movie_subtitles table and movie age_rating fields

Adds:
  * movies.age_rating                  VARCHAR(16) NULL + ck_movies_age_rating
  * movies.content_warning             VARCHAR(500) NULL
  * movie_subtitles table              WebVTT track metadata per movie

Safety notes:
  * Additive forward migration; all 9 historical revisions remain unchanged.
  * Existing movies keep age_rating=NULL (unclassified) and content_warning=NULL.
  * WARNING: downgrade() drops movie_subtitles and age_rating/content_warning,
    which permanently discards subtitle metadata and age classifications.

Revision ID: d7e2a4b9c106
Revises: c9f1d4e8a723
Create Date: 2026-12-15 09:15:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "d7e2a4b9c106"
down_revision: str | None = "c9f1d4e8a723"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Add nullable age_rating/content_warning to movies and create movie_subtitles."""
    with op.batch_alter_table("movies", schema=None) as batch_op:
        batch_op.add_column(sa.Column("age_rating", sa.String(length=16), nullable=True))
        batch_op.add_column(sa.Column("content_warning", sa.String(length=500), nullable=True))
        batch_op.create_check_constraint(
            "ck_movies_age_rating",
            "age_rating IS NULL OR age_rating IN ('GENERAL', 'PG16', 'PG18')",
        )

    op.create_table(
        "movie_subtitles",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("movie_id", sa.UUID(), nullable=False),
        sa.Column("language_code", sa.String(length=16), nullable=False),
        sa.Column("label", sa.String(length=80), nullable=False),
        sa.Column("storage_key", sa.String(length=512), nullable=False),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("content_sha256", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["movie_id"],
            ["movies.id"],
            name="fk_movie_subtitles_movie_id",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("movie_id", "language_code", name="uq_movie_subtitles_movie_lang"),
        sa.UniqueConstraint("storage_key", name="uq_movie_subtitles_storage_key"),
    )
    op.create_index(
        "ix_movie_subtitles_movie_id",
        "movie_subtitles",
        ["movie_id"],
        unique=False,
    )
    op.create_index(
        "ix_movie_subtitles_movie_default",
        "movie_subtitles",
        ["movie_id", "is_default"],
        unique=False,
    )


def downgrade() -> None:
    """Drop movie_subtitles table and movies.age_rating/content_warning columns."""
    op.drop_index("ix_movie_subtitles_movie_default", table_name="movie_subtitles")
    op.drop_index("ix_movie_subtitles_movie_id", table_name="movie_subtitles")
    op.drop_table("movie_subtitles")

    with op.batch_alter_table("movies", schema=None) as batch_op:
        batch_op.drop_constraint("ck_movies_age_rating", type_="check")
        batch_op.drop_column("content_warning")
        batch_op.drop_column("age_rating")
