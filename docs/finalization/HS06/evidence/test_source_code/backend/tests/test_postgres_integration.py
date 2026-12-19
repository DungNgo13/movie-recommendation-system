"""
FIN-06A PostgreSQL integration, migration parity, constraint, and auth concurrency tests.

Runs live PostgreSQL checks ONLY when ``TEST_POSTGRES_URL`` or
``MOVSUG_TEST_POSTGRES_URL`` is explicitly provided pointing to a disposable
PostgreSQL database whose name contains ``test`` and differs from ``DATABASE_URL``.

When ``REQUIRE_POSTGRES_TESTS=1`` (enforced in CI Job B), missing configuration
fails the test instead of skipping. Offline guard unit tests always execute
without a running PostgreSQL server.
"""

from __future__ import annotations

import io
import os
import sys
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

import jwt
import pytest
from dotenv import dotenv_values
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import make_url
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker
from starlette.datastructures import UploadFile

_BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from alembic import command  # noqa: E402
from app.core import api_errors, security  # noqa: E402
from app.core.api_errors import CodedHTTPException  # noqa: E402
from app.database import get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.admin_audit_log import AdminAuditLog  # noqa: E402
from app.models.movie import Movie  # noqa: E402
from app.models.movie_subtitle import MovieSubtitle  # noqa: E402
from app.models.password_change_request import PasswordChangeRequest  # noqa: E402
from app.models.user import User  # noqa: E402
from app.services import (  # noqa: E402
    auth_service,
    favorite_service,
    history_service,
    rating_service,
    subtitle_service,
)
from app.services.movie_lookup import MovieNotFoundError  # noqa: E402
from scripts.init_db import (  # noqa: E402
    DatabaseBootstrapError,
    DatabaseState,
    bootstrap_database,
    build_pre_1780_metadata,
    get_alembic_config,
    inspect_database_state,
    verify_schema_parity,
)


def resolve_test_postgres_url() -> str:
    """
    Resolve and safety-validate the disposable PostgreSQL test URL.

    Never falls back to ``DATABASE_URL``. If unset, skips locally or fails
    hard when ``REQUIRE_POSTGRES_TESTS=1``.
    """
    pg_url = (
        os.getenv("TEST_POSTGRES_URL", "").strip()
        or os.getenv("MOVSUG_TEST_POSTGRES_URL", "").strip()
    )
    if not pg_url:
        msg = (
            "BLOCKED_POSTGRES_TEST_ENVIRONMENT: neither TEST_POSTGRES_URL nor "
            "MOVSUG_TEST_POSTGRES_URL is set"
        )
        if os.getenv("REQUIRE_POSTGRES_TESTS", "").strip().lower() in ("1", "true"):
            pytest.fail(f"{msg} (REQUIRE_POSTGRES_TESTS=1 forbids skipping)")
        pytest.skip(msg)

    parsed = make_url(pg_url)
    if parsed.get_backend_name() != "postgresql":
        pytest.fail(
            f"Invalid PostgreSQL test URL dialect: {parsed.get_backend_name()}"
        )

    db_name = (parsed.database or "").lower()
    if "test" not in db_name:
        pytest.fail(
            "Safety guard: PostgreSQL test database name must contain 'test'"
        )

    env_db_url = os.getenv("DATABASE_URL", "").strip()
    dotenv_db_url = ""
    env_file = _BACKEND_DIR / ".env"
    if env_file.is_file():
        dotenv_db_url = (dotenv_values(env_file).get("DATABASE_URL") or "").strip()

    for label, configured in (
        ("os.environ['DATABASE_URL']", env_db_url),
        ("backend/.env['DATABASE_URL']", dotenv_db_url),
    ):
        if not configured:
            continue
        try:
            if make_url(configured) == parsed:
                pytest.fail(
                    f"Safety guard: test PostgreSQL URL must not equal {label}"
                )
        except Exception:
            if configured == pg_url:
                pytest.fail(
                    f"Safety guard: test PostgreSQL URL must not equal {label}"
                )

    return pg_url


def reset_postgres_public_schema(pg_url: str) -> None:
    """Reset public schema on an already safety-validated disposable test DB."""
    eng = create_engine(pg_url)
    try:
        with eng.begin() as conn:
            conn.execute(text("DROP SCHEMA IF EXISTS public CASCADE"))
            conn.execute(text("CREATE SCHEMA public"))
    finally:
        eng.dispose()


pg_client = TestClient(app)


def _create_pg_user(
    sess,
    *,
    email: str,
    password: str = "StrongPass1!",
    role: str = "user",
    status: str = "active",
) -> User:
    user = User(
        email=email,
        password_hash=security.hash_password(password),
        role=role,
        status=status,
        last_password_change=auth_service._utc_now_naive(),
        token_version=0,
    )
    sess.add(user)
    sess.commit()
    sess.refresh(user)
    return user


# ═══════════════════════════════════════════════════════════════════════════════
# Offline Safety Guard Unit Tests (Always Execute Without PostgreSQL Server)
# ═══════════════════════════════════════════════════════════════════════════════


def test_postgres_guard_never_falls_back_to_database_url():
    env = {
        "DATABASE_URL": "postgresql://prod:secret@prod.internal:5432/movsug_prod",
        "TEST_POSTGRES_URL": "",
        "MOVSUG_TEST_POSTGRES_URL": "",
        "REQUIRE_POSTGRES_TESTS": "0",
    }
    with patch.dict(os.environ, env, clear=False):
        with pytest.raises(pytest.skip.Exception, match="BLOCKED_POSTGRES_TEST_ENVIRONMENT"):
            resolve_test_postgres_url()


def test_postgres_guard_fails_instead_of_skipping_when_required():
    env = {
        "TEST_POSTGRES_URL": "",
        "MOVSUG_TEST_POSTGRES_URL": "",
        "REQUIRE_POSTGRES_TESTS": "1",
    }
    with patch.dict(os.environ, env, clear=False):
        with pytest.raises(pytest.fail.Exception, match="REQUIRE_POSTGRES_TESTS=1"):
            resolve_test_postgres_url()


def test_postgres_guard_rejects_matching_database_url():
    same = "postgresql://ci:pw@127.0.0.1:5432/movsug_ci_test"
    env = {
        "TEST_POSTGRES_URL": same,
        "DATABASE_URL": same,
    }
    with patch.dict(os.environ, env, clear=False):
        with pytest.raises(pytest.fail.Exception, match="must not equal"):
            resolve_test_postgres_url()


