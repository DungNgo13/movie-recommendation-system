"""
REST endpoints for WebVTT movie subtitles (FIN-04G).

Public:
  GET /api/v1/movies/{movie_id}/subtitles
  GET /api/v1/movies/{movie_id}/subtitles/{subtitle_id}/file

Admin:
  GET    /api/v1/admin/movies/{movie_id}/subtitles
  POST   /api/v1/admin/movies/{movie_id}/subtitles
  PATCH  /api/v1/admin/movies/{movie_id}/subtitles/{subtitle_id}
  PUT    /api/v1/admin/movies/{movie_id}/subtitles/{subtitle_id}/file
  DELETE /api/v1/admin/movies/{movie_id}/subtitles/{subtitle_id}
"""

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from .. import database
from ..schemas.movie_subtitle import (
    AdminMovieSubtitleListSchema,
    AdminMovieSubtitleSchema,
    MovieSubtitleDeleteResponseSchema,
    MovieSubtitleUpdateSchema,
    PublicMovieSubtitleListSchema,
)
from ..services import subtitle_service
from ..services.admin_service import create_audit_log
from .auth import get_current_admin_user

router = APIRouter(tags=["movie-subtitles"])


@router.get(
    "/api/v1/movies/{movie_id}/subtitles",
    response_model=PublicMovieSubtitleListSchema,
)
def list_public_subtitles(
    movie_id: UUID,
    db: Session = Depends(database.get_db),
):
    items = subtitle_service.list_subtitles(db, movie_id)
    return {"items": items, "total": len(items)}


@router.get("/api/v1/movies/{movie_id}/subtitles/{subtitle_id}/file")
def serve_public_subtitle_file(
    movie_id: UUID,
    subtitle_id: UUID,
    db: Session = Depends(database.get_db),
):
    file_path, sub = subtitle_service.get_subtitle_file_for_serving(db, movie_id, subtitle_id)
    return FileResponse(
        path=str(file_path),
        media_type="text/vtt; charset=utf-8",
        headers={
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "public, max-age=31536000, immutable",
            "Content-Disposition": f'inline; filename="{sub.language_code}.vtt"',
        },
    )


@router.get(
    "/api/v1/admin/movies/{movie_id}/subtitles",
    response_model=AdminMovieSubtitleListSchema,
)
def list_admin_subtitles(
    movie_id: UUID,
    db: Session = Depends(database.get_db),
    _admin=Depends(get_current_admin_user),
):
    items = subtitle_service.list_subtitles(db, movie_id)
    return {"items": items, "total": len(items)}


@router.post(
    "/api/v1/admin/movies/{movie_id}/subtitles",
    response_model=AdminMovieSubtitleSchema,
    status_code=201,
)
def upload_admin_subtitle(
    movie_id: UUID,
    language_code: str = Form(...),
    label: str = Form(...),
    is_default: bool = Form(False),
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    admin_user=Depends(get_current_admin_user),
):
    created = subtitle_service.create_subtitle(
        db=db,
        movie_id=movie_id,
        file=file,
        language_code=language_code,
        label=label,
        is_default=is_default,
    )
    create_audit_log(
        db=db,
        admin_email=admin_user.email,
        action_type="subtitle_upload",
        target_type="movie",
        target_id=str(movie_id),
        description=f"Uploaded WebVTT subtitle '{created.language_code}' ({created.label})",
    )
    return created


@router.patch(
    "/api/v1/admin/movies/{movie_id}/subtitles/{subtitle_id}",
    response_model=AdminMovieSubtitleSchema,
)
def update_admin_subtitle(
    movie_id: UUID,
    subtitle_id: UUID,
    payload: MovieSubtitleUpdateSchema,
    db: Session = Depends(database.get_db),
    admin_user=Depends(get_current_admin_user),
):
    updated = subtitle_service.update_subtitle(
        db=db,
        movie_id=movie_id,
        subtitle_id=subtitle_id,
        label=payload.label,
        is_default=payload.is_default,
    )
    create_audit_log(
        db=db,
        admin_email=admin_user.email,
        action_type="subtitle_update",
        target_type="movie",
        target_id=str(movie_id),
        description=f"Updated WebVTT subtitle '{updated.language_code}' (default={updated.is_default})",
    )
    return updated


@router.put(
    "/api/v1/admin/movies/{movie_id}/subtitles/{subtitle_id}/file",
    response_model=AdminMovieSubtitleSchema,
)
def replace_admin_subtitle_file(
    movie_id: UUID,
    subtitle_id: UUID,
    file: UploadFile = File(...),
    db: Session = Depends(database.get_db),
    admin_user=Depends(get_current_admin_user),
):
    updated = subtitle_service.replace_subtitle_file(
        db=db,
        movie_id=movie_id,
        subtitle_id=subtitle_id,
        file=file,
    )
    create_audit_log(
        db=db,
        admin_email=admin_user.email,
        action_type="subtitle_replace",
        target_type="movie",
        target_id=str(movie_id),
        description=f"Replaced WebVTT file for '{updated.language_code}'",
    )
    return updated


@router.delete(
    "/api/v1/admin/movies/{movie_id}/subtitles/{subtitle_id}",
    response_model=MovieSubtitleDeleteResponseSchema,
)
def delete_admin_subtitle(
    movie_id: UUID,
    subtitle_id: UUID,
    db: Session = Depends(database.get_db),
    admin_user=Depends(get_current_admin_user),
):
    deleted, file_cleaned = subtitle_service.delete_subtitle(
        db=db,
        movie_id=movie_id,
        subtitle_id=subtitle_id,
    )
    create_audit_log(
        db=db,
        admin_email=admin_user.email,
        action_type="subtitle_delete",
        target_type="movie",
        target_id=str(movie_id),
        description=f"Deleted WebVTT subtitle {subtitle_id} (file_cleaned={file_cleaned})",
    )
    return {
        "deleted": deleted,
        "subtitle_id": subtitle_id,
        "file_cleaned": file_cleaned,
    }
