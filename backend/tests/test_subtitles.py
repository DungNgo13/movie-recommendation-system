"""FIN-04G WebVTT Subtitle Backend, Validation, Security & Lifecycle Tests."""

from __future__ import annotations

import uuid
from pathlib import Path
from unittest.mock import patch

import pytest
from app.core import security
from app.database import Base, get_db
from app.main import app
from app.models.movie import Movie
from app.models.movie_subtitle import MovieSubtitle
from app.models.user import User
from app.services import subtitle_service
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)


@event.listens_for(engine, "connect")
def _enable_sqlite_fks(dbapi_conn, _record):
    cur = dbapi_conn.cursor()
    cur.execute("PRAGMA foreign_keys=ON")
    cur.close()


TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
client = TestClient(app)

VALID_VTT_VI = (
    "WEBVTT\n\n"
    "00:00:01.000 --> 00:00:04.000\n"
    "Xin chào thế giới!\n\n"
    "00:00:03.500 --> 00:00:06.500\n"
    "Dòng một\nDòng hai có dấu tiếng Việt.\n"
).encode()

VALID_VTT_EN_BOM = (
    "\ufeffWEBVTT - English synthetic fixture\n\n"
    "1\r\n"
    "00:00:01.000 --> 00:00:04.000 align:start position:0%\r\n"
    "Hello world!\r\n"
).encode("utf-8")


@pytest.fixture
def isolated_env(tmp_path: Path, monkeypatch):
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    prev_overrides = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = lambda: db

    storage_dir = tmp_path / "subtitles"
    staging_dir = tmp_path / "staging"
    monkeypatch.setenv("SUBTITLE_STORAGE_DIR", str(storage_dir))
    monkeypatch.setenv("SUBTITLE_STAGING_DIR", str(staging_dir))

    try:
        yield db, storage_dir, staging_dir
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(prev_overrides)
        db.close()
        Base.metadata.drop_all(bind=engine)