def test_postgres_guard_rejects_non_test_db_or_non_postgres():
    with patch.dict(
        os.environ,
        {
            "TEST_POSTGRES_URL": "postgresql://ci:pw@127.0.0.1:5432/production_db",
            "DATABASE_URL": "sqlite:///./unit.db",
        },
        clear=False,
    ):
        with pytest.raises(pytest.fail.Exception, match="must contain 'test'"):
            resolve_test_postgres_url()

    with patch.dict(
        os.environ,
        {
            "TEST_POSTGRES_URL": "sqlite:///./some_test.db",
            "DATABASE_URL": "sqlite:///./unit.db",
        },
        clear=False,
    ):
        with pytest.raises(pytest.fail.Exception, match="dialect"):
            resolve_test_postgres_url()


# ═══════════════════════════════════════════════════════════════════════════════
# Live PostgreSQL Bootstrap, Migration Parity & Constraint Verification (Sec. 5)
# ═══════════════════════════════════════════════════════════════════════════════


def test_postgres_fresh_bootstrap_schema_parity_and_constraints():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)

    report = bootstrap_database(pg_url)
    assert report.dialect == "postgresql"
    assert report.initial_state == DatabaseState.EMPTY.value
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.final_revision == "e4b8c3f1a907"
    assert report.schema_drift == []
    assert len(report.business_tables) == 14

    eng = create_engine(pg_url)
    try:
        assert verify_schema_parity(eng) == []
        insp = inspect(eng)

        # Verify ON DELETE clauses on key foreign keys
        pwd_fks = insp.get_foreign_keys("password_change_requests")
        assert any(
            fk["referred_table"] == "users"
            and (fk.get("options") or {}).get("ondelete", "").upper() == "CASCADE"
            for fk in pwd_fks
        )
        upl_fks = {
            fk["referred_table"]: (fk.get("options") or {}).get("ondelete", "").upper()
            for fk in insp.get_foreign_keys("upload_sessions")
        }
        assert upl_fks.get("movies") == "CASCADE"
        assert upl_fks.get("users") == "SET NULL"

        # Verify unique constraints / unique indexes
        pwd_uniques = {tuple(u["column_names"]) for u in insp.get_unique_constraints("password_change_requests")}
        assert ("token_hash",) in pwd_uniques
        upl_uniques = {tuple(u["column_names"]) for u in insp.get_unique_constraints("upload_sessions")}
        assert ("object_key",) in upl_uniques

        # Verify composite & single indexes
        pwd_indexes = {ix["name"] for ix in insp.get_indexes("password_change_requests")}
        assert "ix_password_change_requests_user_active" in pwd_indexes
        upl_indexes = {ix["name"] for ix in insp.get_indexes("upload_sessions")}
        assert "ix_upload_sessions_movie_status" in upl_indexes

        # Verify check constraint & server defaults at runtime
        checks = insp.get_check_constraints("ratings")
        assert any("ck_rating_range" in (c.get("name") or "") for c in checks)

        uid = uuid.uuid4()
        mid = uuid.uuid4()
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO users (id, email, password_hash, role, status, failed_login_attempts) "
                    "VALUES (:id, 'pg-defaults@example.com', 'h', 'user', 'active', 0)"
                ),
                {"id": uid},
            )
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, is_public_domain, media_rights_status) "
                    "VALUES (:id, 'PG Default Movie', false, 'unknown')"
                ),
                {"id": mid},
            )
            tok_ver = conn.execute(
                text("SELECT token_version FROM users WHERE id = :id"),
                {"id": uid},
            ).scalar()
            src_storage = conn.execute(
                text("SELECT source_storage FROM movies WHERE id = :id"),
                {"id": mid},
            ).scalar()
            assert tok_ver == 0
            assert src_storage == "local"

        with pytest.raises(IntegrityError):
            with eng.begin() as conn:
                conn.execute(
                    text(
                        "INSERT INTO ratings (id, user_id, movie_id, rating) "
                        "VALUES (:rid, :uid, :mid, 6)"
                    ),
                    {"rid": uuid.uuid4(), "uid": uid, "mid": mid},
                )
    finally:
        eng.dispose()


def test_postgres_pre_1780_baseline_upgrade_preserves_data():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)

    eng = create_engine(pg_url)
    uid = uuid.uuid4()
    mid = uuid.uuid4()
    try:
        pre_md = build_pre_1780_metadata("postgresql")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
            conn.execute(
                text(
                    "INSERT INTO users (id, email, password_hash, role, status, failed_login_attempts) "
                    "VALUES (:id, 'pg-pre1780@example.com', 'hash', 'user', 'active', 0)"
                ),
                {"id": uid},
            )
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, poster_path) "
                    "VALUES (:id, 'PG Pre-1780 Movie', '/poster.jpg')"
                ),
                {"id": mid},
            )
        state, _ = inspect_database_state(eng)
        assert state == DatabaseState.VALID_PRE_1780_BASELINE
    finally:
        eng.dispose()

    report = bootstrap_database(pg_url)
    assert report.initial_state == DatabaseState.VALID_PRE_1780_BASELINE.value
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.final_revision == "e4b8c3f1a907"
    assert report.schema_drift == []

    eng = create_engine(pg_url)
    try:
        with eng.connect() as conn:
            assert conn.execute(text("SELECT email FROM users WHERE id = :id"), {"id": uid}).scalar() == "pg-pre1780@example.com"
            assert conn.execute(text("SELECT title FROM movies WHERE id = :id"), {"id": mid}).scalar() == "PG Pre-1780 Movie"
    finally:
        eng.dispose()


