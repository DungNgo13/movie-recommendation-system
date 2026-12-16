"""
WebVTT subtitle validation, contained filesystem storage, and database lifecycle.

Storage layout (relative to SUBTITLE_STORAGE_DIR, default "media/subtitles"):
    movie_<movie_uuid>/<generated_track_uuid>.vtt

Security & consistency guarantees:
  * Client filenames are never used for storage paths (only extension-checked).
  * Uploads are staged in a non-public temporary directory and validated before
    publication to the subtitle storage root.
  * Path resolution rejects traversal (".."), absolute escapes, and symlinks.
  * Replacement writes a new cache-safe storage_key, commits DB, and only then
    removes the superseded file; failed replacements preserve the existing file
    and database record.
  * Database rollback triggers best-effort cleanup of newly staged/published files.
"""

from __future__ import annotations

import hashlib
import logging
import os
import re
import shutil
import tempfile
import uuid
from datetime import UTC, datetime
from pathlib import Path
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..core.api_errors import (
    MOVIE_NOT_FOUND,
    SUBTITLE_DUPLICATE_LANGUAGE,
    SUBTITLE_INVALID_CONTENT,
    SUBTITLE_INVALID_ENCODING,
    SUBTITLE_INVALID_EXTENSION,
    SUBTITLE_INVALID_METADATA,
    SUBTITLE_LIMIT_EXCEEDED,
    SUBTITLE_NOT_FOUND,
    SUBTITLE_STORAGE_ERROR,
    SUBTITLE_TOO_LARGE,
    CodedHTTPException,
)
from ..models.movie import Movie
from ..models.movie_subtitle import MovieSubtitle
from .movie_lookup import is_unique_violation

logger = logging.getLogger(__name__)

MAX_SUBTITLE_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_SUBTITLES_PER_MOVIE = 10
MAX_VTT_CUES = 20_000
MAX_LABEL_LEN = 80
MAX_LANGUAGE_CODE_LEN = 16

_LANG_RE = re.compile(r"^[a-z]{2,3}(?:-[a-z0-9]{2,8})*$")
_HEADER_RE = re.compile(r"^WEBVTT(?:[ \t].*)?$")
_TIMING_RE = re.compile(
    r"^(?:(\d{2,}):)?([0-5]\d):([0-5]\d)\.(\d{3})[ \t]+-->[ \t]+"
    r"(?:(\d{2,}):)?([0-5]\d):([0-5]\d)\.(\d{3})(?:[ \t]+.*)?$"
)
_UNSAFE_PAYLOAD_RE = re.compile(
    r"(?i)(?:<\s*/?\s*(?:script|iframe|object|embed|img|svg|link|meta|base|form)\b"
    r"|javascript\s*:|vbscript\s*:|data\s*:\s*text/html"
    r"|\bon[a-z]+\s*=|@import\b|expression\s*\()"
)


def get_subtitle_storage_root() -> Path:
    return Path(os.getenv("SUBTITLE_STORAGE_DIR", "media/subtitles"))


def get_subtitle_staging_root() -> Path:
    default_staging = str(Path(tempfile.gettempdir()) / "movsug_subtitle_staging")
    return Path(os.getenv("SUBTITLE_STAGING_DIR", default_staging))


def normalize_language_code(raw: str | None) -> str:
    if not raw or not isinstance(raw, str):
        raise CodedHTTPException(
            status_code=400,
            detail="Language code is required.",
            code=SUBTITLE_INVALID_METADATA,
        )
    norm = raw.strip().lower().replace("_", "-")
    if not norm or len(norm) > MAX_LANGUAGE_CODE_LEN or not _LANG_RE.match(norm):
        raise CodedHTTPException(
            status_code=400,
            detail="Invalid subtitle language code (expected BCP-47 code such as 'vi', 'en', or 'en-us').",
            code=SUBTITLE_INVALID_METADATA,
        )
    return norm