def _create_user(db: Session, email: str, role: str = "user") -> tuple[User, str]:
    pw = "StrongPass1!"
    user = User(
        email=email,
        password_hash=security.hash_password(pw),
        role=role,
        status="active",
        failed_login_attempts=0,
        token_version=0,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    res = client.post("/api/v1/auth/login", json={"email": email, "password": pw})
    assert res.status_code == 200
    return user, res.json()["access_token"]


def _create_movie(db: Session, title: str = "Subtitle Sample") -> Movie:
    movie = Movie(id=uuid.uuid4(), title=title)
    db.add(movie)
    db.commit()
    db.refresh(movie)
    return movie


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_subtitle_crud_lifecycle_and_public_serving(isolated_env):
    db, storage_dir, _ = isolated_env
    _, admin_tok = _create_user(db, "admin_sub@example.com", role="admin")
    movie = _create_movie(db)

    # Upload Vietnamese track as default
    res_vi = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "VI", "label": "Tiếng Việt", "is_default": "true"},
        files={"file": ("vi_subs.vtt", VALID_VTT_VI, "text/vtt")},
    )
    assert res_vi.status_code == 201, res_vi.text
    vi_data = res_vi.json()
    assert vi_data["language_code"] == "vi"
    assert vi_data["is_default"] is True
    assert vi_data["file_size"] == len(VALID_VTT_VI)
    assert vi_data["url"] == f"/api/v1/movies/{movie.id}/subtitles/{vi_data['id']}/file?v={vi_data['content_sha256'][:12]}"

    # Storage file exists inside isolated storage_dir with server-generated uuid filename
    stored_files = list(storage_dir.rglob("*.vtt"))
    assert len(stored_files) == 1
    assert stored_files[0].name != "vi_subs.vtt"

    # Upload English track with UTF-8 BOM and set as new default -> previous default cleared
    res_en = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "en", "label": "English", "is_default": "true"},
        files={"file": ("en.vtt", VALID_VTT_EN_BOM, "application/octet-stream")},
    )
    assert res_en.status_code == 201, res_en.text
    en_data = res_en.json()
    assert en_data["is_default"] is True

    # Admin list verifies only 1 default track exists
    admin_list = client.get(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
    )
    assert admin_list.status_code == 200
    items = admin_list.json()["items"]
    assert len(items) == 2
    assert sum(1 for t in items if t["is_default"]) == 1

    # Public metadata list hides filesystem paths and sha256
    pub_list = client.get(f"/api/v1/movies/{movie.id}/subtitles")
    assert pub_list.status_code == 200
    pub_items = pub_list.json()["items"]
    assert len(pub_items) == 2
    for pub in pub_items:
        assert set(pub.keys()) == {"id", "language_code", "label", "url", "is_default"}
        assert str(storage_dir) not in pub["url"]

    # Serve file verifies Content-Type text/vtt and X-Content-Type-Options: nosniff
    serve_res = client.get(f"/api/v1/movies/{movie.id}/subtitles/{vi_data['id']}/file")
    assert serve_res.status_code == 200
    assert "text/vtt" in serve_res.headers["content-type"].lower()
    assert serve_res.headers.get("x-content-type-options") == "nosniff"
    assert "Xin chào thế giới!" in serve_res.text

    # Patch metadata (label & default switch back to vi)
    patch_res = client.patch(
        f"/api/v1/admin/movies/{movie.id}/subtitles/{vi_data['id']}",
        headers=_auth_headers(admin_tok),
        json={"label": "Tiếng Việt (Chuẩn)", "is_default": True},
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["label"] == "Tiếng Việt (Chuẩn)"
    assert patch_res.json()["is_default"] is True

    # Clear default
    clear_res = client.patch(
        f"/api/v1/admin/movies/{movie.id}/subtitles/{vi_data['id']}",
        headers=_auth_headers(admin_tok),
        json={"is_default": False},
    )
    assert clear_res.status_code == 200
    assert clear_res.json()["is_default"] is False

    # Delete English track -> DB and file deleted
    del_res = client.delete(
        f"/api/v1/admin/movies/{movie.id}/subtitles/{en_data['id']}",
        headers=_auth_headers(admin_tok),
    )
    assert del_res.status_code == 200
    assert del_res.json()["deleted"] is True
    assert del_res.json()["file_cleaned"] is True
    assert len(list(storage_dir.rglob("*.vtt"))) == 1


def test_subtitle_replace_file_cache_safe_and_failure_preserves_old(isolated_env):
    db, storage_dir, staging_dir = isolated_env
    _, admin_tok = _create_user(db, "admin_rep@example.com", role="admin")
    movie = _create_movie(db)

    res = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "en", "label": "English", "is_default": "false"},
        files={"file": ("v1.vtt", VALID_VTT_EN_BOM, "text/vtt")},
    )
    assert res.status_code == 201
    sub_v1 = res.json()
    old_files = list(storage_dir.rglob("*.vtt"))
    assert len(old_files) == 1

    # Failed replacement with invalid VTT preserves old track & file
    bad_rep = client.put(
        f"/api/v1/admin/movies/{movie.id}/subtitles/{sub_v1['id']}/file",
        headers=_auth_headers(admin_tok),
        files={"file": ("bad.vtt", b"NOT_WEBVTT\n", "text/vtt")},
    )
    assert bad_rep.status_code == 400
    assert old_files[0].exists()
    assert len(list(staging_dir.rglob("*"))) == 0

    # Valid replacement creates a new URL/version and removes superseded file
    v2_content = (
        b"WEBVTT\n\n"
        b"00:00:02.000 --> 00:00:05.000\n"
        b"Replaced cue version 2.\n"
    )
    good_rep = client.put(
        f"/api/v1/admin/movies/{movie.id}/subtitles/{sub_v1['id']}/file",
        headers=_auth_headers(admin_tok),
        files={"file": ("v2.vtt", v2_content, "text/vtt")},
    )
    assert good_rep.status_code == 200
    sub_v2 = good_rep.json()
    assert sub_v2["url"] != sub_v1["url"]
    assert not old_files[0].exists()
    current_files = list(storage_dir.rglob("*.vtt"))
    assert len(current_files) == 1