def test_postgres_intermediate_and_b8a4_upgrades_preserve_data():
    pg_url = resolve_test_postgres_url()

    # Case 1: c3a1f7e9d042 -> head
    reset_postgres_public_schema(pg_url)
    eng = create_engine(pg_url)
    mid = uuid.uuid4()
    try:
        pre_md = build_pre_1780_metadata("postgresql")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
            conn.execute(
                text("INSERT INTO movies (id, title) VALUES (:id, 'PG MidRev Movie')"),
                {"id": mid},
            )
        cfg = get_alembic_config(database_url=pg_url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "c3a1f7e9d042")
        state, info = inspect_database_state(eng)
        assert state == DatabaseState.VALID_INTERMEDIATE_REVISION
        assert info["revisions"] == ["c3a1f7e9d042"]
    finally:
        eng.dispose()

    report1 = bootstrap_database(pg_url)
    assert report1.final_state == DatabaseState.VALID_HEAD.value
    assert report1.final_revision == "e4b8c3f1a907"
    assert report1.schema_drift == []

    # Case 2: b8a4e2c1d905 -> c9f1d4e8a723 preserving user with token_version=0
    reset_postgres_public_schema(pg_url)
    eng = create_engine(pg_url)
    uid = uuid.uuid4()
    try:
        pre_md = build_pre_1780_metadata("postgresql")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
            conn.execute(
                text(
                    "INSERT INTO users (id, email, password_hash, role, status, failed_login_attempts) "
                    "VALUES (:id, 'pg-b8a4@example.com', 'hash', 'user', 'active', 0)"
                ),
                {"id": uid},
            )
        cfg = get_alembic_config(database_url=pg_url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "b8a4e2c1d905")
    finally:
        eng.dispose()

    report2 = bootstrap_database(pg_url)
    assert report2.initial_state == DatabaseState.VALID_INTERMEDIATE_REVISION.value
    assert report2.final_state == DatabaseState.VALID_HEAD.value
    assert report2.schema_drift == []

    eng = create_engine(pg_url)
    try:
        with eng.connect() as conn:
            row = conn.execute(
                text("SELECT email, token_version FROM users WHERE id = :id"),
                {"id": uid},
            ).fetchone()
            assert row == ("pg-b8a4@example.com", 0)
    finally:
        eng.dispose()


def test_postgres_c9f1_to_d7e2_upgrade_constraints_and_cascade():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    eng = create_engine(pg_url)
    mid = uuid.uuid4()
    try:
        pre_md = build_pre_1780_metadata("postgresql")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
        cfg = get_alembic_config(database_url=pg_url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "c9f1d4e8a723")
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, is_public_domain, media_rights_status) "
                    "VALUES (:id, 'PG c9f1 Sentinel', false, 'unknown')"
                ),
                {"id": mid},
            )
    finally:
        eng.dispose()

    report = bootstrap_database(pg_url)
    assert report.initial_state == DatabaseState.VALID_INTERMEDIATE_REVISION.value
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.final_revision == "e4b8c3f1a907"
    assert report.schema_drift == []

    eng = create_engine(pg_url)
    try:
        with eng.connect() as conn:
            row = conn.execute(
                text("SELECT title, age_rating, content_warning FROM movies WHERE id = :id"),
                {"id": mid},
            ).fetchone()
            assert row == ("PG c9f1 Sentinel", None, None)

        with pytest.raises(IntegrityError):
            with eng.begin() as conn:
                conn.execute(
                    text(
                        "INSERT INTO movies (id, title, is_public_domain, media_rights_status, age_rating) "
                        "VALUES (:id, 'PG Invalid Rating', false, 'unknown', 'X99')"
                    ),
                    {"id": uuid.uuid4()},
                )

        # Verify FK ON DELETE CASCADE for movie_subtitles
        sid = uuid.uuid4()
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO movie_subtitles "
                    "(id, movie_id, language_code, label, storage_key, is_default, file_size, content_sha256, created_at, updated_at) "
                    "VALUES (:id, :mid, 'vi', 'VI', :sk, true, 12, :sha, NOW(), NOW())"
                ),
                {"id": sid, "mid": mid, "sk": f"movie_{mid}/cascade.vtt", "sha": "a" * 64},
            )
        with eng.begin() as conn:
            conn.execute(text("DELETE FROM movies WHERE id = :id"), {"id": mid})
        with eng.connect() as conn:
            remaining = conn.execute(
                text("SELECT COUNT(*) FROM movie_subtitles WHERE id = :sid"),
                {"sid": sid},
            ).scalar()
            assert remaining == 0
    finally:
        eng.dispose()


def test_postgres_head_noop_and_invalid_states_rejected():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)

    bootstrap_database(pg_url)
    eng = create_engine(pg_url)
    try:
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO users (id, email, password_hash, role, status, failed_login_attempts) "
                    "VALUES (:id, 'pg-noop@example.com', 'h', 'user', 'active', 0)"
                ),
                {"id": uuid.uuid4()},
            )
    finally:
        eng.dispose()

    rep_noop = bootstrap_database(pg_url)
    assert rep_noop.action_taken == "noop_already_at_head"
    assert rep_noop.final_state == DatabaseState.VALID_HEAD.value

    # HEAD_WITH_SCHEMA_DRIFT rejected
    eng = create_engine(pg_url)
    try:
        with eng.begin() as conn:
            conn.execute(text("DROP TABLE metadata_review_events"))
    finally:
        eng.dispose()
    with pytest.raises(DatabaseBootstrapError, match="HEAD_WITH_SCHEMA_DRIFT"):
        bootstrap_database(pg_url)

    # UNKNOWN_REVISION rejected without mutation
    reset_postgres_public_schema(pg_url)
    eng = create_engine(pg_url)
    try:
        with eng.begin() as conn:
            conn.execute(text("CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)"))
            conn.execute(text("INSERT INTO alembic_version (version_num) VALUES ('deadbeef9999')"))
    finally:
        eng.dispose()
    with pytest.raises(DatabaseBootstrapError, match="UNKNOWN_REVISION"):
        bootstrap_database(pg_url)

    # PARTIAL_OR_INCONSISTENT rejected without auto-repair
    reset_postgres_public_schema(pg_url)
    eng = create_engine(pg_url)
    try:
        with eng.begin() as conn:
            conn.execute(text("CREATE TABLE users (id UUID PRIMARY KEY, email TEXT NOT NULL)"))
            conn.execute(text("CREATE TABLE movies (id UUID PRIMARY KEY, title TEXT NOT NULL)"))
    finally:
        eng.dispose()
    with pytest.raises(DatabaseBootstrapError, match="PARTIAL_OR_INCONSISTENT"):
        bootstrap_database(pg_url)