def validate_label(raw: str | None) -> str:
    if not raw or not isinstance(raw, str):
        raise CodedHTTPException(
            status_code=400,
            detail="Subtitle label is required.",
            code=SUBTITLE_INVALID_METADATA,
        )
    trimmed = raw.strip()
    if not trimmed or len(trimmed) > MAX_LABEL_LEN:
        raise CodedHTTPException(
            status_code=400,
            detail=f"Subtitle label must be between 1 and {MAX_LABEL_LEN} characters.",
            code=SUBTITLE_INVALID_METADATA,
        )
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in trimmed) or "<" in trimmed or ">" in trimmed:
        raise CodedHTTPException(
            status_code=400,
            detail="Subtitle label contains unsupported or unsafe characters.",
            code=SUBTITLE_INVALID_METADATA,
        )
    return trimmed


def _timestamp_to_ms(hours: str | None, minutes: str, seconds: str, millis: str) -> int:
    h = int(hours) if hours is not None else 0
    m = int(minutes)
    s = int(seconds)
    ms = int(millis)
    return ((h * 3600) + (m * 60) + s) * 1000 + ms


def validate_webvtt_bytes(raw_bytes: bytes, filename: str | None) -> tuple[bytes, str, int]:
    """
    Validate a WebVTT upload strictly.
    Returns ``(normalized_utf8_bytes, sha256_hex, cue_count)``.
    """
    ext = Path(filename or "").suffix.lower()
    if ext != ".vtt":
        raise CodedHTTPException(
            status_code=400,
            detail="Invalid subtitle file extension. Only .vtt (WebVTT) files are allowed.",
            code=SUBTITLE_INVALID_EXTENSION,
        )

    if len(raw_bytes) == 0:
        raise CodedHTTPException(
            status_code=400,
            detail="Subtitle file cannot be empty.",
            code=SUBTITLE_INVALID_CONTENT,
        )

    if len(raw_bytes) > MAX_SUBTITLE_BYTES:
        raise CodedHTTPException(
            status_code=400,
            detail=f"Subtitle file too large. Maximum size is {MAX_SUBTITLE_BYTES // (1024 * 1024)} MiB.",
            code=SUBTITLE_TOO_LARGE,
        )

    if b"\x00" in raw_bytes:
        raise CodedHTTPException(
            status_code=400,
            detail="Binary or NUL-byte content is not allowed in subtitle files.",
            code=SUBTITLE_INVALID_CONTENT,
        )

    try:
        text = raw_bytes.decode("utf-8-sig", errors="strict")
    except UnicodeDecodeError as exc:
        raise CodedHTTPException(
            status_code=400,
            detail="Subtitle file must be valid UTF-8 encoded text.",
            code=SUBTITLE_INVALID_ENCODING,
        ) from exc

    # Reject unexpected ASCII control chars (allow \r, \n, \t)
    for ch in text:
        code_pt = ord(ch)
        if code_pt < 32 and ch not in ("\r", "\n", "\t"):
            raise CodedHTTPException(
                status_code=400,
                detail="Subtitle file contains invalid control characters.",
                code=SUBTITLE_INVALID_CONTENT,
            )
        if code_pt == 127:
            raise CodedHTTPException(
                status_code=400,
                detail="Subtitle file contains invalid control characters.",
                code=SUBTITLE_INVALID_CONTENT,
            )

    if _UNSAFE_PAYLOAD_RE.search(text):
        raise CodedHTTPException(
            status_code=400,
            detail="Subtitle file contains disallowed HTML or script constructs.",
            code=SUBTITLE_INVALID_CONTENT,
        )

    normalized_text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized_text.split("\n")
    if not lines or not _HEADER_RE.match(lines[0]):
        raise CodedHTTPException(
            status_code=400,
            detail="Invalid WebVTT header. File must begin with 'WEBVTT'.",
            code=SUBTITLE_INVALID_CONTENT,
        )

    blocks = re.split(r"\n{2,}", normalized_text.strip("\n"))
    if not blocks:
        raise CodedHTTPException(
            status_code=400,
            detail="Subtitle file has no cues.",
            code=SUBTITLE_INVALID_CONTENT,
        )

    cue_count = 0
    for idx, block in enumerate(blocks):
        block_lines = block.split("\n")
        if idx == 0:
            # Header block; optional metadata lines after WEBVTT must not look like a cue
            if any("-->" in ln for ln in block_lines):
                raise CodedHTTPException(
                    status_code=400,
                    detail="WebVTT header must be separated from cues by a blank line.",
                    code=SUBTITLE_INVALID_CONTENT,
                )
            continue

        first_line = block_lines[0].strip()
        if not first_line:
            continue

        if first_line == "NOTE" or first_line.startswith("NOTE ") or first_line.startswith("NOTE\t"):
            continue
        if first_line == "REGION" or first_line.startswith("REGION ") or first_line.startswith("REGION\t"):
            continue
        if first_line == "STYLE" or first_line.startswith("STYLE ") or first_line.startswith("STYLE\t"):
            continue

        # Cue block: either line 0 is timing, or line 0 is cue identifier and line 1 is timing
        timing_idx = 0 if "-->" in block_lines[0] else 1
        if timing_idx >= len(block_lines):
            raise CodedHTTPException(
                status_code=400,
                detail="Invalid WebVTT cue block without timing line.",
                code=SUBTITLE_INVALID_CONTENT,
            )
        if timing_idx == 1 and "-->" in block_lines[0]:
            raise CodedHTTPException(
                status_code=400,
                detail="Malformed WebVTT cue identifier.",
                code=SUBTITLE_INVALID_CONTENT,
            )

        timing_line = block_lines[timing_idx].strip()
        match = _TIMING_RE.match(timing_line)
        if not match:
            raise CodedHTTPException(
                status_code=400,
                detail=f"Invalid WebVTT cue timestamp: {timing_line[:64]}",
                code=SUBTITLE_INVALID_CONTENT,
            )

        start_ms = _timestamp_to_ms(match.group(1), match.group(2), match.group(3), match.group(4))
        end_ms = _timestamp_to_ms(match.group(5), match.group(6), match.group(7), match.group(8))
        if end_ms <= start_ms:
            raise CodedHTTPException(
                status_code=400,
                detail="WebVTT cue end time must be greater than start time.",
                code=SUBTITLE_INVALID_CONTENT,
            )

        payload_lines = [ln for ln in block_lines[timing_idx + 1 :] if ln.strip()]
        if not payload_lines:
            raise CodedHTTPException(
                status_code=400,
                detail="WebVTT cue cannot have an empty text payload.",
                code=SUBTITLE_INVALID_CONTENT,
            )

        cue_count += 1
        if cue_count > MAX_VTT_CUES:
            raise CodedHTTPException(
                status_code=400,
                detail=f"Subtitle file exceeds maximum cue count ({MAX_VTT_CUES}).",
                code=SUBTITLE_INVALID_CONTENT,
            )

    if cue_count == 0:
        raise CodedHTTPException(
            status_code=400,
            detail="Subtitle file must contain at least one valid WebVTT cue.",
            code=SUBTITLE_INVALID_CONTENT,
        )

    out_bytes = (normalized_text.rstrip("\n") + "\n").encode("utf-8")
    sha256_hex = hashlib.sha256(out_bytes).hexdigest()
    return out_bytes, sha256_hex, cue_count


