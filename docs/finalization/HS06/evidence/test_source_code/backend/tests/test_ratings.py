"""Tests for P0-08 movie existence validation and ratings endpoints."""

from __future__ import annotations

import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core import api_errors, security
from app.database import Base, get_db
from app.main import app
from app.models.movie import Movie
from app.models.rating import Rating
from app.models.user import User
from app.services import rating_service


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


@pytest.fixture
def active_user_token(db_session: Session):
    pw = "StrongPass1!"
    user = User(
        email="rater@example.com",
        password_hash=security.hash_password(pw),
        role="user",
        status="active",
        token_version=0,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    tok = client.post(
        "/api/v1/auth/login",
        json={"email": user.email, "password": pw},
    ).json()["access_token"]
    return user, tok


@pytest.fixture
def sample_movie(db_session: Session):
    movie = Movie(title="Rated Cinema")
    db_session.add(movie)
    db_session.commit()
    db_session.refresh(movie)
    return movie


def _headers(tok: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {tok}"}


def test_rating_create_update_and_get_success(
    db_session: Session, active_user_token, sample_movie: Movie
):
    user, tok = active_user_token

    for score in (1, 5, 3):
        r = client.post(
            "/api/v1/ratings",
            json={"movie_id": str(sample_movie.id), "rating": score},
            headers=_headers(tok),
        )
        assert r.status_code == 201
        assert r.json()["rating"] == score

    assert db_session.query(Rating).filter_by(user_id=user.id, movie_id=sample_movie.id).count() == 1

    mine = client.get("/api/v1/ratings/me", headers=_headers(tok))
    assert mine.status_code == 200
    assert len(mine.json()) == 1
    assert mine.json()[0]["rating"] == 3

    specific = client.get(f"/api/v1/ratings/{sample_movie.id}/me", headers=_headers(tok))
    assert specific.status_code == 200
    assert specific.json()["rating"] == 3


def test_rating_range_and_uuid_validation_422(active_user_token, sample_movie: Movie):
    _, tok = active_user_token

    for bad_rating in (0, 6, -1):
        r = client.post(
            "/api/v1/ratings",
            json={"movie_id": str(sample_movie.id), "rating": bad_rating},
            headers=_headers(tok),
        )
        assert r.status_code == 422

    bad_uuid = client.post(
        "/api/v1/ratings",
        json={"movie_id": "not-a-uuid", "rating": 4},
        headers=_headers(tok),
    )
    assert bad_uuid.status_code == 422
    assert (
        client.get("/api/v1/ratings/not-a-uuid/me", headers=_headers(tok)).status_code
        == 422
    )


def test_nonexistent_movie_returns_404_never_500(active_user_token):
    _, tok = active_user_token
    missing_id = uuid.uuid4()

    post_resp = client.post(
        "/api/v1/ratings",
        json={"movie_id": str(missing_id), "rating": 4},
        headers=_headers(tok),
    )
    assert post_resp.status_code == 404
    assert post_resp.json()["code"] == api_errors.MOVIE_NOT_FOUND

    get_resp = client.get(f"/api/v1/ratings/{missing_id}/me", headers=_headers(tok))
    assert get_resp.status_code == 404
    assert get_resp.json()["code"] == api_errors.MOVIE_NOT_FOUND


def test_unauthorized_and_suspect_rejected_before_404(db_session: Session):
    missing_id = uuid.uuid4()
    assert (
        client.post(
            "/api/v1/ratings",
            json={"movie_id": str(missing_id), "rating": 5},
        ).status_code
        == 401
    )
    assert client.get(f"/api/v1/ratings/{missing_id}/me").status_code == 401

    suspect = User(
        email="suspect-rater@example.com",
        password_hash=security.hash_password("StrongPass1!"),
        role="user",
        status="suspect",
        token_version=0,
    )
    db_session.add(suspect)
    db_session.commit()
    db_session.refresh(suspect)
    tok = security.create_access_token({"sub": str(suspect.id), "ver": 0})
    r = client.post(
        "/api/v1/ratings",
        json={"movie_id": str(missing_id), "rating": 5},
        headers=_headers(tok),
    )
    assert r.status_code == 403
    assert r.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT


def test_concurrent_movie_deletion_fk_error_maps_to_404_and_unrelated_errors_propagate(
    db_session: Session,
    active_user_token,
    sample_movie: Movie,
    monkeypatch: pytest.MonkeyPatch,
):
    _, tok = active_user_token

    # Simulate movie vanishing right after ensure_movie_exists check, causing FK commit failure
    monkeypatch.setattr(rating_service, "ensure_movie_exists", lambda _db, _mid: None)
    db_session.delete(sample_movie)
    db_session.commit()

    fk_resp = client.post(
        "/api/v1/ratings",
        json={"movie_id": str(sample_movie.id), "rating": 4},
        headers=_headers(tok),
    )
    assert fk_resp.status_code == 404
    assert fk_resp.json()["code"] == api_errors.MOVIE_NOT_FOUND

    # Unrelated IntegrityError (e.g. NOT NULL / CHECK) must NOT be coerced to 404
    movie2 = Movie(title="Check Movie")
    db_session.add(movie2)
    db_session.commit()
    db_session.refresh(movie2)

    def _boom_commit():
        raise IntegrityError("INSERT", {}, Exception("CHECK constraint failed: ck_rating_range"))

    monkeypatch.setattr(db_session, "commit", _boom_commit)
    with pytest.raises(IntegrityError):
        rating_service.upsert_rating(db_session, active_user_token[0].id, movie2.id, 4)
