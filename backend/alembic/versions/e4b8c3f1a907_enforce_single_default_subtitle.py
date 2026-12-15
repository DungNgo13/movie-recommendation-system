"""enforce single default subtitle per movie via partial unique index

Adds:
  * Partial unique index ``uq_movie_subtitles_one_default`` on
    ``movie_subtitles (movie_id)`` where ``is_default`` is true.

Precondition:
  * Fail-closed if any movie currently has more than one row with
    ``is_default = true``; does not delete rows or files.

Revision ID: e4b8c3f1a907
Revises: d7e2a4b9c106
Create Date: 2026-12-15 10:35:00.000000

"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "e4b8c3f1a907"
down_revision: str | None = "d7e2a4b9c106"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_INDEX_NAME = "uq_movie_subtitles_one_default"


def upgrade() -> None:
    """Verify precondition (<= 1 default track per movie) and add partial unique index."""
    bind = op.get_bind()
    duplicates = bind.execute(
        sa.text(
            "SELECT movie_id, COUNT(*) AS cnt "
            "FROM movie_subtitles "
            "WHERE is_default = :is_def "
            "GROUP BY movie_id "
            "HAVING COUNT(*) > 1"
        ),
        {"is_def": True},
    ).fetchall()
    if duplicates:
        summary = ", ".join(f"{row[0]} (count={row[1]})" for row in duplicates)
        raise RuntimeError(
            "Cannot enforce single default subtitle per movie; duplicate default "
            f"tracks exist for movie_id(s): {summary}"
        )

    op.create_index(
        _INDEX_NAME,
        "movie_subtitles",
        ["movie_id"],
        unique=True,
        postgresql_where=sa.text("is_default IS TRUE"),
        sqlite_where=sa.text("is_default = 1"),
    )


def downgrade() -> None:
    """Drop partial unique index uq_movie_subtitles_one_default."""
    op.drop_index(_INDEX_NAME, table_name="movie_subtitles")
