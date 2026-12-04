from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import database
from ..core.api_errors import MOVIE_NOT_FOUND, CodedHTTPException
from ..models.user import User
from ..routers.auth import get_current_user
from ..schemas.rating import MovieRatingSchema, RatingCreateSchema, RatingResponseSchema
from ..services import rating_service
from ..services.movie_lookup import MovieNotFoundError

router = APIRouter(
    prefix="/api/v1/ratings",
    tags=["ratings"],
)


def _raise_movie_not_found() -> None:
    raise CodedHTTPException(
        status_code=404,
        detail="Movie not found",
        code=MOVIE_NOT_FOUND,
    )


@router.post("", response_model=RatingResponseSchema, status_code=201)
def rate_movie(
    data: RatingCreateSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Rate a movie (create or update)."""
    try:
        return rating_service.upsert_rating(db, current_user.id, data.movie_id, data.rating)
    except MovieNotFoundError:
        _raise_movie_not_found()


@router.get("/me", response_model=List[RatingResponseSchema])
def get_my_ratings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Get all ratings by the current user."""
    return rating_service.get_user_ratings(db, current_user.id)


@router.get("/{movie_id}/me", response_model=MovieRatingSchema)
def get_my_rating_for_movie(
    movie_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Get the current user's rating for a specific movie."""
    try:
        existing = rating_service.get_user_rating_for_movie_checked(
            db, current_user.id, movie_id
        )
    except MovieNotFoundError:
        _raise_movie_not_found()
    return {
        "movie_id": str(movie_id),
        "rating": existing.rating if existing else None,
    }
