"""Risk-based unit and API tests for history, avatar, movie_assets, and favorite services."""

from __future__ import annotations

import io
import uuid
from datetime import date

import pytest
from app.core import security
from app.database import Base, get_db
from app.main import app
from app.models.movie import Movie
from app.models.user import User
from app.services import avatar_service, favorite_service, history_service
from app.services.movie_lookup import MovieNotFoundError
from fastapi import HTTPException, UploadFile
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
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


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    app.dependency_overrides[get_db] = lambda: db
    try:
        yield db
    finally:
        app.dependency_overrides.pop(get_db, None)
        db.close()
        Base.metadata.drop_all(bind=engine)


def _seed_user_and_movie(db: Session, role: str = "user") -> tuple[User, str, Movie]:
    pw = "StrongPass1!"
    user = User(
        email=f"{role}_{uuid.uuid4().hex[:6]}@example.com",
        password_hash=security.hash_password(pw),
        role=role,
        status="active",
        token_version=0,
    )
    movie = Movie(title="Service Test Movie", release_date=date(2025, 6, 1))
    db.add_all([user, movie])
    db.commit()
    db.refresh(user)
    db.refresh(movie)
    tok = client.post("/api/v1/auth/login", json={"email": user.email, "password": pw}).json()["access_token"]
    return user, tok, movie


def test_history_service_save_resume_record_and_list(db_session: Session):
    user, _, movie = _seed_user_and_movie(db_session)

    # Initial state
    assert history_service.get_watch_progress(db_session, user.id, movie.id) is None
    assert history_service.get_movie_watch_status(db_session, user.id, movie.id) is None

    # Save mid-watch progress
    entry = history_service.save_watch_progress(db_session, user.id, movie.id, 120, 600, 20.0)
    assert entry.is_completed is False
    prog = history_service.get_watch_progress(db_session, user.id, movie.id)
    assert prog is not None and prog["current_time_seconds"] == 120

    # Complete threshold >= 95% resets resume position to 0
    completed = history_service.save_watch_progress(db_session, user.id, movie.id, 580, 600, 96.7)
    assert completed.is_completed is True
    prog_done = history_service.get_watch_progress(db_session, user.id, movie.id)
    assert prog_done is not None and prog_done["current_time_seconds"] == 0

    # Legacy record_watch insert & update
    movie2 = Movie(title="Legacy Watch Movie")
    db_session.add(movie2)
    db_session.commit()
    db_session.refresh(movie2)
    history_service.record_watch(db_session, user.id, movie2.id, 45)
    history_service.record_watch(db_session, user.id, movie2.id, 90)
    status_legacy = history_service.get_movie_watch_status(db_session, user.id, movie2.id)
    assert status_legacy is not None and status_legacy["playback_position_seconds"] == 90

    hist_list = history_service.get_user_history(db_session, user.id, limit=10)
    assert len(hist_list) == 2
    assert {item["title"] for item in hist_list} == {"Service Test Movie", "Legacy Watch Movie"}

    with pytest.raises(MovieNotFoundError):
        history_service.record_watch(db_session, user.id, uuid.uuid4(), 10)


def test_avatar_service_validation_storage_and_cleanup(db_session: Session, tmp_path, monkeypatch):
    user, _, _ = _seed_user_and_movie(db_session)
    monkeypatch.setattr(avatar_service, "AVATAR_DIR", str(tmp_path / "avatars"))

    bad_type = UploadFile(filename="bad.txt", file=io.BytesIO(b"hello"), headers={"content-type": "text/plain"})
    with pytest.raises(HTTPException) as exc1:
        avatar_service.upload_avatar(db_session, user, bad_type)
    assert exc1.value.status_code == 400

    oversize = UploadFile(
        filename="big.png",
        file=io.BytesIO(b"x" * (avatar_service.MAX_AVATAR_BYTES + 1)),
        headers={"content-type": "image/png"},
    )
    with pytest.raises(HTTPException) as exc2:
        avatar_service.upload_avatar(db_session, user, oversize)
    assert exc2.value.status_code == 400

    first = UploadFile(filename="a1.png", file=io.BytesIO(b"png-bytes-1"), headers={"content-type": "image/png"})
    updated1 = avatar_service.upload_avatar(db_session, user, first)
    first_path = updated1.avatar_path
    assert first_path and tmp_path.joinpath("avatars").exists()

    second = UploadFile(filename="a2.webp", file=io.BytesIO(b"webp-bytes-2"), headers={"content-type": "image/webp"})
    updated2 = avatar_service.upload_avatar(db_session, user, second)
    assert updated2.avatar_path != first_path
    assert not tmp_path.joinpath(first_path).exists()