def _read_upload_bounded(upload: UploadFile) -> bytes:
    """Read at most MAX_SUBTITLE_BYTES + 1 bytes without loading unbounded memory."""
    upload.file.seek(0)
    data = upload.file.read(MAX_SUBTITLE_BYTES + 1)
    if len(data) > MAX_SUBTITLE_BYTES:
        raise CodedHTTPException(
            status_code=400,
            detail=f"Subtitle file too large. Maximum size is {MAX_SUBTITLE_BYTES // (1024 * 1024)} MiB.",
            code=SUBTITLE_TOO_LARGE,
        )
    return data


def _resolve_contained_path(root: Path, rel_key: str) -> Path:
    """Resolve a storage key strictly inside *root*, rejecting traversal and symlinks."""
    if not rel_key or "\x00" in rel_key or "\\" in rel_key or rel_key.startswith("/"):
        raise CodedHTTPException(
            status_code=400,
            detail="Invalid subtitle storage key.",
            code=SUBTITLE_STORAGE_ERROR,
        )
    parts = rel_key.split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise CodedHTTPException(
            status_code=400,
            detail="Unsafe subtitle storage key path segment.",
            code=SUBTITLE_STORAGE_ERROR,
        )

    root_resolved = root.resolve()
    candidate = root_resolved.joinpath(*parts)
    # Reject symlinks anywhere along the target hierarchy
    cur = root_resolved
    if cur.exists() and cur.is_symlink():
        raise CodedHTTPException(
            status_code=500,
            detail="Subtitle storage root cannot be a symlink.",
            code=SUBTITLE_STORAGE_ERROR,
        )
    for part in parts:
        cur = cur / part
        if cur.exists() and cur.is_symlink():
            raise CodedHTTPException(
                status_code=500,
                detail="Unsafe symlink detected in subtitle storage path.",
                code=SUBTITLE_STORAGE_ERROR,
            )

    resolved = candidate.resolve()
    if not resolved.is_relative_to(root_resolved):
        raise CodedHTTPException(
            status_code=400,
            detail="Subtitle path escaped storage boundary.",
            code=SUBTITLE_STORAGE_ERROR,
        )
    return resolved


