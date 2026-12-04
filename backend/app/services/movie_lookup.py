"""Shared movie existence & FK integrity helpers for interaction services (P0-08)."""

from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models.movie import Movie


class MovieNotFoundError(Exception):
    """Raised when a requested movie UUID does not exist in the catalog."""

    def __init__(self, movie_id: UUID) -> None:
        self.movie_id = movie_id
        super().__init__(f"Movie {movie_id} not found")


def ensure_movie_exists(db: Session, movie_id: UUID) -> None:
    """Verify a movie row exists; raise MovieNotFoundError otherwise."""
    row = db.query(Movie.id).filter(Movie.id == movie_id).first()
    if row is None:
        raise MovieNotFoundError(movie_id)


def _integrity_error_text(exc: IntegrityError) -> str:
    parts = [str(exc)]
    if getattr(exc, "orig", None) is not None:
        parts.append(str(exc.orig))
    return " ".join(parts).lower()


def is_unique_violation(exc: IntegrityError) -> bool:
    """Return True if *exc* represents a unique-constraint collision."""
    msg = _integrity_error_text(exc)
    return "unique" in msg or "duplicate key" in msg or "23505" in msg


def is_movie_fk_error(db: Session, movie_id: UUID, exc: IntegrityError) -> bool:
    """
    Return True ONLY when *exc* is a foreign-key violation and the referenced
    movie is indeed absent (e.g. deleted concurrently between check and commit).
    Unrelated constraints (CHECK, NOT NULL, UNIQUE) always return False.
    """
    if is_unique_violation(exc):
        return False
    msg = _integrity_error_text(exc)
    if "foreign key" not in msg and "foreignkeyviolation" not in msg and "23503" not in msg:
        return False
    return db.query(Movie.id).filter(Movie.id == movie_id).first() is None
