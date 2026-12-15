"""Pydantic schemas for WebVTT movie subtitle tracks (FIN-04G)."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field


def build_subtitle_public_url(
    movie_id: UUID,
    subtitle_id: UUID,
    content_sha256: str | None = None,
) -> str:
    """Build a safe, cache-busted API URL for serving WebVTT content."""
    base = f"/api/v1/movies/{movie_id}/subtitles/{subtitle_id}/file"
    if content_sha256:
        return f"{base}?v={content_sha256[:12]}"
    return base


class PublicMovieSubtitleSchema(BaseModel):
    """Safe public metadata returned to the video player."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    movie_id: UUID = Field(exclude=True)
    language_code: str
    label: str
    is_default: bool = False
    content_sha256: str | None = Field(None, exclude=True)

    @computed_field
    @property
    def url(self) -> str:
        return build_subtitle_public_url(self.movie_id, self.id, self.content_sha256)


class AdminMovieSubtitleSchema(BaseModel):
    """Full subtitle track metadata returned to administrators."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    movie_id: UUID
    language_code: str
    label: str
    is_default: bool
    file_size: int
    content_sha256: str
    created_at: datetime
    updated_at: datetime

    @computed_field
    @property
    def url(self) -> str:
        return build_subtitle_public_url(self.movie_id, self.id, self.content_sha256)


class PublicMovieSubtitleListSchema(BaseModel):
    items: list[PublicMovieSubtitleSchema]
    total: int


class AdminMovieSubtitleListSchema(BaseModel):
    items: list[AdminMovieSubtitleSchema]
    total: int


class MovieSubtitleUpdateSchema(BaseModel):
    label: str | None = None
    is_default: bool | None = None


class MovieSubtitleDeleteResponseSchema(BaseModel):
    deleted: bool
    subtitle_id: UUID
    file_cleaned: bool