def test_movie_assets_router_and_favorite_service(db_session: Session):
    user, user_tok, movie = _seed_user_and_movie(db_session, role="user")
    _, admin_tok, _ = _seed_user_and_movie(db_session, role="admin")
    admin_hdr = {"Authorization": f"Bearer {admin_tok}"}
    user_hdr = {"Authorization": f"Bearer {user_tok}"}

    # Assets RBAC + CRUD + 404s
    assert client.post(
        f"/api/v1/movies/{movie.id}/assets",
        json={"asset_type": "poster", "url": "https://example.com/p.jpg"},
        headers=user_hdr,
    ).status_code == 403

    assert client.post(
        f"/api/v1/movies/{uuid.uuid4()}/assets",
        json={"asset_type": "poster", "url": "https://example.com/p.jpg"},
        headers=admin_hdr,
    ).status_code == 404

    r_create = client.post(
        f"/api/v1/movies/{movie.id}/assets",
        json={"asset_type": "poster", "url": "https://example.com/p.jpg", "media_rights_status": "safe_to_use"},
        headers=admin_hdr,
    )
    assert r_create.status_code == 201
    asset_id = r_create.json()["id"]

    r_list = client.get(f"/api/v1/movies/{movie.id}/assets")
    assert r_list.status_code == 200 and r_list.json()["total"] == 1

    assert client.delete(f"/api/v1/movies/{movie.id}/assets/{asset_id}", headers=admin_hdr).status_code == 204
    assert client.delete(f"/api/v1/movies/{movie.id}/assets/{uuid.uuid4()}", headers=admin_hdr).status_code == 404

    # Favorite service unit edge cases
    assert favorite_service.add_favorite(db_session, user.id, movie.id) is True
    assert favorite_service.add_favorite(db_session, user.id, movie.id) is False
    favs = favorite_service.get_user_favorites(db_session, user.id)
    assert len(favs) == 1 and favs[0]["title"] == movie.title
    assert favorite_service.remove_favorite(db_session, user.id, movie.id) is True
    assert favorite_service.remove_favorite(db_session, user.id, movie.id) is False
    with pytest.raises(MovieNotFoundError):
        favorite_service.add_favorite(db_session, user.id, uuid.uuid4())


def test_movie_service_crud_filters_and_metadata_fields(db_session: Session):
    from app.schemas.movie import MovieCreateSchema, MovieUpdateSchema
    from app.services import movie_service

    created = movie_service.create_movie(
        db_session,
        MovieCreateSchema(
            title="Rights Rich Movie",
            overview="Overview text",
            genres=["Drama"],
            cast=["Actor Alpha"],
            keywords=["sci-fi", "space"],
            director="Director One",
            keyword_labels_vi={"sci-fi": "Khoa học viễn tưởng"},
            source_name="ArchiveOrg",
            source_url="https://archive.org/details/sample",
            license_type="CC-BY-4.0",
            license_url="https://creativecommons.org/licenses/by/4.0/",
            attribution="Creator X",
            is_public_domain=True,
            media_rights_status="safe_to_use",
            tmdb_id=999001,
            imdb_id="tt9990001",
            original_title="Rights Rich Movie Orig",
            original_language="en",
        ),
    )
    assert created.source_name == "ArchiveOrg"
    assert created.tmdb_id == 999001

    res = movie_service.get_movies(
        db_session,
        cast_member="actor alpha",
        keyword="#sci-fi",
        exclude_id=uuid.uuid4(),
    )
    assert res["total"] == 1 and res["items"][0].id == created.id

    updated = movie_service.update_movie(
        db_session,
        created.id,
        MovieUpdateSchema(title="Updated Rich Movie", keywords=["drama"]),
    )
    assert updated is not None and updated.title == "Updated Rich Movie"
    assert movie_service.update_movie(db_session, uuid.uuid4(), MovieUpdateSchema(title="X")) is None

    assert movie_service.delete_movie(db_session, created.id) is True
    assert movie_service.delete_movie(db_session, created.id) is False


