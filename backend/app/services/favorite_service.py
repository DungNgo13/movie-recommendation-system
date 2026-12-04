from uuid import UUID

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..models.movie import Movie
from ..models.user_favorite import UserFavorite
from .movie_lookup import (
    MovieNotFoundError,
    ensure_movie_exists,
    is_movie_fk_error,
    is_unique_violation,
)


def get_user_favorites(db: Session, user_id: UUID) -> list[dict]:
    """Get all favorite movies for a user with movie details."""
    favorites = (
        db.query(Movie)
        .join(UserFavorite, UserFavorite.movie_id == Movie.id)
        .filter(UserFavorite.user_id == user_id)
        .all()
    )
    from ..schemas.movie import normalize_url

    results_list = []
    for movie in favorites:
        release_year = movie.release_date.year if movie.release_date else None
        results_list.append({
            "id": movie.id,
            "title": movie.title,
            "poster_url": normalize_url(movie.poster_path),
            "release_year": release_year,
        })
    return results_list


def get_user_favorite_ids(db: Session, user_id: UUID) -> list[str]:
    """Get just the movie IDs that a user has favorited."""
    rows = (
        db.query(UserFavorite.movie_id)
        .filter(UserFavorite.user_id == user_id)
        .all()
    )
    return [str(row.movie_id) for row in rows]


def add_favorite(db: Session, user_id: UUID, movie_id: UUID) -> bool:
    """
    Add a movie to favorites after validating movie existence.
    Returns True if added, False if already exists.
    Raises MovieNotFoundError if the movie does not exist.
    """
    ensure_movie_exists(db, movie_id)

    existing = (
        db.query(UserFavorite)
        .filter(UserFavorite.user_id == user_id, UserFavorite.movie_id == movie_id)
        .first()
    )
    if existing:
        return False

    fav = UserFavorite(user_id=user_id, movie_id=movie_id)
    db.add(fav)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        if is_movie_fk_error(db, movie_id, exc):
            raise MovieNotFoundError(movie_id) from exc
        if is_unique_violation(exc):
            return False
        raise
    return True


def remove_favorite(db: Session, user_id: UUID, movie_id: UUID) -> bool:
    """
    Remove a movie from favorites.
    Returns True if removed, False if movie exists but was not favorited.
    Raises MovieNotFoundError if the movie does not exist.
    """
    fav = (
        db.query(UserFavorite)
        .filter(UserFavorite.user_id == user_id, UserFavorite.movie_id == movie_id)
        .first()
    )
    if not fav:
        ensure_movie_exists(db, movie_id)
        return False

    db.delete(fav)
    db.commit()
    return True


def merge_guest_favorites(db: Session, user_id: UUID, movie_ids: list[str]) -> int:
    """
    Merge guest favorite movie IDs into the authenticated user's favorites.
    Deduplicates inputs, safely skips invalid UUIDs and missing/deleted movies,
    and returns the number of newly added favorites.
    """
    import uuid as _uuid

    merged = 0
    seen: set[_uuid.UUID] = set()
    for mid in movie_ids:
        try:
            movie_id = _uuid.UUID(mid)
        except (ValueError, TypeError):
            continue
        if movie_id in seen:
            continue
        seen.add(movie_id)

        try:
            if add_favorite(db, user_id, movie_id):
                merged += 1
        except MovieNotFoundError:
            continue
        except Exception:
            db.rollback()
            continue
    return merged
