"""
Regression tests for P0-01 Seed Script Repair (`backend/app/seed.py`).

Uses isolated temporary SQLite databases bootstrapped via Option A (`P0-02`).
"""

from __future__ import annotations

import subprocess
import sys
import uuid
from datetime import date
from pathlib import Path
from unittest.mock import patch

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

_BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from app.models.movie import Movie  # noqa: E402
from app.seed import MOVIES, seed_movies  # noqa: E402
from scripts.init_db import bootstrap_database  # noqa: E402


def _create_isolated_session(tmp_path: Path, name: str = "seed.test.db"):
    db_path = tmp_path / name
    url = f"sqlite:///{db_path.resolve().as_posix()}"
    bootstrap_database(url)
    engine = create_engine(url)
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    return url, engine, Session


def test_first_seed_inserts_all_12_movies_with_poster_and_backdrop_paths(tmp_path: Path):
    _, engine, Session = _create_isolated_session(tmp_path)
    try:
        with Session() as db:
            counts = seed_movies(db)
            assert counts == {"inserted": 12, "skipped": 0}

            rows = db.query(Movie).all()
            assert len(rows) == len(MOVIES) == 12
            for row in rows:
                assert row.poster_path is not None and row.poster_path.startswith("https://")
                assert row.backdrop_path is not None and row.backdrop_path.startswith("https://")
    finally:
        engine.dispose()


def test_second_seed_is_idempotent_without_duplicates(tmp_path: Path):
    _, engine, Session = _create_isolated_session(tmp_path, "idempotent.test.db")
    try:
        with Session() as db:
            first = seed_movies(db)
            assert first == {"inserted": 12, "skipped": 0}

        with Session() as db:
            second = seed_movies(db)
            assert second == {"inserted": 0, "skipped": 12}
            assert db.query(Movie).count() == 12
    finally:
        engine.dispose()


def test_seed_preserves_unrelated_movies_and_does_not_overwrite_existing(tmp_path: Path):
    _, engine, Session = _create_isolated_session(tmp_path, "preserve.test.db")
    try:
        unrelated_id = uuid.uuid4()
        with Session() as db:
            db.add(
                Movie(
                    id=unrelated_id,
                    title="Unrelated Custom Film",
                    overview="Original custom overview",
                    release_date=date(2020, 1, 1),
                    poster_path="/custom/poster.jpg",
                )
            )
            # Pre-existing sample title with custom overview must not be overwritten
            db.add(
                Movie(
                    id=uuid.uuid4(),
                    title="Inception",
                    overview="Custom preserved overview",
                    poster_path="/existing/inception.jpg",
                )
            )
            db.commit()

        with Session() as db:
            counts = seed_movies(db)
            assert counts == {"inserted": 11, "skipped": 1}

            assert db.query(Movie).count() == 13
            unrelated = db.query(Movie).filter(Movie.id == unrelated_id).one()
            assert unrelated.title == "Unrelated Custom Film"
            assert unrelated.poster_path == "/custom/poster.jpg"

            inception = db.query(Movie).filter(Movie.title == "Inception").one()
            assert inception.overview == "Custom preserved overview"
            assert inception.poster_path == "/existing/inception.jpg"
    finally:
        engine.dispose()


def test_seed_rollback_and_error_propagation_on_forced_failure(tmp_path: Path):
    _, engine, Session = _create_isolated_session(tmp_path, "rollback.test.db")
    try:
        with Session() as db:
            with patch.object(db, "commit", side_effect=RuntimeError("forced commit failure")):
                with pytest.raises(RuntimeError, match="forced commit failure"):
                    seed_movies(db)

            # Rollback must leave movies table empty (0 partial inserts)
            assert db.query(Movie).count() == 0
    finally:
        engine.dispose()


def test_seed_cli_isolated_execution_and_failure_exit_code(tmp_path: Path):
    url, engine, Session = _create_isolated_session(tmp_path, "cli_seed.test.db")
    engine.dispose()

    proc = subprocess.run(
        [sys.executable, "-m", "app.seed", "--database-url", url],
        cwd=str(_BACKEND_DIR),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, proc.stderr
    assert "inserted=12 skipped=0" in proc.stdout

    # CLI failure against unbootstrapped empty SQLite exits nonzero cleanly
    bad_db = tmp_path / "uninitialized.test.db"
    proc_fail = subprocess.run(
        [
            sys.executable,
            "-m",
            "app.seed",
            "--database-url",
            f"sqlite:///{bad_db.resolve().as_posix()}",
        ],
        cwd=str(_BACKEND_DIR),
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc_fail.returncode != 0
    assert "ERROR:" in proc_fail.stderr
