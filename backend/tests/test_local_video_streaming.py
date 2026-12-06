"""
FIN-04D1 Backend Local Streaming, Negative Recovery & Security Tests.

Verifies:
  1. Upload security & authorization preservation (unauth 401, non-admin 403,
     suspect admin 403, wrong-purpose JWT 401, revoked token_version 401,
     missing movie 404, filename path-traversal sanitization).
  2. Negative & recovery cases (invalid MIME, empty 0-byte video, real corrupted
     MP4 via FFprobe/FFmpeg -> failed status, missing source -> failed,
     incomplete HLS output verification -> False, duplicate job 409,
     cancellation, server-restart recovery, fallback no-upscaling).
  3. Static media HTTP serving Content-Type headers (.m3u8 and .ts).
"""

from __future__ import annotations

import io
import os
import sys
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core import security
from app.database import Base, get_db
from app.main import app
from app.models.movie import Movie
from app.models.user import User
from app.services import file_storage_service, hls_service


engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
client = TestClient(app)


@pytest.fixture
def isolated_env(tmp_path: Path, monkeypatch):
    """Per-test SQLite DB + isolated media directory."""
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    prev_overrides = dict(app.dependency_overrides)

    def _override_db():
        yield db

    app.dependency_overrides[get_db] = _override_db
    monkeypatch.setattr(file_storage_service, "MEDIA_ROOT", str(tmp_path / "media"))
    monkeypatch.setattr(hls_service, "SessionLocal", TestingSessionLocal)

    try:
        yield db, tmp_path
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(prev_overrides)
        db.close()
        Base.metadata.drop_all(bind=engine)


