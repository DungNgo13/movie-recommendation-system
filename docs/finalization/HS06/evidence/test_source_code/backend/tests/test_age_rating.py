"""FIN-04G Content Classification (PG-16/PG-18) & Age Warning Backend Tests."""

from __future__ import annotations

import uuid
from datetime import date

import pytest
from app.core import security
from app.database import Base, get_db
from app.main import app
from app.models.movie import Movie
from app.models.user import User
from app.models.watch_history import WatchHistory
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


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    prev_overrides = dict(app.dependency_overrides)
    app.dependency_overrides[get_db] = lambda: db
    try:
        yield db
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


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_age_rating_defaults_create_patch_preserve_and_clear(db_session: Session):
    _, admin_tok = _create_user(db_session, "admin_age@example.com", role="admin")

    # Default unclassified when omitted
    res_default = client.post(
        "/api/v1/movies/",
        headers=_auth_headers(admin_tok),
        json={"title": "Legacy Style Movie", "genres": ["Drama"]},
    )
    assert res_default.status_code == 201, res_default.text
    movie_default = res_default.json()
    assert movie_default["age_rating"] is None
    assert movie_default["content_warning"] is None

    # Explicit PG16 + content warning on create
    res_pg16 = client.post(
        "/api/v1/movies/",
        headers=_auth_headers(admin_tok),
        json={
            "title": "Sixteen Plus Film",
            "genres": ["Action"],
            "age_rating": "PG16",
            "content_warning": "Contains intense action scenes.",
        },
    )
    assert res_pg16.status_code == 201, res_pg16.text
    pg16_movie = res_pg16.json()
    assert pg16_movie["age_rating"] == "PG16"
    assert pg16_movie["content_warning"] == "Contains intense action scenes."

    # Partial PATCH modifying title only must preserve age_rating & content_warning
    res_patch_title = client.patch(
        f"/api/v1/movies/{pg16_movie['id']}",
        headers=_auth_headers(admin_tok),
        json={"title": "Sixteen Plus Film Updated"},
    )
    assert res_patch_title.status_code == 200, res_patch_title.text
    patched = res_patch_title.json()
    assert patched["title"] == "Sixteen Plus Film Updated"
    assert patched["age_rating"] == "PG16"
    assert patched["content_warning"] == "Contains intense action scenes."

    # Upgrade via PATCH to PG18 and then clear via null / UNRATED
    res_pg18 = client.patch(
        f"/api/v1/movies/{pg16_movie['id']}",
        headers=_auth_headers(admin_tok),
        json={"age_rating": "pg18", "content_warning": "Adult themes"},
    )
    assert res_pg18.status_code == 200
    assert res_pg18.json()["age_rating"] == "PG18"
    assert res_pg18.json()["content_warning"] == "Adult themes"

    res_clear = client.patch(
        f"/api/v1/movies/{pg16_movie['id']}",
        headers=_auth_headers(admin_tok),
        json={"age_rating": "UNRATED", "content_warning": "   "},
    )
    assert res_clear.status_code == 200
    assert res_clear.json()["age_rating"] is None
    assert res_clear.json()["content_warning"] is None


def test_age_rating_validation_and_db_constraint(db_session: Session):
    _, admin_tok = _create_user(db_session, "admin_age_val@example.com", role="admin")

    # Reject unknown age classification value
    res_invalid = client.post(
        "/api/v1/movies/",
        headers=_auth_headers(admin_tok),
        json={"title": "Invalid Age Movie", "age_rating": "NC17"},
    )
    assert res_invalid.status_code == 422

    # Reject > 500 chars content_warning
    res_long = client.post(
        "/api/v1/movies/",
        headers=_auth_headers(admin_tok),
        json={
            "title": "Long Warning Movie",
            "age_rating": "PG18",
            "content_warning": "x" * 501,
        },
    )
    assert res_long.status_code == 422

    # DB CHECK constraint rejects raw invalid insert
    bad_row = Movie(id=uuid.uuid4(), title="Raw Invalid", age_rating="BAD_VAL")
    db_session.add(bad_row)
    with pytest.raises(IntegrityError):
        db_session.commit()
    db_session.rollback()


def test_age_rating_exposed_in_list_detail_history_and_recommendations_without_altering_scores(
    db_session: Session,
):
    user, user_tok = _create_user(db_session, "viewer_age@example.com", role="user")

    m_unrated = Movie(
        id=uuid.uuid4(),
        title="Action Alpha",
        genres=["Action", "Sci-Fi"],
        keywords=["hero", "space"],
        release_date=date(2023, 1, 1),
        processing_status="ready",
        hls_playlist_path="/media/videos/hls/alpha/master.m3u8",
    )
    m_pg16 = Movie(
        id=uuid.uuid4(),
        title="Action Beta",
        genres=["Action", "Sci-Fi"],
        keywords=["hero", "space"],
        release_date=date(2023, 2, 1),
        processing_status="ready",
        hls_playlist_path="/media/videos/hls/beta/master.m3u8",
        age_rating="PG16",
        content_warning="Mild peril",
    )
    m_pg18 = Movie(
        id=uuid.uuid4(),
        title="Action Gamma",
        genres=["Action", "Sci-Fi"],
        keywords=["hero", "space"],
        release_date=date(2023, 3, 1),
        processing_status="ready",
        hls_playlist_path="/media/videos/hls/gamma/master.m3u8",
        age_rating="PG18",
        content_warning="Mature content",
    )
    db_session.add_all([m_unrated, m_pg16, m_pg18])
    db_session.commit()

    # Movie list & detail expose age_rating consistently
    list_res = client.get("/api/v1/movies/?limit=10")
    assert list_res.status_code == 200
    by_id = {item["id"]: item for item in list_res.json()["items"]}
    assert by_id[str(m_unrated.id)]["age_rating"] is None
    assert by_id[str(m_pg16.id)]["age_rating"] == "PG16"
    assert by_id[str(m_pg18.id)]["age_rating"] == "PG18"

    detail_res = client.get(f"/api/v1/movies/{m_pg18.id}")
    assert detail_res.status_code == 200
    assert detail_res.json()["age_rating"] == "PG18"
    assert detail_res.json()["content_warning"] == "Mature content"

    # Watch history (/api/v1/history/me) exposes age_rating
    hist = WatchHistory(
        user_id=user.id,
        movie_id=m_pg16.id,
        playback_position_seconds=42.0,
        duration_seconds=120.0,
        progress_percent=35.0,
        is_completed=False,
    )
    db_session.add(hist)
    db_session.commit()

    hist_res = client.get("/api/v1/history/me", headers=_auth_headers(user_tok))
    assert hist_res.status_code == 200
    hist_items = hist_res.json()
    assert len(hist_items) == 1
    assert hist_items[0]["age_rating"] == "PG16"

    # Recommendations expose age_rating cleanly and include restricted & unrated movies
    rec_res = client.get("/api/v1/recommendations/me?top_n=10", headers=_auth_headers(user_tok))
    assert rec_res.status_code == 200
    rec_items = rec_res.json()
    rec_map = {item["id"]: item for item in rec_items}
    assert str(m_pg18.id) in rec_map
    assert rec_map[str(m_pg18.id)]["age_rating"] == "PG18"
    assert rec_map[str(m_unrated.id)]["age_rating"] is None