def test_postgres_p008_fk_404_and_guest_merge():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    sess = SessionLocal()
    try:
        user = _create_pg_user(sess, email="pg-p008@example.com")
        real_movie = Movie(title="PG Real Movie", genres=["Drama"])
        sess.add(real_movie)
        sess.commit()
        sess.refresh(real_movie)

        missing_id = uuid.uuid4()
        with pytest.raises(MovieNotFoundError):
            rating_service.upsert_rating(sess, user.id, missing_id, 5)
        with pytest.raises(MovieNotFoundError):
            favorite_service.add_favorite(sess, user.id, missing_id)
        with pytest.raises(MovieNotFoundError):
            history_service.save_watch_progress(sess, user.id, missing_id, 10, 100, 10.0)

        fav_merged = favorite_service.merge_guest_favorites(
            sess, user.id, [str(missing_id), str(real_movie.id)]
        )
        assert fav_merged == 1

        hist_merged = auth_service.merge_guest_history(
            sess,
            user.id,
            [
                type("E", (), {"movie_id": str(missing_id), "current_time_seconds": 15, "duration_seconds": 120, "progress_percent": 12.5})(),
                type("E", (), {"movie_id": str(real_movie.id), "current_time_seconds": 45, "duration_seconds": 100, "progress_percent": 45.0})(),
            ],
        )
        assert hist_merged == 1
    finally:
        sess.close()
        eng.dispose()


# ═══════════════════════════════════════════════════════════════════════════════
# Live PostgreSQL Auth Concurrency, Lockout & Recovery Tests (Sec. 6)
# ═══════════════════════════════════════════════════════════════════════════════


def test_postgres_concurrent_failed_logins_and_suspect_lockout():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url, pool_size=10, max_overflow=5)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)

    sess = SessionLocal()
    try:
        user = _create_pg_user(sess, email="pg-lockout@example.com")
        uid = user.id
        auth_service.create_password_change_request(sess, user, "PendingNew1!", expire_minutes=15)
        access_tok = security.create_access_token({"sub": str(uid), "ver": 0})
    finally:
        sess.close()

    barrier = threading.Barrier(5)

    def _fail_worker() -> bool:
        s = SessionLocal()
        try:
            barrier.wait(timeout=15)
            return auth_service.record_login_failure(s, "pg-lockout@example.com")
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=5) as pool:
        outcomes = list(pool.map(lambda _: _fail_worker(), range(5)))

    assert outcomes.count(True) == 1
    assert outcomes.count(False) == 4

    verify_sess = SessionLocal()
    previous_overrides = dict(app.dependency_overrides)
    app.dependency_overrides.clear()

    def _override_db():
        s = SessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_db
    try:
        refreshed = auth_service.get_user_by_id(verify_sess, str(uid))
        assert refreshed is not None
        assert refreshed.failed_login_attempts == 5
        assert refreshed.status == "suspect"

        req_row = verify_sess.query(PasswordChangeRequest).filter_by(user_id=uid).one()
        assert req_row.revoked_at is not None

        audit_row = (
            verify_sess.query(AdminAuditLog)
            .filter_by(target_id=str(uid), action_type="account_locked_suspect")
            .one_or_none()
        )
        assert audit_row is not None

        r = pg_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access_tok}"})
        assert r.status_code == 403
        assert r.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)
        verify_sess.close()
        eng.dispose()


def test_postgres_concurrent_same_token_confirmation_atomic():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url, pool_size=10, max_overflow=5)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)

    sess = SessionLocal()
    try:
        user = _create_pg_user(sess, email="pg-confirm@example.com", password="OldPassword1!")
        uid = str(user.id)
        confirm_jwt = auth_service.create_password_change_request(
            sess, user, "NewConcurrentPass1!", expire_minutes=15
        )
    finally:
        sess.close()

    claims = jwt.decode(confirm_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])
    nonce = claims["jti"]
    barrier = threading.Barrier(4)

    def _confirm_worker() -> bool:
        s = SessionLocal()
        try:
            barrier.wait(timeout=15)
            return auth_service.confirm_password_change(s, uid, nonce)
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=4) as pool:
        outcomes = list(pool.map(lambda _: _confirm_worker(), range(4)))

    assert outcomes.count(True) == 1
    assert outcomes.count(False) == 3

    verify_sess = SessionLocal()
    try:
        updated = auth_service.get_user_by_id(verify_sess, uid)
        assert updated is not None
        assert updated.token_version == 1
        assert security.verify_password("NewConcurrentPass1!", updated.password_hash)
        req_row = verify_sess.query(PasswordChangeRequest).filter_by(user_id=updated.id).one()
        assert req_row.consumed_at is not None
    finally:
        verify_sess.close()
        eng.dispose()


def test_postgres_password_change_transaction_rollback(monkeypatch: pytest.MonkeyPatch):
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    sess = SessionLocal()
    try:
        user = _create_pg_user(sess, email="pg-rollback@example.com", password="OldPassword1!")
        confirm_jwt = auth_service.create_password_change_request(
            sess, user, "ShouldRollback1!", expire_minutes=15
        )
        nonce = jwt.decode(confirm_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])["jti"]

        def _boom():
            raise RuntimeError("Simulated PG commit failure")

        monkeypatch.setattr(sess, "commit", _boom)
        with pytest.raises(RuntimeError, match="Simulated PG commit failure"):
            auth_service.confirm_password_change(sess, str(user.id), nonce)
        monkeypatch.undo()
        sess.expire_all()

        refreshed = auth_service.get_user_by_id(sess, str(user.id))
        assert refreshed is not None
        assert refreshed.token_version == 0
        assert security.verify_password("OldPassword1!", refreshed.password_hash)
        req_row = sess.query(PasswordChangeRequest).filter_by(user_id=refreshed.id).one()
        assert req_row.consumed_at is None
    finally:
        sess.close()
        eng.dispose()