def _create_user(
    db,
    *,
    email: str,
    role: str = "user",
    status: str = "active",
    token_version: int = 0,
) -> User:
    user = User(
        id=uuid.uuid4(),
        email=email,
        password_hash=security.hash_password("StrongTestPass123!"),
        role=role,
        status=status,
        token_version=token_version,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _create_movie(db, **kwargs) -> Movie:
    defaults = {
        "id": uuid.uuid4(),
        "title": "Streaming Test Movie",
        "overview": "Synthetic test overview",
        "genres": ["Action"],
        "source_storage": "local",
        "processing_status": "idle",
    }
    defaults.update(kwargs)
    movie = Movie(**defaults)
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


def _auth_header(user: User, *, purpose: str = security.TOKEN_PURPOSE_ACCESS) -> dict[str, str]:
    if purpose == security.TOKEN_PURPOSE_ACCESS:
        token = security.create_access_token(
            {"sub": str(user.id), "email": user.email, "role": user.role, "ver": user.token_version}
        )
    else:
        token = security.create_short_lived_token(
            {"sub": str(user.id), "email": user.email, "ver": user.token_version},
            purpose=purpose,
        )
    return {"Authorization": f"Bearer {token}"}


# ─── 1. Security & Authorization Preservation ────────────────────────────────

def test_upload_video_security_gates(isolated_env):
    db, _ = isolated_env
    movie = _create_movie(db)
    user = _create_user(db, email="regular_stream@test.local", role="user")
    admin = _create_user(db, email="admin_stream@test.local", role="admin")
    suspect_admin = _create_user(db, email="suspect_admin@test.local", role="admin", status="suspect")

    payload = {"file": ("clip.mp4", io.BytesIO(b"FAKE_MP4_BYTES"), "video/mp4")}

    # Unauthenticated -> 401
    r_unauth = client.post(f"/api/v1/movies/{movie.id}/video", files=payload)
    assert r_unauth.status_code == 401

    # Non-admin -> 403
    r_non_admin = client.post(
        f"/api/v1/movies/{movie.id}/video",
        files={"file": ("clip.mp4", io.BytesIO(b"FAKE_MP4_BYTES"), "video/mp4")},
        headers=_auth_header(user),
    )
    assert r_non_admin.status_code == 403

    # Suspect locked admin -> 403
    r_suspect = client.post(
        f"/api/v1/movies/{movie.id}/video",
        files={"file": ("clip.mp4", io.BytesIO(b"FAKE_MP4_BYTES"), "video/mp4")},
        headers=_auth_header(suspect_admin),
    )
    assert r_suspect.status_code == 403

    # Wrong-purpose JWT (change_password used as access) -> 401
    r_wrong_purpose = client.post(
        f"/api/v1/movies/{movie.id}/video",
        files={"file": ("clip.mp4", io.BytesIO(b"FAKE_MP4_BYTES"), "video/mp4")},
        headers=_auth_header(admin, purpose=security.TOKEN_PURPOSE_CHANGE_PASSWORD),
    )
    assert r_wrong_purpose.status_code == 401

    # Revoked token_version -> 401
    stale_headers = _auth_header(admin)
    admin.token_version += 1
    db.commit()
    r_stale = client.post(
        f"/api/v1/movies/{movie.id}/video",
        files={"file": ("clip.mp4", io.BytesIO(b"FAKE_MP4_BYTES"), "video/mp4")},
        headers=stale_headers,
    )
    assert r_stale.status_code == 401


def test_upload_and_process_missing_movie_return_404(isolated_env):
    db, _ = isolated_env
    admin = _create_user(db, email="admin_404@test.local", role="admin")
    missing_id = uuid.uuid4()

    r_up = client.post(
        f"/api/v1/movies/{missing_id}/video",
        files={"file": ("clip.mp4", io.BytesIO(b"MP4DATA"), "video/mp4")},
        headers=_auth_header(admin),
    )
    assert r_up.status_code == 404

    r_proc = client.post(
        f"/api/v1/movies/{missing_id}/process-hls",
        headers=_auth_header(admin),
    )
    assert r_proc.status_code == 404


def test_upload_sanitizes_malicious_extension_path_traversal(isolated_env):
    db, tmp_path = isolated_env
    admin = _create_user(db, email="admin_trav@test.local", role="admin")
    movie = _create_movie(db)

    res = client.post(
        f"/api/v1/movies/{movie.id}/video",
        files={
            "file": (
                "../../evil/movie.mp4/../../escape.sh",
                io.BytesIO(b"SMALL_VIDEO_HEADER"),
                "video/x-custom-test",
            )
        },
        headers=_auth_header(admin),
    )
    assert res.status_code == 200
    db.expire_all()
    refreshed = db.query(Movie).filter(Movie.id == movie.id).first()
    stored_path = Path(refreshed.video_source_path)
    expected_dir = (tmp_path / "media" / "videos" / "source" / f"movie_{movie.id}").resolve()
    assert stored_path.resolve().parent == expected_dir
    assert stored_path.name.startswith("source_")
    assert stored_path.suffix == ".sh"


# ─── 2. Negative & Recovery Cases ────────────────────────────────────────────

def test_upload_rejects_empty_and_invalid_mime_videos(isolated_env):
    db, _ = isolated_env
    admin = _create_user(db, email="admin_neg@test.local", role="admin")
    movie = _create_movie(db)
    headers = _auth_header(admin)

    # Invalid MIME type -> 400
    r_bad_mime = client.post(
        f"/api/v1/movies/{movie.id}/video",
        files={"file": ("doc.txt", io.BytesIO(b"hello world"), "text/plain")},
        headers=headers,
    )
    assert r_bad_mime.status_code == 400

    # Empty 0-byte video -> 400
    r_empty = client.post(
        f"/api/v1/movies/{movie.id}/video",
        files={"file": ("empty.mp4", io.BytesIO(b""), "video/mp4")},
        headers=headers,
    )
    assert r_empty.status_code == 400
    assert "empty" in r_empty.json()["detail"].lower()


def test_corrupt_mp4_real_ffmpeg_fails_gracefully_never_stuck(isolated_env):
    db, tmp_path = isolated_env
    corrupt_file = tmp_path / "corrupt.mp4"
    corrupt_file.write_bytes(b"NOT_A_VALID_MP4_HEADER_BYTES" * 16)

    movie = _create_movie(
        db,
        source_storage="local",
        video_source_path=str(corrupt_file),
        processing_status="uploaded",
    )

    # Calls real get_video_dimensions/get_video_duration/ffprobe against corrupt file
    hls_service.process_hls_conversion(movie.id)

    db.expire_all()
    updated = db.query(Movie).filter(Movie.id == movie.id).first()
    assert updated.processing_status == "failed"
    assert updated.processing_step == "Failed"
    assert updated.processing_error
    assert updated.hls_playlist_path is None


def test_missing_source_file_transitions_to_failed(isolated_env):
    db, tmp_path = isolated_env
    missing_path = str(tmp_path / "does_not_exist.mp4")
    movie = _create_movie(
        db,
        source_storage="local",
        video_source_path=missing_path,
        processing_status="uploaded",
    )

    hls_service.process_hls_conversion(movie.id)

    db.expire_all()
    updated = db.query(Movie).filter(Movie.id == movie.id).first()
    assert updated.processing_status == "failed"
    assert updated.processing_step == "Failed"
    assert updated.hls_playlist_path is None


def test_duplicate_process_hls_returns_409_when_already_processing(isolated_env):
    db, tmp_path = isolated_env
    admin = _create_user(db, email="admin_dup@test.local", role="admin")
    src = tmp_path / "source.mp4"
    src.write_bytes(b"FAKE_SOURCE")
    movie = _create_movie(
        db,
        source_storage="local",
        video_source_path=str(src),
        processing_status="processing",
    )

    res = client.post(
        f"/api/v1/movies/{movie.id}/process-hls",
        headers=_auth_header(admin),
    )
    assert res.status_code == 409


def test_verify_hls_output_rejects_incomplete_variants_and_empty_segments(tmp_path: Path):
    out_dir = tmp_path / "hls_broken"
    out_dir.mkdir()
    master = out_dir / "master.m3u8"
    master.write_text("#EXTM3U\n#EXT-X-STREAM-INF:BANDWIDTH=800000\nv0_playlist.m3u8\n")

    # Variant playlist missing #EXT-X-ENDLIST (truncated encode)
    variant = out_dir / "v0_playlist.m3u8"
    variant.write_text("#EXTM3U\n#EXT-X-TARGETDURATION:10\n#EXTINF:10.0,\nv0_segment_000.ts\n")
    seg = out_dir / "v0_segment_000.ts"
    seg.write_bytes(b"\x47\x00\x01")
    assert hls_service._verify_hls_output(str(master), str(out_dir)) is False

    # Add #EXT-X-ENDLIST -> passes when segment is non-empty
    variant.write_text(
        "#EXTM3U\n#EXT-X-TARGETDURATION:10\n#EXTINF:10.0,\nv0_segment_000.ts\n#EXT-X-ENDLIST\n"
    )
    assert hls_service._verify_hls_output(str(master), str(out_dir)) is True

    # Empty 0-byte segment -> rejected
    seg.write_bytes(b"")
    assert hls_service._verify_hls_output(str(master), str(out_dir)) is False

    # Missing referenced segment -> rejected
    seg.unlink()
    assert hls_service._verify_hls_output(str(master), str(out_dir)) is False


def test_single_quality_fallback_respects_source_resolution_no_upscale():
    assert hls_service.select_hls_qualities(480) == [
        ("v360p", 360, "800k"),
        ("v480p", 480, "1200k"),
    ]
    cmd_360, _ = hls_service._build_single_quality_cmd("in.mp4", "out", False, source_height=360)
    assert "scale=-2:360" in cmd_360
    cmd_1080, _ = hls_service._build_single_quality_cmd("in.mp4", "out", True, source_height=1080)
    assert "scale=-2:480" in cmd_1080


def test_cancel_and_restart_recovery_mark_interrupted_movies_failed(isolated_env):
    db, _ = isolated_env
    admin = _create_user(db, email="admin_rec@test.local", role="admin")
    m_cancel = _create_movie(db, processing_status="processing")
    m_stuck = _create_movie(db, processing_status="processing")

    r_cancel = client.post(
        f"/api/v1/movies/{m_cancel.id}/cancel-encode",
        headers=_auth_header(admin),
    )
    assert r_cancel.status_code == 200

    recovered = hls_service.recover_stuck_encodes(db=db)
    assert m_stuck.id in recovered

    db.expire_all()
    assert db.query(Movie).filter(Movie.id == m_cancel.id).first().processing_status == "failed"
    stuck_after = db.query(Movie).filter(Movie.id == m_stuck.id).first()
    assert stuck_after.processing_status == "failed"
    assert stuck_after.processing_step == "Interrupted"


def test_media_static_mount_serves_hls_with_correct_mime_types():
    hls_dir = Path("media/videos/hls/movie_mime_probe_test")
    hls_dir.mkdir(parents=True, exist_ok=True)
    m3u8_file = hls_dir / "master.m3u8"
    ts_file = hls_dir / "v0_segment_000.ts"
    try:
        m3u8_file.write_text("#EXTM3U\n#EXT-X-VERSION:3\n")
        ts_file.write_bytes(b"\x47\x40\x00\x10" + b"\xff" * 184)

        r_m3u8 = client.get("/media/videos/hls/movie_mime_probe_test/master.m3u8")
        assert r_m3u8.status_code == 200
        assert r_m3u8.headers["content-type"].startswith("application/vnd.apple.mpegurl")

        r_ts = client.get("/media/videos/hls/movie_mime_probe_test/v0_segment_000.ts")
        assert r_ts.status_code == 200
        assert r_ts.headers["content-type"].startswith("video/mp2t")
    finally:
        for p in (m3u8_file, ts_file):
            if p.exists():
                p.unlink()
        if hls_dir.exists():
            hls_dir.rmdir()