def test_subtitle_rbac_and_not_found_and_mismatch(isolated_env):
    db, _, _ = isolated_env
    _, user_tok = _create_user(db, "viewer@example.com", role="user")
    _, admin_tok = _create_user(db, "admin_rbac@example.com", role="admin")
    movie_a = _create_movie(db, "Movie A")
    movie_b = _create_movie(db, "Movie B")

    # Unauthenticated -> 401
    assert client.get(f"/api/v1/admin/movies/{movie_a.id}/subtitles").status_code == 401
    assert (
        client.post(
            f"/api/v1/admin/movies/{movie_a.id}/subtitles",
            data={"language_code": "vi", "label": "VI", "is_default": "false"},
            files={"file": ("a.vtt", VALID_VTT_VI, "text/vtt")},
        ).status_code
        == 401
    )

    # Non-admin -> 403
    assert (
        client.get(
            f"/api/v1/admin/movies/{movie_a.id}/subtitles",
            headers=_auth_headers(user_tok),
        ).status_code
        == 403
    )
    assert (
        client.post(
            f"/api/v1/admin/movies/{movie_a.id}/subtitles",
            headers=_auth_headers(user_tok),
            data={"language_code": "vi", "label": "VI", "is_default": "false"},
            files={"file": ("a.vtt", VALID_VTT_VI, "text/vtt")},
        ).status_code
        == 403
    )

    # Missing movie -> 404
    missing_id = uuid.uuid4()
    assert (
        client.get(
            f"/api/v1/admin/movies/{missing_id}/subtitles",
            headers=_auth_headers(admin_tok),
        ).status_code
        == 404
    )
    assert client.get(f"/api/v1/movies/{missing_id}/subtitles").status_code == 404

    # Create subtitle on movie A, attempt cross-movie access via movie B -> 404
    sub_res = client.post(
        f"/api/v1/admin/movies/{movie_a.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "en", "label": "English", "is_default": "false"},
        files={"file": ("en.vtt", VALID_VTT_EN_BOM, "text/vtt")},
    )
    sub_id = sub_res.json()["id"]
    assert client.get(f"/api/v1/movies/{movie_b.id}/subtitles/{sub_id}/file").status_code == 404
    assert (
        client.patch(
            f"/api/v1/admin/movies/{movie_b.id}/subtitles/{sub_id}",
            headers=_auth_headers(admin_tok),
            json={"label": "Hacked"},
        ).status_code
        == 404
    )
    assert (
        client.delete(
            f"/api/v1/admin/movies/{movie_b.id}/subtitles/{sub_id}",
            headers=_auth_headers(admin_tok),
        ).status_code
        == 404
    )


@pytest.mark.parametrize(
    "filename,payload,expected_status",
    [
        ("subs.srt", VALID_VTT_VI, 400),
        ("subs.txt", VALID_VTT_VI, 400),
        ("bin.vtt", b"\x00\x01\x02\x03", 400),
        ("bad_utf8.vtt", b"WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n\xff\xfe", 400),
        ("no_header.vtt", b"00:00:01.000 --> 00:00:02.000\nHello", 400),
        ("empty_cues.vtt", b"WEBVTT\n\nNOTE only comment\n", 400),
        ("bad_time.vtt", b"WEBVTT\n\n00:00:05.000 --> 00:00:02.000\nReversed", 400),
        ("xss_script.vtt", b"WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n<script>alert(1)</script>", 400),
        ("xss_onerror.vtt", b"WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n<img src=x onerror=alert(1)>", 400),
    ],
)
def test_subtitle_validation_rejects_malformed_and_unsafe_files(
    isolated_env, filename, payload, expected_status
):
    db, _, staging_dir = isolated_env
    _, admin_tok = _create_user(db, "admin_val@example.com", role="admin")
    movie = _create_movie(db)

    res = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "en", "label": "English", "is_default": "false"},
        files={"file": (filename, payload, "text/vtt")},
    )
    assert res.status_code == expected_status, res.text
    assert len(list(staging_dir.rglob("*"))) == 0