def test_postgres_unlock_reset_and_cross_op_revocation():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    sess = SessionLocal()

    previous_overrides = dict(app.dependency_overrides)
    app.dependency_overrides.clear()

    def _override_db():
        s = SessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_db
    try:
        user = _create_pg_user(sess, email="pg-recover@example.com", password="OldPassword1!")
        old_tok = security.create_access_token({"sub": str(user.id), "ver": 0})
        confirm_jwt = auth_service.create_password_change_request(
            sess, user, "PendingConfirm1!", expire_minutes=15
        )
        pending_nonce = jwt.decode(confirm_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])["jti"]

        # Trigger reset_password -> bumps token_version, revokes pending confirmation
        reset_tok = auth_service.create_password_reset_token(sess, user.email)
        assert reset_tok is not None
        assert auth_service.reset_password(sess, reset_tok, "ResetPass1!") is True
        assert auth_service.confirm_password_change(sess, str(user.id), pending_nonce) is False

        assert pg_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {old_tok}"}).status_code == 401

        # Lock as suspect, then admin_unlock_user restores active and revokes version-1 token
        ver1_tok = security.create_access_token({"sub": str(user.id), "ver": 1})
        for _ in range(5):
            auth_service.record_login_failure(sess, user.email)
        sess.refresh(user)
        assert user.status == "suspect"

        unlocked = auth_service.admin_unlock_user(sess, user, "admin@example.com")
        assert unlocked.status == "active"
        assert unlocked.failed_login_attempts == 0
        assert unlocked.token_version == 2

        assert pg_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {ver1_tok}"}).status_code == 401

        # admin_force_reset_password revokes any newly pending confirmation tokens + version-2 token
        ver2_tok = security.create_access_token({"sub": str(user.id), "ver": 2})
        confirm2 = auth_service.create_password_change_request(
            sess, unlocked, "PendingAfterUnlock1!", expire_minutes=15
        )
        nonce2 = jwt.decode(confirm2, security.SECRET_KEY, algorithms=[security.ALGORITHM])["jti"]
        forced = auth_service.admin_force_reset_password(
            sess, unlocked, "TempAdminReset1!", "admin@example.com"
        )
        assert forced.token_version == 3
        assert auth_service.confirm_password_change(sess, str(user.id), nonce2) is False
        assert pg_client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {ver2_tok}"}).status_code == 401
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)
        sess.close()
        eng.dispose()


# ═══════════════════════════════════════════════════════════════════════════════
# FIN-04B-R1 PostgreSQL Cross-Operation Concurrency Regression Suite
# ═══════════════════════════════════════════════════════════════════════════════


def test_postgres_race04_stale_login_cannot_override_suspect_lockout():
    """DEF-PG-RACE-04: Stale active ORM snapshot must never reset failed_login_attempts or unlock suspect."""
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url, pool_size=8, max_overflow=4)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    s_login = SessionLocal()
    s_fail = SessionLocal()
    previous_overrides = dict(app.dependency_overrides)
    app.dependency_overrides.clear()

    def _override_db():
        s = SessionLocal()
        try:
            yield s
        finally:
            s.close()

    app.dependency_overrides[get_db] = _override_db
    try:
        seed = _create_pg_user(s_fail, email="pg-race04@example.com", password="ValidPass1!")
        s_fail.query(User).filter(User.id == seed.id).update({"failed_login_attempts": 4})
        s_fail.commit()

        # Session A authenticates while still active (4 failed attempts)
        stale_user = auth_service.authenticate_user(s_login, "pg-race04@example.com", "ValidPass1!")
        assert stale_user is not None
        assert stale_user.status == "active"

        # Session B concurrently commits the 5th failed login -> status='suspect', attempts=5
        assert auth_service.record_login_failure(s_fail, "pg-race04@example.com") is True

        # Stale Session A tries to commit login success -> must fail and preserve attempts=5, status='suspect'
        ok = auth_service.record_login_success(
            s_login,
            stale_user,
            "203.0.113.10",
            expected_password_hash=stale_user.password_hash,
            expected_token_version=stale_user.token_version,
        )
        assert ok is False

        s_verify = SessionLocal()
        try:
            final_u = auth_service.get_user_by_id(s_verify, str(seed.id))
            assert final_u is not None
            assert final_u.status == "suspect"
            assert final_u.failed_login_attempts == 5
        finally:
            s_verify.close()

        # Full router login with monkeypatched delay confirms 403 and no token issued
        resp = pg_client.post(
            "/api/v1/auth/login",
            json={"email": "pg-race04@example.com", "password": "ValidPass1!"},
        )
        assert resp.status_code == 403
        assert resp.json()["code"] == api_errors.AUTH_ACCOUNT_SUSPECT
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(previous_overrides)
        s_login.close()
        s_fail.close()
        eng.dispose()


def test_postgres_race04_login_bound_to_verified_credential_and_version():
    """Login success must fail if password_hash or token_version changed concurrently after password check."""
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url, pool_size=8, max_overflow=4)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    s_login = SessionLocal()
    s_admin = SessionLocal()
    try:
        seed = _create_pg_user(s_admin, email="pg-verbind@example.com", password="OldPassword1!")
        stale_user = auth_service.authenticate_user(s_login, "pg-verbind@example.com", "OldPassword1!")
        assert stale_user is not None
        verified_hash = stale_user.password_hash
        verified_ver = stale_user.token_version

        # Admin force-resets password before stale login writes last_login metadata
        auth_service.admin_force_reset_password(s_admin, seed, "AdminTempPass1!", "admin@example.com")

        ok = auth_service.record_login_success(
            s_login,
            stale_user,
            "203.0.113.11",
            expected_password_hash=verified_hash,
            expected_token_version=verified_ver,
        )
        assert ok is False

        s_verify = SessionLocal()
        try:
            refreshed = auth_service.get_user_by_id(s_verify, str(seed.id))
            assert refreshed is not None
            assert refreshed.token_version == 1
            assert refreshed.last_login_at is None
        finally:
            s_verify.close()
    finally:
        s_login.close()
        s_admin.close()
        eng.dispose()


def test_postgres_race01_concurrent_password_change_requests_single_active():
    """DEF-PG-RACE-01: Concurrent create_password_change_request calls leave at most 1 unrevoked active request."""
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url, pool_size=10, max_overflow=5)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    s_seed = SessionLocal()
    try:
        user = _create_pg_user(s_seed, email="pg-race01@example.com", password="OldPassword1!")
        uid = user.id
    finally:
        s_seed.close()

    barrier = threading.Barrier(4)

    def _create_worker(idx: int) -> str:
        s = SessionLocal()
        try:
            u = auth_service.get_user_by_id(s, str(uid))
            assert u is not None
            barrier.wait(timeout=15)
            return auth_service.create_password_change_request(
                s, u, f"ConcurrentNewPass{idx}!", expire_minutes=15
            )
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=4) as pool:
        tokens = list(pool.map(_create_worker, range(4)))

    assert len(tokens) == 4
    s_check = SessionLocal()
    try:
        active_rows = (
            s_check.query(PasswordChangeRequest)
            .filter(
                PasswordChangeRequest.user_id == uid,
                PasswordChangeRequest.consumed_at.is_(None),
                PasswordChangeRequest.revoked_at.is_(None),
            )
            .all()
        )
        assert len(active_rows) == 1
        all_rows = s_check.query(PasswordChangeRequest).filter_by(user_id=uid).all()
        assert len(all_rows) == 4
    finally:
        s_check.close()
        eng.dispose()


