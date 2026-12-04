from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models.rating import Rating
from .movie_lookup import (
    MovieNotFoundError,
    ensure_movie_exists,
    is_movie_fk_error,
    is_unique_violation,
)


def get_user_rating_for_movie(db: Session, user_id: UUID, movie_id: UUID) -> Rating | None:
    """Get a user's rating for a specific movie (internal callers)."""
    return (
        db.query(Rating)
        .filter(Rating.user_id == user_id, Rating.movie_id == movie_id)
        .first()
    )


def get_user_rating_for_movie_checked(
    db: Session, user_id: UUID, movie_id: UUID
) -> Rating | None:
    """Ensure movie exists (404 otherwise) then return user's rating if present."""
    ensure_movie_exists(db, movie_id)
    return get_user_rating_for_movie(db, user_id, movie_id)


def get_user_ratings(db: Session, user_id: UUID) -> list[Rating]:
    """Get all ratings by a user."""
    return (
        db.query(Rating)
        .filter(Rating.user_id == user_id)
        .order_by(Rating.updated_at.desc())
        .all()
    )


def upsert_rating(db: Session, user_id: UUID, movie_id: UUID, rating_value: int) -> Rating:
    """
    Create or update a rating after verifying movie existence.
    Handles concurrent deletion (FK -> MovieNotFoundError) and concurrent
    insert races (unique violation -> update existing row) cleanly.
    """
    ensure_movie_exists(db, movie_id)

    existing = get_user_rating_for_movie(db, user_id, movie_id)
    if existing:
        existing.rating = rating_value
        existing.updated_at = datetime.now(timezone.utc)
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            if is_movie_fk_error(db, movie_id, exc):
                raise MovieNotFoundError(movie_id) from exc
            raise
        db.refresh(existing)
        return existing

    new_rating = Rating(
        user_id=user_id,
        movie_id=movie_id,
        rating=rating_value,
    )
    db.add(new_rating)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_movie_fk_error(db, movie_id, exc):
            raise MovieNotFoundError(movie_id) from exc
        if is_unique_violation(exc):
            existing = get_user_rating_for_movie(db, user_id, movie_id)
            if existing is not None:
                existing.rating = rating_value
                existing.updated_at = datetime.now(timezone.utc)
                db.commit()
                db.refresh(existing)
                return existing
        raise
    db.refresh(new_rating)
    return new_rating
