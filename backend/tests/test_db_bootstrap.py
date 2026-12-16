"""
Regression tests for P0-02 Option A Safe Database Bootstrap (`backend/scripts/init_db.py`).

Every database test uses an isolated temporary database in pytest's ``tmp_path``.
Production ``.env`` / ``DATABASE_URL`` is never read or touched.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

import pytest
import sqlalchemy as sa
from alembic import command
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.dialects import postgresql

_BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from scripts.init_db import (  # noqa: E402
    DatabaseBootstrapError,
    DatabaseState,
    bootstrap_database,
    build_pre_1780_metadata,
    get_alembic_config,
    get_migration_graph,
    inspect_database_state,
    redact_database_url,
    verify_schema_parity,
)


def _sqlite_url(db_path: Path) -> str:
    return f"sqlite:///{db_path.resolve().as_posix()}"


def test_fresh_sqlite_bootstrap_reaches_head_with_full_parity(tmp_path: Path):
    db_path = tmp_path / "fresh_sqlite.test.db"
    url = _sqlite_url(db_path)

    report = bootstrap_database(url)
    expected_head, chain = get_migration_graph()

    assert len(chain) == 11
    assert chain[0] == "1780d0eefc59"
    assert chain[-3] == "c9f1d4e8a723"
    assert chain[-2] == "d7e2a4b9c106"
    assert expected_head == "e4b8c3f1a907"
    assert report.initial_state == DatabaseState.EMPTY.value
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.final_revision == expected_head
    assert report.action_taken == "initialized_baseline_and_migrated_to_head"
    assert report.schema_drift == []
    assert len(report.business_tables) == 14

    engine = create_engine(url)
    try:
        assert verify_schema_parity(engine) == []
        insp = inspect(engine)
        assert "alembic_version" in insp.get_table_names()
        checks = insp.get_check_constraints("ratings")
        assert any("rating" in (c.get("sqltext") or "").lower() for c in checks)
    finally:
        engine.dispose()


def test_repeated_bootstrap_invocation_is_safe_noop(tmp_path: Path):
    db_path = tmp_path / "repeat_noop.test.db"
    url = _sqlite_url(db_path)

    first = bootstrap_database(url)
    assert first.final_state == DatabaseState.VALID_HEAD.value

    # Seed one row to prove valid head no-op preserves data
    eng = create_engine(url)
    try:
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO users (id, email, password_hash, role, status, failed_login_attempts) "
                    "VALUES (:id, :email, 'hash', 'user', 'active', 0)"
                ),
                {"id": uuid.uuid4().hex, "email": "preserve@example.com"},
            )
    finally:
        eng.dispose()

    second = bootstrap_database(url)
    assert second.initial_state == DatabaseState.VALID_HEAD.value
    assert second.final_state == DatabaseState.VALID_HEAD.value
    assert second.action_taken == "noop_already_at_head"

    eng = create_engine(url)
    try:
        with eng.connect() as conn:
            emails = conn.execute(text("SELECT email FROM users")).scalars().all()
            assert emails == ["preserve@example.com"]
    finally:
        eng.dispose()


def test_valid_pre_1780_baseline_upgrades_to_head_and_preserves_data(tmp_path: Path):
    db_path = tmp_path / "pre_1780_baseline.test.db"
    url = _sqlite_url(db_path)
    eng = create_engine(url)
    user_id = uuid.uuid4().hex
    movie_id = uuid.uuid4().hex

    try:
        pre_md = build_pre_1780_metadata("sqlite")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
            conn.execute(
                text(
                    "INSERT INTO users (id, email, password_hash, role, status, failed_login_attempts) "
                    "VALUES (:id, 'pre@example.com', 'h', 'user', 'active', 0)"
                ),
                {"id": user_id},
            )
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, poster_path) "
                    "VALUES (:id, 'Pre-Alembic Movie', '/p.jpg')"
                ),
                {"id": movie_id},
            )
        state, _ = inspect_database_state(eng)
        assert state == DatabaseState.VALID_PRE_1780_BASELINE
    finally:
        eng.dispose()

    report = bootstrap_database(url)
    assert report.initial_state == DatabaseState.VALID_PRE_1780_BASELINE.value
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.action_taken == "migrated_valid_pre_1780_baseline_to_head"
    assert report.schema_drift == []

    eng = create_engine(url)
    try:
        with eng.connect() as conn:
            titles = conn.execute(text("SELECT title FROM movies")).scalars().all()
            emails = conn.execute(text("SELECT email FROM users")).scalars().all()
            assert titles == ["Pre-Alembic Movie"]
            assert emails == ["pre@example.com"]
    finally:
        eng.dispose()


def test_valid_intermediate_revision_upgrades_and_preserves_data(tmp_path: Path):
    db_path = tmp_path / "intermediate.test.db"
    url = _sqlite_url(db_path)
    eng = create_engine(url)
    try:
        pre_md = build_pre_1780_metadata("sqlite")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
            conn.execute(
                text("INSERT INTO movies (id, title) VALUES (:id, 'MidRev Movie')"),
                {"id": uuid.uuid4().hex},
            )
        cfg = get_alembic_config(database_url=url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "c3a1f7e9d042")

        state, info = inspect_database_state(eng)
        assert state == DatabaseState.VALID_INTERMEDIATE_REVISION
        assert info["revisions"] == ["c3a1f7e9d042"]
    finally:
        eng.dispose()

    report = bootstrap_database(url)
    assert report.initial_state == DatabaseState.VALID_INTERMEDIATE_REVISION.value
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.final_revision == "e4b8c3f1a907"

    eng = create_engine(url)
    try:
        with eng.connect() as conn:
            assert conn.execute(text("SELECT title FROM movies")).scalar() == "MidRev Movie"
    finally:
        eng.dispose()


def test_unknown_revision_rejected_without_mutation(tmp_path: Path):
    db_path = tmp_path / "unknown_rev.test.db"
    url = _sqlite_url(db_path)
    eng = create_engine(url)
    try:
        with eng.begin() as conn:
            conn.execute(text("CREATE TABLE alembic_version (version_num VARCHAR(32) NOT NULL)"))
            conn.execute(text("INSERT INTO alembic_version (version_num) VALUES ('deadbeef9999')"))
        state, _ = inspect_database_state(eng)
        assert state == DatabaseState.UNKNOWN_REVISION
    finally:
        eng.dispose()

    with pytest.raises(DatabaseBootstrapError, match="UNKNOWN_REVISION"):
        bootstrap_database(url)

    eng = create_engine(url)
    try:
        with eng.connect() as conn:
            assert (
                conn.execute(text("SELECT version_num FROM alembic_version")).scalar()
                == "deadbeef9999"
            )
    finally:
        eng.dispose()


def test_partial_or_inconsistent_schema_rejected_without_auto_repair(tmp_path: Path):
    db_path = tmp_path / "partial.test.db"
    url = _sqlite_url(db_path)
    eng = create_engine(url)
    try:
        # Partial subset of tables (count != 6 and missing required cols)
        with eng.begin() as conn:
            conn.execute(text("CREATE TABLE users (id TEXT PRIMARY KEY, email TEXT NOT NULL)"))
            conn.execute(text("CREATE TABLE movies (id TEXT PRIMARY KEY, title TEXT NOT NULL)"))
        state, info = inspect_database_state(eng)
        assert state == DatabaseState.PARTIAL_OR_INCONSISTENT
        assert info["schema_drift"]
    finally:
        eng.dispose()

    with pytest.raises(DatabaseBootstrapError, match="PARTIAL_OR_INCONSISTENT"):
        bootstrap_database(url)

    eng = create_engine(url)
    try:
        insp = inspect(eng)
        assert set(insp.get_table_names()) == {"users", "movies"}
    finally:
        eng.dispose()


def test_same_table_count_missing_columns_still_rejected(tmp_path: Path):
    """Do NOT infer baseline compatibility from table count alone."""
    db_path = tmp_path / "bad_cols_6tables.test.db"
    url = _sqlite_url(db_path)
    eng = create_engine(url)
    try:
        with eng.begin() as conn:
            for tbl in ("users", "movies", "ratings", "user_favorites", "watch_history", "admin_audit_logs"):
                conn.execute(text(f"CREATE TABLE {tbl} (id TEXT PRIMARY KEY)"))
        state, info = inspect_database_state(eng)
        assert state == DatabaseState.PARTIAL_OR_INCONSISTENT
        assert info["schema_drift"]
    finally:
        eng.dispose()

    with pytest.raises(DatabaseBootstrapError, match="PARTIAL_OR_INCONSISTENT"):
        bootstrap_database(url)


def test_head_with_schema_drift_rejected(tmp_path: Path):
    db_path = tmp_path / "drifted_head.test.db"
    url = _sqlite_url(db_path)
    bootstrap_database(url)

    eng = create_engine(url)
    try:
        with eng.begin() as conn:
            conn.execute(text("DROP TABLE metadata_review_events"))
        state, info = inspect_database_state(eng)
        assert state == DatabaseState.HEAD_WITH_SCHEMA_DRIFT
        assert "metadata_review_events" in " ".join(info["schema_drift"])
    finally:
        eng.dispose()

    with pytest.raises(DatabaseBootstrapError, match="HEAD_WITH_SCHEMA_DRIFT"):
        bootstrap_database(url)


def test_dry_run_and_inspect_only_do_not_mutate_empty_db(tmp_path: Path):
    db_path = tmp_path / "dry_run.test.db"
    url = _sqlite_url(db_path)

    dry = bootstrap_database(url, dry_run=True)
    assert dry.initial_state == DatabaseState.EMPTY.value
    assert dry.action_taken == "dry_run_planned"

    insp_rep = bootstrap_database(url, inspect_only=True)
    assert insp_rep.initial_state == DatabaseState.EMPTY.value
    assert insp_rep.action_taken == "inspect_only"

    eng = create_engine(url)
    try:
        assert inspect(eng).get_table_names() == []
    finally:
        eng.dispose()


def test_missing_or_unsafe_configuration_and_password_redaction(tmp_path: Path):
    with pytest.raises(DatabaseBootstrapError):
        bootstrap_database("")

    with pytest.raises(DatabaseBootstrapError):
        bootstrap_database("mysql://user:secret@localhost/db")

    redacted = redact_database_url("postgresql://admin:SuperSecret123@db.host:5432/test_db")
    assert "SuperSecret123" not in redacted
    assert "test_db" in redacted

    # CLI exits nonzero cleanly when --database-url missing (and --use-env-database-url not given)
    proc = subprocess.run(
        [sys.executable, str(_BACKEND_DIR / "scripts" / "init_db.py")],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode != 0
    assert "ERROR:" in proc.stderr

    # CLI exits 0 on valid isolated SQLite path
    cli_db = tmp_path / "cli_init.test.db"
    proc_ok = subprocess.run(
        [
            sys.executable,
            str(_BACKEND_DIR / "scripts" / "init_db.py"),
            "--database-url",
            _sqlite_url(cli_db),
        ],
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert proc_ok.returncode == 0, proc_ok.stderr
    payload = json.loads(proc_ok.stdout)
    assert payload["final_state"] == "VALID_HEAD"
    assert payload["final_revision"] == "e4b8c3f1a907"


def test_postgresql_pre_1780_ddl_compiles_cleanly():
    """Static DDL check proving PostgreSQL dialect baseline uses UUID, BOOLEAN, and named FKs."""
    pre_pg = build_pre_1780_metadata("postgresql")
    assert set(pre_pg.tables.keys()) == {
        "admin_audit_logs",
        "movies",
        "ratings",
        "user_favorites",
        "users",
        "watch_history",
    }
    ddl_sql = "\n".join(
        str(sa.schema.CreateTable(tbl).compile(dialect=postgresql.dialect()))
        for tbl in pre_pg.sorted_tables
    )
    assert "UUID" in ddl_sql
    assert "BOOLEAN" in ddl_sql
    assert "ck_rating_range" in ddl_sql
    assert "ratings_movie_id_fkey" in ddl_sql
    assert "user_favorites_movie_id_fkey" in ddl_sql
    assert "watch_history_movie_id_fkey" in ddl_sql


def test_fresh_isolated_postgresql_bootstrap():
    """
    Runs ONLY when an explicitly authorized disposable test PostgreSQL URL
    is provided via ``TEST_POSTGRES_URL`` or ``MOVSUG_TEST_POSTGRES_URL``
    (database name must contain 'test' and differ from ``DATABASE_URL``).
    When ``REQUIRE_POSTGRES_TESTS=1`` is set, missing config fails instead of skipping.
    """
    from tests.test_postgres_integration import (
        reset_postgres_public_schema,
        resolve_test_postgres_url,
    )

    pg_url = resolve_test_postgres_url()
    reset_postgres_public_schema(pg_url)

    report = bootstrap_database(pg_url)
    assert report.dialect == "postgresql"
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.final_revision == "e4b8c3f1a907"
    assert report.schema_drift == []


def test_upgrade_from_previous_head_b8a4_to_c9f1_preserves_users_and_parity(tmp_path: Path):
    """Upgrading from b8a4e2c1d905 -> c9f1d4e8a723 adds token_version=0 cleanly with zero drift."""
    db_path = tmp_path / "upgrade_b8a4_c9f1.test.db"
    url = _sqlite_url(db_path)
    eng = create_engine(url)
    user_id = uuid.uuid4().hex
    try:
        pre_md = build_pre_1780_metadata("sqlite")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
            conn.execute(
                text(
                    "INSERT INTO users (id, email, password_hash, role, status, failed_login_attempts) "
                    "VALUES (:id, 'legacy-b8a4@example.com', 'hash', 'user', 'active', 0)"
                ),
                {"id": user_id},
            )
        cfg = get_alembic_config(database_url=url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "b8a4e2c1d905")
    finally:
        eng.dispose()

    report = bootstrap_database(url)
    assert report.initial_state == DatabaseState.VALID_INTERMEDIATE_REVISION.value
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.final_revision == "e4b8c3f1a907"
    assert report.schema_drift == []
    assert "password_change_requests" in report.business_tables
    assert "movie_subtitles" in report.business_tables

    eng = create_engine(url)
    try:
        with eng.connect() as conn:
            row = conn.execute(
                text("SELECT email, token_version FROM users WHERE email = 'legacy-b8a4@example.com'")
            ).fetchone()
            assert row is not None
            assert row[0] == "legacy-b8a4@example.com"
            assert row[1] == 0
    finally:
        eng.dispose()


def test_upgrade_from_c9f1_to_d7e2_preserves_data_and_constraints(tmp_path: Path):
    """Upgrading c9f1d4e8a723 -> d7e2a4b9c106 preserves sentinel data, keeps age_rating=NULL, and enforces constraints."""
    db_path = tmp_path / "upgrade_c9f1_d7e2.test.db"
    url = _sqlite_url(db_path)
    eng = create_engine(url)
    user_id = uuid.uuid4().hex
    movie_id = uuid.uuid4().hex
    try:
        pre_md = build_pre_1780_metadata("sqlite")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
        cfg = get_alembic_config(database_url=url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "c9f1d4e8a723")

        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO users (id, email, password_hash, role, status, failed_login_attempts, token_version) "
                    "VALUES (:id, 'sentinel-c9f1@example.com', 'hash', 'user', 'active', 0, 0)"
                ),
                {"id": user_id},
            )
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, is_public_domain, media_rights_status) "
                    "VALUES (:id, 'Sentinel Movie', 0, 'unknown')"
                ),
                {"id": movie_id},
            )
    finally:
        eng.dispose()

    report = bootstrap_database(url)
    assert report.initial_state == DatabaseState.VALID_INTERMEDIATE_REVISION.value
    assert report.final_state == DatabaseState.VALID_HEAD.value
    assert report.final_revision == "e4b8c3f1a907"
    assert report.schema_drift == []
    assert "movie_subtitles" in report.business_tables

    eng = create_engine(url)
    try:
        with eng.connect() as conn:
            mrow = conn.execute(
                text("SELECT title, age_rating, content_warning FROM movies WHERE id = :id"),
                {"id": movie_id},
            ).fetchone()
            assert mrow == ("Sentinel Movie", None, None)

        # ck_movies_age_rating must reject invalid values
        with pytest.raises(sa.exc.IntegrityError):
            with eng.begin() as conn:
                conn.execute(
                    text(
                        "INSERT INTO movies (id, title, is_public_domain, media_rights_status, age_rating) "
                        "VALUES (:id, 'Bad Rating', 0, 'unknown', 'R21')"
                    ),
                    {"id": uuid.uuid4().hex},
                )
    finally:
        eng.dispose()


def test_upgrade_d7e2_to_e4b8_preserves_subtitles_and_rejects_duplicate_defaults(tmp_path: Path):
    """CONC-07/CONC-08/CONC-04: d7e2 -> e4b8 preserves valid tracks and fails closed on duplicates."""
    ok_db = tmp_path / "upgrade_d7e2_ok.test.db"
    ok_url = _sqlite_url(ok_db)
    eng = create_engine(ok_url)
    mid = uuid.uuid4().hex
    try:
        pre_md = build_pre_1780_metadata("sqlite")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
        cfg = get_alembic_config(database_url=ok_url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "d7e2a4b9c106")
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, is_public_domain, media_rights_status, age_rating) "
                    "VALUES (:id, 'Subtitle Preserve', 0, 'unknown', 'PG16')"
                ),
                {"id": mid},
            )
            conn.execute(
                text(
                    "INSERT INTO movie_subtitles "
                    "(id, movie_id, language_code, label, storage_key, is_default, file_size, content_sha256, created_at, updated_at) "
                    "VALUES (:id, :mid, 'vi', 'Tieng Viet', :sk, 1, 100, :sha, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
                ),
                {"id": uuid.uuid4().hex, "mid": mid, "sk": f"movie_{mid}/vi.vtt", "sha": "a" * 64},
            )
    finally:
        eng.dispose()

    rep = bootstrap_database(ok_url)
    assert rep.final_revision == "e4b8c3f1a907"
    assert rep.schema_drift == []

    eng = create_engine(ok_url)
    try:
        with pytest.raises(sa.exc.IntegrityError):
            with eng.begin() as conn:
                conn.execute(
                    text(
                        "INSERT INTO movie_subtitles "
                        "(id, movie_id, language_code, label, storage_key, is_default, file_size, content_sha256, created_at, updated_at) "
                        "VALUES (:id, :mid, 'en', 'English', :sk, 1, 120, :sha, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
                    ),
                    {"id": uuid.uuid4().hex, "mid": mid, "sk": f"movie_{mid}/en.vtt", "sha": "b" * 64},
                )
    finally:
        eng.dispose()

    bad_db = tmp_path / "upgrade_d7e2_dup.test.db"
    bad_url = _sqlite_url(bad_db)
    eng = create_engine(bad_url)
    bad_mid = uuid.uuid4().hex
    try:
        pre_md = build_pre_1780_metadata("sqlite")
        with eng.begin() as conn:
            pre_md.create_all(bind=conn)
        cfg = get_alembic_config(database_url=bad_url)
        with eng.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "d7e2a4b9c106")
        with eng.begin() as conn:
            conn.execute(
                text(
                    "INSERT INTO movies (id, title, is_public_domain, media_rights_status) "
                    "VALUES (:id, 'Dup Defaults Movie', 0, 'unknown')"
                ),
                {"id": bad_mid},
            )
            for idx, lang in enumerate(("vi", "en")):
                conn.execute(
                    text(
                        "INSERT INTO movie_subtitles "
                        "(id, movie_id, language_code, label, storage_key, is_default, file_size, content_sha256, created_at, updated_at) "
                        "VALUES (:id, :mid, :lang, :lang, :sk, 1, 100, :sha, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)"
                    ),
                    {
                        "id": uuid.uuid4().hex,
                        "mid": bad_mid,
                        "lang": lang,
                        "sk": f"movie_{bad_mid}/{lang}_{idx}.vtt",
                        "sha": "c" * 64,
                    },
                )
    finally:
        eng.dispose()

    with pytest.raises(RuntimeError, match="duplicate default"):
        bootstrap_database(bad_url)

    eng = create_engine(bad_url)
    try:
        with eng.connect() as conn:
            cnt = conn.execute(
                text("SELECT COUNT(*) FROM movie_subtitles WHERE movie_id = :mid"),
                {"mid": bad_mid},
            ).scalar()
            assert cnt == 2
    finally:
        eng.dispose()