def test_postgres_race02_confirm_vs_reset_and_force_reset_no_deadlock():
    """DEF-PG-RACE-02: Concurrent confirm_password_change vs reset_password executes without deadlock and at most 1 wins."""
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url, pool_size=10, max_overflow=5)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    s_seed = SessionLocal()
    try:
        user = _create_pg_user(s_seed, email="pg-race02@example.com", password="OldPassword1!")
        uid = str(user.id)
        confirm_jwt = auth_service.create_password_change_request(
            s_seed, user, "ConfirmedPass1!", expire_minutes=15
        )
        confirm_nonce = jwt.decode(confirm_jwt, security.SECRET_KEY, algorithms=[security.ALGORITHM])["jti"]
        reset_tok = auth_service.create_password_reset_token(s_seed, user.email)
        assert reset_tok is not None
    finally:
        s_seed.close()

    barrier = threading.Barrier(2)

    def _run_confirm() -> bool:
        s = SessionLocal()
        try:
            barrier.wait(timeout=15)
            return auth_service.confirm_password_change(s, uid, confirm_nonce)
        finally:
            s.close()

    def _run_reset() -> bool:
        s = SessionLocal()
        try:
            barrier.wait(timeout=15)
            return auth_service.reset_password(s, reset_tok, "ResetWinnerPass1!")
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        f_confirm = pool.submit(_run_confirm)
        f_reset = pool.submit(_run_reset)
        c_ok = f_confirm.result(timeout=20)
        r_ok = f_reset.result(timeout=20)

    assert sorted([c_ok, r_ok]) == [False, True]

    s_check = SessionLocal()
    try:
        u = auth_service.get_user_by_id(s_check, uid)
        assert u is not None
        assert u.token_version == 1
        assert u.password_reset_token is None
        expected_pwd = "ConfirmedPass1!" if c_ok else "ResetWinnerPass1!"
        assert security.verify_password(expected_pwd, u.password_hash)
    finally:
        s_check.close()
        eng.dispose()


def test_postgres_race03_concurrent_admin_unlock_and_force_reset_atomic_version():
    """DEF-PG-RACE-03: Concurrent admin unlock and force-reset atomically increment token_version without lost updates."""
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url, pool_size=10, max_overflow=5)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)
    s_seed = SessionLocal()
    try:
        user = _create_pg_user(s_seed, email="pg-race03@example.com", password="OldPassword1!", status="suspect")
        uid = str(user.id)
    finally:
        s_seed.close()

    barrier = threading.Barrier(2)

    def _unlock_worker() -> int:
        s = SessionLocal()
        try:
            u = auth_service.get_user_by_id(s, uid)
            assert u is not None
            barrier.wait(timeout=15)
            res = auth_service.admin_unlock_user(s, u, "admin1@example.com")
            return res.token_version
        finally:
            s.close()

    def _force_reset_worker() -> int:
        s = SessionLocal()
        try:
            u = auth_service.get_user_by_id(s, uid)
            assert u is not None
            barrier.wait(timeout=15)
            res = auth_service.admin_force_reset_password(s, u, "ForcePass1!", "admin2@example.com")
            return res.token_version
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(_unlock_worker)
        f2 = pool.submit(_force_reset_worker)
        versions = sorted([f1.result(timeout=20), f2.result(timeout=20)])

    assert versions == [1, 2]
    s_check = SessionLocal()
    try:
        u = auth_service.get_user_by_id(s_check, uid)
        assert u is not None
        assert u.status == "active"
        assert u.token_version == 2
    finally:
        s_check.close()
        eng.dispose()


_PG_VTT_SAMPLE = b"WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nPostgreSQL subtitle fixture.\n"
_PG_VTT_ALT = b"WEBVTT\n\n00:00:01.000 --> 00:00:04.000\nReplaced PostgreSQL subtitle.\n"


def _make_vtt_upload(filename: str = "sub.vtt", payload: bytes = _PG_VTT_SAMPLE) -> UploadFile:
    return UploadFile(file=io.BytesIO(payload), filename=filename)


def test_postgres_subtitles_conc01_02_default_selection_and_upload_atomicity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """CONC-01 & CONC-02: Concurrent default selection/uploads yield at most 1 default."""
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    monkeypatch.setenv("SUBTITLE_STORAGE_DIR", str(tmp_path / "subs"))
    monkeypatch.setenv("SUBTITLE_STAGING_DIR", str(tmp_path / "stage"))

    eng = create_engine(pg_url, pool_size=10, max_overflow=5)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)

    s_seed = SessionLocal()
    try:
        m1 = Movie(title="PG Conc01 Movie")
        m2 = Movie(title="PG Conc02 Movie")
        s_seed.add_all([m1, m2])
        s_seed.commit()
        s_seed.refresh(m1)
        s_seed.refresh(m2)
        sub_vi = subtitle_service.create_subtitle(
            s_seed, m1.id, _make_vtt_upload("vi.vtt"), "vi", "Tiếng Việt", is_default=False
        )
        sub_en = subtitle_service.create_subtitle(
            s_seed, m1.id, _make_vtt_upload("en.vtt"), "en", "English", is_default=False
        )
        m1_id, m2_id = m1.id, m2.id
        vi_id, en_id = sub_vi.id, sub_en.id
    finally:
        s_seed.close()

    # CONC-01: 2 independent sessions race to set different existing tracks as default (0 defaults prior)
    barrier1 = threading.Barrier(2)

    def _set_default(sub_id: uuid.UUID) -> bool:
        s = SessionLocal()
        try:
            barrier1.wait(timeout=15)
            subtitle_service.update_subtitle(s, m1_id, sub_id, is_default=True)
            return True
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        r1 = pool.submit(_set_default, vi_id)
        r2 = pool.submit(_set_default, en_id)
        assert r1.result(timeout=20) is True
        assert r2.result(timeout=20) is True

    # CONC-02: 2 independent sessions upload distinct languages both requesting is_default=True
    barrier2 = threading.Barrier(2)

    def _upload_default(lang: str) -> uuid.UUID:
        s = SessionLocal()
        try:
            up = _make_vtt_upload(f"{lang}.vtt")
            barrier2.wait(timeout=15)
            created = subtitle_service.create_subtitle(
                s, m2_id, up, lang, lang.upper(), is_default=True
            )
            return created.id
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        u1 = pool.submit(_upload_default, "fr")
        u2 = pool.submit(_upload_default, "de")
        assert u1.result(timeout=20) != u2.result(timeout=20)

    s_check = SessionLocal()
    try:
        m1_subs = s_check.query(MovieSubtitle).filter_by(movie_id=m1_id).all()
        assert len(m1_subs) == 2
        assert sum(1 for row in m1_subs if row.is_default) == 1

        m2_subs = s_check.query(MovieSubtitle).filter_by(movie_id=m2_id).all()
        assert len(m2_subs) == 2
        assert sum(1 for row in m2_subs if row.is_default) == 1
        assert len(list((tmp_path / "subs").rglob("*.vtt"))) == 4
    finally:
        s_check.close()
        eng.dispose()


