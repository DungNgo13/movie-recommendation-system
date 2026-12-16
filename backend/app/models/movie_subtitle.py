"""
MovieSubtitle model — WebVTT subtitle tracks associated with a movie.

Each movie may have multiple WebVTT tracks (e.g. "vi", "en"), with at most
one track per normalized language code and at most one default track.
"""

import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    UniqueConstraint,
    text,
)
from sqlalchemy.dialects.postgresql import UUID

from ..database import Base


class MovieSubtitle(Base):
    __tablename__ = "movie_subtitles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    movie_id = Column(
        UUID(as_uuid=True),
        ForeignKey("movies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    language_code = Column(String(16), nullable=False)
    label = Column(String(80), nullable=False)
    storage_key = Column(String(512), nullable=False)
    is_default = Column(Boolean, default=False, nullable=False, server_default="false")
    file_size = Column(Integer, nullable=False)
    content_sha256 = Column(String(64), nullable=False)
    created_at = Column(
        DateTime,
        default=lambda: datetime.now(UTC),
        nullable=False,
    )
    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )

    __table_args__ = (
        UniqueConstraint("movie_id", "language_code", name="uq_movie_subtitles_movie_lang"),
        UniqueConstraint("storage_key", name="uq_movie_subtitles_storage_key"),
        Index("ix_movie_subtitles_movie_default", "movie_id", "is_default"),
        Index(
            "uq_movie_subtitles_one_default",
            "movie_id",
            unique=True,
            postgresql_where=text("is_default IS TRUE"),
            sqlite_where=text("is_default = 1"),
        ),
    )