def _stage_and_publish(movie_id: UUID, content_bytes: bytes) -> str:
    """
    Write validated WebVTT bytes to a non-public staging file, then move into
    the server-generated subtitle storage path. Returns relative storage_key.
    """
    staging_root = get_subtitle_staging_root()
    storage_root = get_subtitle_storage_root()
    staging_root.mkdir(parents=True, exist_ok=True)
    storage_root.mkdir(parents=True, exist_ok=True)

    storage_key = f"movie_{movie_id}/{uuid.uuid4().hex}.vtt"
    target_path = _resolve_contained_path(storage_root, storage_key)
    staged_path = staging_root / f"stage_{uuid.uuid4().hex}.vtt"

    try:
        with open(staged_path, "wb") as f:
            f.write(content_bytes)
            f.flush()
            os.fsync(f.fileno())
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(staged_path), str(target_path))
    except OSError as exc:
        logger.exception("Failed staging/publishing subtitle file for movie %s", movie_id)
        for p in (staged_path, target_path):
            try:
                if p.exists():
                    p.unlink()
            except OSError:
                pass
        raise CodedHTTPException(
            status_code=500,
            detail="Failed to store subtitle file safely.",
            code=SUBTITLE_STORAGE_ERROR,
        ) from exc

    return storage_key


def _cleanup_storage_key(storage_key: str) -> bool:
    """Best-effort delete of a stored subtitle file. Returns True if removed or absent."""
    try:
        target = _resolve_contained_path(get_subtitle_storage_root(), storage_key)
        if target.exists():
            target.unlink()
        return True
    except Exception as exc:
        logger.warning("Orphan subtitle file cleanup failed for %s: %s", storage_key, exc)
        return False


def _ensure_movie_exists(db: Session, movie_id: UUID) -> Movie:
    movie = db.query(Movie).filter(Movie.id == movie_id).first()
    if movie is None:
        raise CodedHTTPException(
            status_code=404,
            detail="Movie not found.",
            code=MOVIE_NOT_FOUND,
        )
    return movie


def _lock_movie_for_subtitle_mutation(db: Session, movie_id: UUID) -> Movie:
    """
    Acquire a row-level lock on the parent Movie before mutating subtitles.

    Consistent lock order (Movie parent row -> MovieSubtitle child rows)
    prevents PostgreSQL READ COMMITTED race conditions and deadlocks when
    toggling defaults, counting toward MAX_SUBTITLES_PER_MOVIE, or replacing
    tracks concurrently.
    """
    query = db.query(Movie).filter(Movie.id == movie_id)
    if db.bind is not None and db.bind.dialect.name.startswith("postgres"):
        query = query.with_for_update()
    movie = query.first()
    if movie is None:
        raise CodedHTTPException(
            status_code=404,
            detail="Movie not found.",
            code=MOVIE_NOT_FOUND,
        )
    return movie


def _clear_default_tracks(db: Session, movie_id: UUID, exclude_id: UUID | None = None) -> None:
    query = db.query(MovieSubtitle).filter(
        MovieSubtitle.movie_id == movie_id,
        MovieSubtitle.is_default.is_(True),
    )
    if exclude_id is not None:
        query = query.filter(MovieSubtitle.id != exclude_id)
    if db.bind is not None and db.bind.dialect.name.startswith("postgres"):
        query = query.with_for_update()
    cleared = False
    for row in query.all():
        row.is_default = False
        cleared = True
    if cleared:
        # Flush UPDATE before inserting/updating a new default track so partial
        # unique index uq_movie_subtitles_one_default sees 0 active defaults.
        db.flush()