def test_subtitle_rejects_oversize_duplicate_and_track_limit(isolated_env):
    db, _, _ = isolated_env
    _, admin_tok = _create_user(db, "admin_lim@example.com", role="admin")
    movie = _create_movie(db)

    oversize = b"WEBVTT\n\n00:00:01.000 --> 00:00:02.000\n" + (b"a" * (2 * 1024 * 1024 + 64))
    res_big = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "en", "label": "English", "is_default": "false"},
        files={"file": ("big.vtt", oversize, "text/vtt")},
    )
    assert res_big.status_code == 400
    assert res_big.json()["code"] == "subtitle_too_large"

    # Path traversal filename -> safely ignores client filename, stores under server uuid
    res_ok = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "vi", "label": "Tiếng Việt", "is_default": "false"},
        files={"file": ("../../etc/passwd.vtt", VALID_VTT_VI, "text/vtt")},
    )
    assert res_ok.status_code == 201

    # Duplicate normalized language
    res_dup = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "VI", "label": "Vietnamese 2", "is_default": "false"},
        files={"file": ("vi2.vtt", VALID_VTT_VI, "text/vtt")},
    )
    assert res_dup.status_code == 409

    # Track limit (10 tracks max per movie)
    extra_langs = ["en", "ja", "ko", "fr", "de", "es", "it", "pt", "zh"]
    for lang in extra_langs:
        r = client.post(
            f"/api/v1/admin/movies/{movie.id}/subtitles",
            headers=_auth_headers(admin_tok),
            data={"language_code": lang, "label": lang.upper(), "is_default": "false"},
            files={"file": (f"{lang}.vtt", VALID_VTT_EN_BOM, "text/vtt")},
        )
        assert r.status_code == 201

    r_11 = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "ru", "label": "RU", "is_default": "false"},
        files={"file": ("ru.vtt", VALID_VTT_EN_BOM, "text/vtt")},
    )
    assert r_11.status_code == 400


def test_subtitle_movie_deletion_and_commit_compensation(isolated_env):
    db, storage_dir, _ = isolated_env
    _, admin_tok = _create_user(db, "admin_del@example.com", role="admin")
    movie = _create_movie(db, "To Be Deleted")

    res = client.post(
        f"/api/v1/admin/movies/{movie.id}/subtitles",
        headers=_auth_headers(admin_tok),
        data={"language_code": "vi", "label": "Tiếng Việt", "is_default": "true"},
        files={"file": ("vi.vtt", VALID_VTT_VI, "text/vtt")},
    )
    assert res.status_code == 201
    assert len(list(storage_dir.rglob("*.vtt"))) == 1

    # Deleting movie cascades subtitle rows AND removes subtitle storage files
    del_movie = client.delete(
        f"/api/v1/movies/{movie.id}",
        headers=_auth_headers(admin_tok),
    )
    assert del_movie.status_code == 204
    assert db.query(MovieSubtitle).filter(MovieSubtitle.movie_id == movie.id).count() == 0
    assert len(list(storage_dir.rglob("*.vtt"))) == 0

    # Simulate commit failure during create -> staged/published file is compensated cleanly
    movie2 = _create_movie(db, "Rollback Compensation")
    with patch.object(db, "commit", side_effect=RuntimeError("simulated db commit failure")):
        res_fail = client.post(
            f"/api/v1/admin/movies/{movie2.id}/subtitles",
            headers=_auth_headers(admin_tok),
            data={"language_code": "en", "label": "English", "is_default": "false"},
            files={"file": ("en.vtt", VALID_VTT_EN_BOM, "text/vtt")},
        )
    assert res_fail.status_code == 500
    assert len(list(storage_dir.rglob("*.vtt"))) == 0
    assert subtitle_service._resolve_contained_path(storage_dir, f"movie_{movie2.id}/ok.vtt").parent.parent == storage_dir.resolve()


def test_subtitle_partial_unique_index_blocks_second_default_allows_non_defaults(isolated_env):
    """CONC-04: uq_movie_subtitles_one_default rejects a second default row at DB layer."""
    db, _, _ = isolated_env
    movie = _create_movie(db, "Constraint Movie")

    s1 = MovieSubtitle(
        movie_id=movie.id,
        language_code="vi",
        label="Tiếng Việt",
        storage_key=f"movie_{movie.id}/s1.vtt",
        is_default=True,
        file_size=10,
        content_sha256="a" * 64,
    )
    db.add(s1)
    db.commit()

    # Multiple non-default tracks are allowed
    for lang, sk in (("en", "s2.vtt"), ("ja", "s3.vtt")):
        db.add(
            MovieSubtitle(
                movie_id=movie.id,
                language_code=lang,
                label=lang.upper(),
                storage_key=f"movie_{movie.id}/{sk}",
                is_default=False,
                file_size=10,
                content_sha256="b" * 64,
            )
        )
    db.commit()

    # Second default track for same movie is rejected by partial unique index
    dup_default = MovieSubtitle(
        movie_id=movie.id,
        language_code="fr",
        label="Français",
        storage_key=f"movie_{movie.id}/s4.vtt",
        is_default=True,
        file_size=10,
        content_sha256="c" * 64,
    )
    db.add(dup_default)
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()