def test_rating_service_and_movie_asset_service_cleanup(db_session: Session, tmp_path, monkeypatch):
    from app.services import file_storage_service, movie_asset_service, rating_service

    user, _, movie = _seed_user_and_movie(db_session)

    # Rating service: create, update, list, checked lookup, missing movie
    r1 = rating_service.upsert_rating(db_session, user.id, movie.id, 4)
    assert r1.rating == 4
    r2 = rating_service.upsert_rating(db_session, user.id, movie.id, 5)
    assert r2.id == r1.id and r2.rating == 5
    checked = rating_service.get_user_rating_for_movie_checked(db_session, user.id, movie.id)
    assert checked is not None and checked.rating == 5
    assert len(rating_service.get_user_ratings(db_session, user.id)) == 1
    with pytest.raises(MovieNotFoundError):
        rating_service.get_user_rating_for_movie_checked(db_session, user.id, uuid.uuid4())
    with pytest.raises(MovieNotFoundError):
        rating_service.upsert_rating(db_session, user.id, uuid.uuid4(), 3)

    # movie_asset_service: 404s + image + video replacement cleans old source & hls dir
    monkeypatch.setattr(file_storage_service, "MEDIA_ROOT", str(tmp_path))
    monkeypatch.setattr(movie_asset_service, "MEDIA_ROOT", str(tmp_path), raising=False)
    monkeypatch.setattr(
        movie_asset_service,
        "store_file",
        lambda file, mid, cat, sub: {
            "relative_path": str(tmp_path / f"{cat}_{sub}_{file.filename}"),
            "original_filename": file.filename,
        },
    )

    with pytest.raises(HTTPException) as exc_img:
        movie_asset_service.upload_image_asset(
            db_session, uuid.uuid4(), UploadFile(filename="p.jpg", file=io.BytesIO(b"1")), "poster"
        )
    assert exc_img.value.status_code == 404
    with pytest.raises(HTTPException) as exc_vid:
        movie_asset_service.upload_video_asset(
            db_session, uuid.uuid4(), UploadFile(filename="v.mp4", file=io.BytesIO(b"1"))
        )
    assert exc_vid.value.status_code == 404

    updated_p = movie_asset_service.upload_image_asset(
        db_session, movie.id, UploadFile(filename="poster.jpg", file=io.BytesIO(b"img")), "poster"
    )
    assert "poster.jpg" in (updated_p.poster_path or "")
    updated_b = movie_asset_service.upload_image_asset(
        db_session, movie.id, UploadFile(filename="backdrop.jpg", file=io.BytesIO(b"img")), "backdrop"
    )
    assert "backdrop.jpg" in (updated_b.backdrop_path or "")

    old_src = tmp_path / "old_src.mp4"
    old_src.write_bytes(b"old")
    old_hls_dir = tmp_path / "old_hls"
    old_hls_dir.mkdir()
    (old_hls_dir / "master.m3u8").write_text("#EXTM3U", encoding="utf-8")

    movie.video_source_path = str(old_src)
    movie.hls_playlist_path = str(old_hls_dir / "master.m3u8")
    movie.source_storage = "r2"
    movie.source_object_key = "videos/movie/old.mp4"
    db_session.commit()

    vid_movie = movie_asset_service.upload_video_asset(
        db_session, movie.id, UploadFile(filename="new.mp4", file=io.BytesIO(b"mp4"))
    )
    assert not old_src.exists()
    assert not old_hls_dir.exists()
    assert vid_movie.source_storage == "local"
    assert vid_movie.source_object_key is None
    assert vid_movie.processing_status == "uploaded"


def test_dataset_https_and_redirect_restrictions_mocked(tmp_path, monkeypatch):
    import urllib.request
    import zipfile

    from app.recommendation_evaluation import dataset as ds

    with pytest.raises(ValueError, match="Only HTTPS"):
        ds.download_and_extract_movielens(tmp_path / "d1", url="http://example.com/ml.zip")

    with pytest.raises(ValueError, match="Only HTTPS"):
        ds.download_and_extract_movielens(tmp_path / "d2", url="file:///etc/passwd")

    handler = ds._HttpsOnlyRedirectHandler()
    req = urllib.request.Request("https://files.grouplens.org/a.zip")
    with pytest.raises(ValueError, match="HTTPS redirects"):
        handler.redirect_request(req, None, 302, "Found", {}, "http://downgrade.example.com/a.zip")

    # Mock HTTPS download without network I/O
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for fname in ("movies.csv", "ratings.csv", "tags.csv"):
            zf.writestr(f"ml-latest-small/{fname}", "col\n1\n")
    zip_bytes = buf.getvalue()

    class _FakeResp:
        def __init__(self, payload: bytes):
            self._bio = io.BytesIO(payload)

        def read(self, n: int = -1) -> bytes:
            return self._bio.read(n)

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

    class _FakeOpener:
        def open(self, target_url: str):
            assert target_url.startswith("https://")
            return _FakeResp(zip_bytes)

    monkeypatch.setattr(urllib.request, "build_opener", lambda *handlers: _FakeOpener())
    extracted_dir, digest = ds.download_and_extract_movielens(
        tmp_path / "d3",
        url="https://files.grouplens.org/datasets/movielens/ml-latest-small.zip",
    )
    assert len(digest) == 64
    assert (extracted_dir / "movies.csv").exists()
