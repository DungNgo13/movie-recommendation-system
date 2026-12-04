from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from .. import database
from ..core.api_errors import MOVIE_NOT_FOUND, CodedHTTPException
from ..models.user import User
from ..routers.auth import get_current_user
from ..schemas.history import HistoryItemSchema, RecordHistoryPayload
from ..services import history_service
from ..services.movie_lookup import MovieNotFoundError, ensure_movie_exists

router = APIRouter(
    prefix="/api/v1/history",
    tags=["history"],
)


# IMPORTANT: /me must be defined BEFORE /{movie_id} so FastAPI doesn't treat
# the literal string "me" as a UUID path parameter (which would cause 422).


@router.get("/me", response_model=List[HistoryItemSchema])
def get_my_history(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Get the current user's watch history, most recent first."""
    return history_service.get_user_history(db, current_user.id, limit=limit)


@router.post("/{movie_id}", status_code=201)
def record_watch(
    movie_id: UUID,
    payload: RecordHistoryPayload = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Record that the current user watched a movie and save playback position."""
    seconds = payload.playback_position_seconds if payload else 0
    try:
        history_service.record_watch(db, current_user.id, movie_id, seconds)
    except MovieNotFoundError:
        raise CodedHTTPException(status_code=404, detail="Movie not found", code=MOVIE_NOT_FOUND)
    return {"movie_id": str(movie_id), "recorded": True, "playback_position_seconds": seconds}


@router.get("/{movie_id}")
def get_watch_status(
    movie_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(database.get_db),
):
    """Return saved playback position for a specific existing movie."""
    try:
        ensure_movie_exists(db, movie_id)
    except MovieNotFoundError:
        raise CodedHTTPException(status_code=404, detail="Movie not found", code=MOVIE_NOT_FOUND)

    watch_status = history_service.get_movie_watch_status(db, current_user.id, movie_id)
    if not watch_status:
        return {"playback_position_seconds": 0}
    return watch_status