def test_postgres_subtitles_conc03_concurrent_ten_track_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """CONC-03: Two concurrent uploads at 9 existing tracks never exceed 10."""
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    monkeypatch.setenv("SUBTITLE_STORAGE_DIR", str(tmp_path / "subs"))
    monkeypatch.setenv("SUBTITLE_STAGING_DIR", str(tmp_path / "stage"))

    eng = create_engine(pg_url, pool_size=10, max_overflow=5)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)

    s_seed = SessionLocal()
    try:
        movie = Movie(title="PG Limit Movie")
        s_seed.add(movie)
        s_seed.commit()
        s_seed.refresh(movie)
        for lang in ("vi", "en", "fr", "de", "es", "it", "pt", "ja", "ko"):
            subtitle_service.create_subtitle(
                s_seed, movie.id, _make_vtt_upload(f"{lang}.vtt"), lang, lang.upper()
            )
        mid = movie.id
    finally:
        s_seed.close()

    barrier = threading.Barrier(2)

    def _race_upload(lang: str) -> str:
        s = SessionLocal()
        try:
            up = _make_vtt_upload(f"{lang}.vtt")
            barrier.wait(timeout=15)
            subtitle_service.create_subtitle(s, mid, up, lang, lang.upper())
            return "created"
        except CodedHTTPException as exc:
            return exc.code or f"http_{exc.status_code}"
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(_race_upload, "zh")
        f2 = pool.submit(_race_upload, "nl")
        outcomes = sorted([f1.result(timeout=20), f2.result(timeout=20)])

    assert outcomes == ["created", "subtitle_limit_exceeded"]
    s_check = SessionLocal()
    try:
        rows = s_check.query(MovieSubtitle).filter_by(movie_id=mid).all()
        assert len(rows) == 10
        assert len(list((tmp_path / "subs").rglob("*.vtt"))) == 10
        assert len(list((tmp_path / "stage").rglob("*"))) == 0
    finally:
        s_check.close()
        eng.dispose()


def test_postgres_subtitles_conc04_05_06_constraint_replace_delete_and_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    """CONC-04/05/06: Partial unique constraint, replace vs delete/default race, and failure safety."""
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    monkeypatch.setenv("SUBTITLE_STORAGE_DIR", str(tmp_path / "subs"))
    monkeypatch.setenv("SUBTITLE_STAGING_DIR", str(tmp_path / "stage"))

    eng = create_engine(pg_url, pool_size=10, max_overflow=5)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)

    s_seed = SessionLocal()
    try:
        movie = Movie(title="PG Race Replace Delete")
        s_seed.add(movie)
        s_seed.commit()
        s_seed.refresh(movie)
        sub_vi = subtitle_service.create_subtitle(
            s_seed, movie.id, _make_vtt_upload("vi.vtt"), "vi", "Tiếng Việt", is_default=True
        )
        sub_en = subtitle_service.create_subtitle(
            s_seed, movie.id, _make_vtt_upload("en.vtt"), "en", "English", is_default=False
        )
        mid, vi_id, en_id = movie.id, sub_vi.id, sub_en.id
        vi_key_before = sub_vi.storage_key
    finally:
        s_seed.close()

    # CONC-04: Direct DB insert of second default rejected by uq_movie_subtitles_one_default
    with pytest.raises(IntegrityError):
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO movie_subtitles "
                    "(id, movie_id, language_code, label, storage_key, is_default, file_size, content_sha256, created_at, updated_at) "
                    "VALUES (:id, :mid, 'es', 'ES', :sk, true, 10, :sha, NOW(), NOW())"
                ),
                {"id": uuid.uuid4(), "mid": mid, "sk": f"movie_{mid}/dup.vtt", "sha": "d" * 64},
            )

    # CONC-06: Failed replacement leaves existing file & hash intact
    s_bad = SessionLocal()
    try:
        with pytest.raises(CodedHTTPException):
            subtitle_service.replace_subtitle_file(
                s_bad, mid, vi_id, _make_vtt_upload("bad.vtt", b"INVALID CONTENT")
            )
        row_after_bad = s_bad.query(MovieSubtitle).filter_by(id=vi_id).one()
        assert row_after_bad.storage_key == vi_key_before
        assert (tmp_path / "subs" / vi_key_before).is_file()
    finally:
        s_bad.close()

    # CONC-05a: Concurrent replace on en + default switch on en
    barrier_a = threading.Barrier(2)

    def _replace_en() -> str:
        s = SessionLocal()
        try:
            up = _make_vtt_upload("en_new.vtt", _PG_VTT_ALT)
            barrier_a.wait(timeout=15)
            updated = subtitle_service.replace_subtitle_file(s, mid, en_id, up)
            return updated.storage_key
        finally:
            s.close()

    def _default_en() -> bool:
        s = SessionLocal()
        try:
            barrier_a.wait(timeout=15)
            updated = subtitle_service.update_subtitle(s, mid, en_id, is_default=True)
            return updated.is_default
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        f_rep = pool.submit(_replace_en)
        f_def = pool.submit(_default_en)
        new_en_key = f_rep.result(timeout=20)
        assert f_def.result(timeout=20) is True

    # CONC-05b: Concurrent replace vs delete on en_id -> deterministic clean state
    barrier_b = threading.Barrier(2)

    def _replace_en_2() -> str:
        s = SessionLocal()
        try:
            up = _make_vtt_upload("en_r2.vtt", _PG_VTT_ALT)
            barrier_b.wait(timeout=15)
            subtitle_service.replace_subtitle_file(s, mid, en_id, up)
            return "replaced"
        except CodedHTTPException as exc:
            return exc.code or f"http_{exc.status_code}"
        finally:
            s.close()

    def _delete_en() -> bool:
        s = SessionLocal()
        try:
            barrier_b.wait(timeout=15)
            ok, _ = subtitle_service.delete_subtitle(s, mid, en_id)
            return ok
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        fr = pool.submit(_replace_en_2)
        fd = pool.submit(_delete_en)
        rep_out = fr.result(timeout=20)
        assert fd.result(timeout=20) is True
        assert rep_out in ("replaced", "subtitle_not_found")

    s_check = SessionLocal()
    try:
        remaining = s_check.query(MovieSubtitle).filter_by(movie_id=mid).all()
        assert [r.language_code for r in remaining] == ["vi"]
        # Old pre-replacement en key and final deleted en file must not exist
        assert not (tmp_path / "subs" / new_en_key).exists()
        assert (tmp_path / "subs" / vi_key_before).is_file()
        assert len(list((tmp_path / "subs").rglob("*.vtt"))) == 1
    finally:
        s_check.close()
        eng.dispose()


