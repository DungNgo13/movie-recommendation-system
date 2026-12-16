"""
Offline tests for scripts/validate_migration_pg.py: safety guards and Alembic
revision continuity.  No database connection is made.
"""

import importlib.util
import os

import pytest

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PG_URL = "postgresql://tester:pw-should-not-print@localhost:1/disposable_check"


def _load():
    path = os.path.join(BACKEND_DIR, "scripts", "validate_migration_pg.py")
    spec = importlib.util.spec_from_file_location("validate_migration_pg", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def validator(monkeypatch):
    module = _load()
    monkeypatch.setenv("DATABASE_URL", "sqlite:///./unrelated.db")
    return module


def test_requires_confirmation(validator):
    with pytest.raises(validator.GuardError, match="confirm-disposable"):
        validator.check_guards(PG_URL, confirm=False)


def test_rejects_non_postgres_urls(validator):
    with pytest.raises(validator.GuardError, match="PostgreSQL"):
        validator.check_guards("sqlite:///./x.db", confirm=True)


def test_rejects_configured_database_url(validator, monkeypatch):
    monkeypatch.setenv("DATABASE_URL", PG_URL)
    with pytest.raises(validator.GuardError, match="configured DATABASE_URL"):
        validator.check_guards(PG_URL, confirm=True)


def test_accepts_distinct_disposable_postgres_url(validator):
    validator.check_guards(PG_URL, confirm=True)


def test_main_refusal_exit_code_and_no_password_leak(validator, capsys):
    assert validator.main(["--url", PG_URL]) == 2
    assert "pw-should-not-print" not in capsys.readouterr().out


def test_revision_chain_single_head_and_continuous(validator):
    from alembic.config import Config

    config = Config(os.path.join(BACKEND_DIR, "alembic.ini"))
    config.set_main_option("script_location", os.path.join(BACKEND_DIR, "alembic"))
    chain = validator.check_revision_chain(config)
    assert chain[0] == validator.HEAD_REVISION == "e4b8c3f1a907"
    assert chain[1] == validator.SUBTITLES_AGE_RATING_REVISION == "d7e2a4b9c106"
    assert chain[2] == validator.FIN04B_SECURITY_REVISION == "c9f1d4e8a723"
    assert chain[3] == validator.ENRICHMENT_REVISION == "b8a4e2c1d905"
    assert chain[4] == validator.TARGET_REVISION == "a1e5c7b9d3f2"
    assert chain[5] == validator.R2_REVISION == "f7c3d9a1b2e4"
    assert chain[6] == validator.PREVIOUS_REVISION
    assert chain[-1] == "1780d0eefc59"
    assert len(chain) == len(set(chain))


def test_validator_head_alignment_logic(validator, capsys):
    """DEF-PG-SCRIPT-01: _verify_upgraded must assert HEAD_REVISION rather than older TARGET_REVISION."""
    import inspect as py_inspect

    src = py_inspect.getsource(validator._verify_upgraded)
    assert "HEAD_REVISION" in src
    assert "TARGET_REVISION" not in src
    src_down = py_inspect.getsource(validator._verify_downgraded)
    assert "password_change_requests" in src_down
    assert "movie_subtitles" in src_down