def list_subtitles(db: Session, movie_id: UUID) -> list[MovieSubtitle]:
    _ensure_movie_exists(db, movie_id)
    return (
        db.query(MovieSubtitle)
        .filter(MovieSubtitle.movie_id == movie_id)
        .order_by(MovieSubtitle.is_default.desc(), MovieSubtitle.language_code.asc())
        .all()
    )


def _check_create_preconditions(db: Session, movie_id: UUID, norm_lang: str) -> None:
    existing_count = db.query(MovieSubtitle).filter(MovieSubtitle.movie_id == movie_id).count()
    if existing_count >= MAX_SUBTITLES_PER_MOVIE:
        raise CodedHTTPException(
            status_code=400,
            detail=f"A movie can have at most {MAX_SUBTITLES_PER_MOVIE} subtitle tracks.",
            code=SUBTITLE_LIMIT_EXCEEDED,
        )

    dup = (
        db.query(MovieSubtitle)
        .filter(
            MovieSubtitle.movie_id == movie_id,
            MovieSubtitle.language_code == norm_lang,
        )
        .first()
    )
    if dup is not None:
        raise CodedHTTPException(
            status_code=409,
            detail=f"A subtitle track for language '{norm_lang}' already exists on this movie.",
            code=SUBTITLE_DUPLICATE_LANGUAGE,
        )


def create_subtitle(
    db: Session,
    movie_id: UUID,
    file: UploadFile,
    language_code: str,
    label: str,
    is_default: bool = False,
) -> MovieSubtitle:
    _ensure_movie_exists(db, movie_id)
    norm_lang = normalize_language_code(language_code)
    clean_label = validate_label(label)
    _check_create_preconditions(db, movie_id, norm_lang)

    # Read, validate, and stage outside the critical parent row lock.
    raw_bytes = _read_upload_bounded(file)
    norm_bytes, sha256_hex, _cue_count = validate_webvtt_bytes(raw_bytes, file.filename)
    storage_key = _stage_and_publish(movie_id, norm_bytes)

    try:
        _lock_movie_for_subtitle_mutation(db, movie_id)
        _check_create_preconditions(db, movie_id, norm_lang)

        now = datetime.now(UTC)
        subtitle = MovieSubtitle(
            movie_id=movie_id,
            language_code=norm_lang,
            label=clean_label,
            storage_key=storage_key,
            is_default=bool(is_default),
            file_size=len(norm_bytes),
            content_sha256=sha256_hex,
            created_at=now,
            updated_at=now,
        )

        if is_default:
            _clear_default_tracks(db, movie_id)
        db.add(subtitle)
        db.commit()
    except CodedHTTPException:
        db.rollback()
        _cleanup_storage_key(storage_key)
        raise
    except IntegrityError as exc:
        db.rollback()
        _cleanup_storage_key(storage_key)
        if is_unique_violation(exc):
            raise CodedHTTPException(
                status_code=409,
                detail=f"Subtitle constraint conflict for language '{norm_lang}' on this movie.",
                code=SUBTITLE_DUPLICATE_LANGUAGE,
            ) from exc
        raise CodedHTTPException(
            status_code=500,
            detail="Failed to save subtitle metadata.",
            code=SUBTITLE_STORAGE_ERROR,
        ) from exc
    except Exception as exc:
        db.rollback()
        _cleanup_storage_key(storage_key)
        raise CodedHTTPException(
            status_code=500,
            detail="Failed to save subtitle metadata.",
            code=SUBTITLE_STORAGE_ERROR,
        ) from exc

    db.refresh(subtitle)
    return subtitle


def _get_owned_subtitle(db: Session, movie_id: UUID, subtitle_id: UUID) -> MovieSubtitle:
    _ensure_movie_exists(db, movie_id)
    sub = (
        db.query(MovieSubtitle)
        .filter(MovieSubtitle.id == subtitle_id, MovieSubtitle.movie_id == movie_id)
        .populate_existing()
        .first()
    )
    if sub is None:
        raise CodedHTTPException(
            status_code=404,
            detail="Subtitle track not found for this movie.",
            code=SUBTITLE_NOT_FOUND,
        )
    return sub