def test_postgres_subtitles_conc07_08_d7e2_to_e4b8_upgrade_and_precondition():
    """CONC-07 & CONC-08: PG d7e2 -> e4b8 preserves valid tracks and fails closed on duplicates."""
    pg_url = resolve_test_postgres_url()

    # CONC-07: valid tracks preserved + partial unique index created
    reset_postgres_public_schema(pg_url)
    eng = create_engine(pg_url)
    mid = uuid.uuid4()
    try:
        pre_md = build_pre_1780_metadata("postgresql")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
        cfg = get_alembic_config(database_url=pg_url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "d7e2a4b9c106")
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, is_public_domain, media_rights_status, age_rating) "
                    "VALUES (:id, 'PG Sub Upgrade', false, 'unknown', 'PG18')"
                ),
                {"id": mid},
            )
            conn.execute(
                text(
                    "INSERT INTO movie_subtitles "
                    "(id, movie_id, language_code, label, storage_key, is_default, file_size, content_sha256, created_at, updated_at) "
                    "VALUES (:id, :mid, 'vi', 'Tieng Viet', :sk, true, 25, :sha, NOW(), NOW())"
                ),
                {"id": uuid.uuid4(), "mid": mid, "sk": f"movie_{mid}/vi.vtt", "sha": "a" * 64},
            )
    finally:
        eng.dispose()

    rep = bootstrap_database(pg_url)
    assert rep.final_revision == "e4b8c3f1a907"
    assert rep.schema_drift == []

    # CONC-08: duplicate defaults at d7e2a4b9c106 fail closed cleanly on PG
    reset_postgres_public_schema(pg_url)
    eng = create_engine(pg_url)
    bad_mid = uuid.uuid4()
    try:
        pre_md = build_pre_1780_metadata("postgresql")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
        cfg = get_alembic_config(database_url=pg_url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "d7e2a4b9c106")
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, is_public_domain, media_rights_status) "
                    "VALUES (:id, 'PG Dup Default', false, 'unknown')"
                ),
                {"id": bad_mid},
            )
            for idx, lang in enumerate(("vi", "en")):
                conn.execute(
                    text(
                        "INSERT INTO movie_subtitles "
                        "(id, movie_id, language_code, label, storage_key, is_default, file_size, content_sha256, created_at, updated_at) "
                        "VALUES (:id, :mid, :lang, :lang, :sk, true, 25, :sha, NOW(), NOW())"
                    ),
                    {
                        "id": uuid.uuid4(),
                        "mid": bad_mid,
                        "lang": lang,
                        "sk": f"movie_{bad_mid}/{lang}_{idx}.vtt",
                        "sha": "e" * 64,
                    },
                )
    finally:
        eng.dispose()

    with pytest.raises(RuntimeError, match="duplicate default"):
        bootstrap_database(pg_url)

    eng = create_engine(pg_url)
    try:
        with eng.connect() as conn:
            cnt = conn.execute(
                text("SELECT COUNT(*) FROM movie_subtitles WHERE movie_id = :mid"),
                {"mid": bad_mid},
            ).scalar()
            assert cnt == 2
    finally:
        eng.dispose()


def test_postgres_reset_token_digest_concurrent_single_use():
    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)
    bootstrap_database(pg_url)

    eng = create_engine(pg_url, pool_size=8, max_overflow=4)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=eng)

    sess = SessionLocal()
    try:
        user = _create_pg_user(sess, email="pg-reset-digest@example.com", password="OldPassword1!")
        uid = str(user.id)
        raw_token = auth_service.create_password_reset_token(sess, user.email)
        assert raw_token is not None
        sess.refresh(user)
        assert user.password_reset_token == security.hash_token_value(raw_token)
        assert user.password_reset_token != raw_token
    finally:
        sess.close()

    barrier = threading.Barrier(2)

    def _reset_worker() -> bool:
        s = SessionLocal()
        try:
            barrier.wait(timeout=15)
            return auth_service.reset_password(s, raw_token, "PgConcurrentReset1!")
        finally:
            s.close()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda _: _reset_worker(), range(2)))

    assert outcomes.count(True) == 1
    assert outcomes.count(False) == 1

    verify_sess = SessionLocal()
    try:
        updated = auth_service.get_user_by_id(verify_sess, uid)
        assert updated is not None
        assert updated.token_version == 1
        assert updated.password_reset_token is None
        assert security.verify_password("PgConcurrentReset1!", updated.password_hash)
    finally:
        verify_sess.close()
        eng.dispose()