def update_subtitle(
    db: Session,
    movie_id: UUID,
    subtitle_id: UUID,
    *,
    label: str | None = None,
    is_default: bool | None = None,
) -> MovieSubtitle:
    clean_label = validate_label(label) if label is not None else None

    _lock_movie_for_subtitle_mutation(db, movie_id)
    sub = _get_owned_subtitle(db, movie_id, subtitle_id)

    if clean_label is not None:
        sub.label = clean_label

    if is_default is not None:
        if is_default:
            _clear_default_tracks(db, movie_id, exclude_id=sub.id)
        sub.is_default = bool(is_default)

    sub.updated_at = datetime.now(UTC)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise CodedHTTPException(
            status_code=409,
            detail="Concurrent default subtitle conflict.",
            code=SUBTITLE_DUPLICATE_LANGUAGE,
        ) from exc
    except Exception as exc:
        db.rollback()
        raise CodedHTTPException(
            status_code=500,
            detail="Failed to update subtitle metadata.",
            code=SUBTITLE_STORAGE_ERROR,
        ) from exc

    db.refresh(sub)
    return sub


def replace_subtitle_file(
    db: Session,
    movie_id: UUID,
    subtitle_id: UUID,
    file: UploadFile,
) -> MovieSubtitle:
    _get_owned_subtitle(db, movie_id, subtitle_id)

    # Validate & publish new file outside parent lock.
    raw_bytes = _read_upload_bounded(file)
    norm_bytes, sha256_hex, _cue_count = validate_webvtt_bytes(raw_bytes, file.filename)
    new_storage_key = _stage_and_publish(movie_id, norm_bytes)

    try:
        _lock_movie_for_subtitle_mutation(db, movie_id)
        sub = _get_owned_subtitle(db, movie_id, subtitle_id)
        old_storage_key = sub.storage_key

        sub.storage_key = new_storage_key
        sub.file_size = len(norm_bytes)
        sub.content_sha256 = sha256_hex
        sub.updated_at = datetime.now(UTC)

        db.commit()
    except CodedHTTPException:
        db.rollback()
        _cleanup_storage_key(new_storage_key)
        raise
    except Exception as exc:
        db.rollback()
        _cleanup_storage_key(new_storage_key)
        raise CodedHTTPException(
            status_code=500,
            detail="Failed to commit replaced subtitle file.",
            code=SUBTITLE_STORAGE_ERROR,
        ) from exc

    db.refresh(sub)
    # Remove old file only after DB commit succeeds
    if old_storage_key and old_storage_key != new_storage_key:
        _cleanup_storage_key(old_storage_key)
    return sub


def delete_subtitle(db: Session, movie_id: UUID, subtitle_id: UUID) -> tuple[bool, bool]:
    _lock_movie_for_subtitle_mutation(db, movie_id)
    sub = _get_owned_subtitle(db, movie_id, subtitle_id)
    storage_key = sub.storage_key
    db.delete(sub)
    try:
        db.commit()
    except Exception as exc:
        db.rollback()
        raise CodedHTTPException(
            status_code=500,
            detail="Failed to delete subtitle metadata.",
            code=SUBTITLE_STORAGE_ERROR,
        ) from exc

    file_cleaned = _cleanup_storage_key(storage_key)
    return True, file_cleaned


def cleanup_movie_subtitles_files(storage_keys: list[str], movie_id: UUID) -> None:
    """Clean up all subtitle files and the movie's subtitle folder after movie deletion."""
    for key in storage_keys:
        _cleanup_storage_key(key)
    try:
        movie_dir = _resolve_contained_path(get_subtitle_storage_root(), f"movie_{movie_id}")
        if movie_dir.exists() and movie_dir.is_dir():
            shutil.rmtree(movie_dir, ignore_errors=True)
    except Exception as exc:
        logger.warning("Failed removing subtitle directory for deleted movie %s: %s", movie_id, exc)


def get_subtitle_file_for_serving(
    db: Session,
    movie_id: UUID,
    subtitle_id: UUID,
) -> tuple[Path, MovieSubtitle]:
    sub = _get_owned_subtitle(db, movie_id, subtitle_id)
    file_path = _resolve_contained_path(get_subtitle_storage_root(), sub.storage_key)
    if not file_path.is_file():
        raise CodedHTTPException(
            status_code=404,
            detail="Subtitle file not found on storage.",
            code=SUBTITLE_NOT_FOUND,
        )
    return file_path, sub
