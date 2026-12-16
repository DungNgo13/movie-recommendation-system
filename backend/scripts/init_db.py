"""
Safe Database Bootstrap & Schema Verification (Option A — P0-02).

Initializes an empty database by reconstructing the exact historical pre-1780
baseline schema (6 business tables) and running all historical Alembic
migrations linearly to the current repository head (never using
``Base.metadata.create_all()`` + ``alembic stamp head``).

Safety & Transaction Notes:
  - Requires an explicit database URL or ``--use-env-database-url`` opt-in;
    never falls back silently to production credentials.
  - Detects 7 explicit database states before mutating anything and rejects
    unknown, partial, or drifted schemas loudly with nonzero exit status.
  - DDL atomicity depends on the underlying database engine and Alembic
    transaction mode (SQLite batch-mode alters and DDL do not support universal
    multi-step rollback on all failure boundaries); back up existing databases
    before running migrations.

Usage examples (from ``backend/`` or repo root):
  python backend/scripts/init_db.py --database-url sqlite:///./local_dev.db
  python backend/scripts/init_db.py --database-url sqlite:///./local_dev.db --dry-run
  python backend/scripts/init_db.py --database-url sqlite:///./local_dev.db --inspect-only
"""

from __future__ import annotations

import argparse
import enum
import json
import logging
import os
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import sqlalchemy as sa
from alembic import command
from alembic.config import Config as AlembicConfig
from alembic.script import ScriptDirectory
from dotenv import load_dotenv
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKeyConstraint,
    Index,
    Integer,
    MetaData,
    Numeric,
    PrimaryKeyConstraint,
    String,
    Table,
    Text,
    UniqueConstraint,
    create_engine,
    inspect,
    text,
)
from sqlalchemy.dialects.postgresql import JSON as PG_JSON
from sqlalchemy.engine import Engine
from sqlalchemy.engine.url import make_url
from sqlalchemy.sql.sqltypes import NullType

_SCRIPTS_DIR = Path(__file__).resolve().parent
_BACKEND_DIR = _SCRIPTS_DIR.parent
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from app.database import Base  # noqa: E402
from app.models import admin_audit_log as _m_audit  # noqa: E402, F401
from app.models import metadata_enrichment as _m_enrich  # noqa: E402, F401
from app.models import movie as _m_movie  # noqa: E402, F401
from app.models import movie_asset as _m_asset  # noqa: E402, F401
from app.models import movie_subtitle as _m_subtitle  # noqa: E402, F401
from app.models import password_change_request as _m_pwd_req  # noqa: E402, F401
from app.models import rating as _m_rating  # noqa: E402, F401
from app.models import upload_session as _m_upload  # noqa: E402, F401
from app.models import user as _m_user  # noqa: E402, F401
from app.models import user_favorite as _m_fav  # noqa: E402, F401
from app.models import watch_history as _m_watch  # noqa: E402, F401

logger = logging.getLogger(__name__)


class DatabaseState(str, enum.Enum):
    EMPTY = "EMPTY"
    VALID_PRE_1780_BASELINE = "VALID_PRE_1780_BASELINE"
    VALID_INTERMEDIATE_REVISION = "VALID_INTERMEDIATE_REVISION"
    VALID_HEAD = "VALID_HEAD"
    UNKNOWN_REVISION = "UNKNOWN_REVISION"
    PARTIAL_OR_INCONSISTENT = "PARTIAL_OR_INCONSISTENT"
    HEAD_WITH_SCHEMA_DRIFT = "HEAD_WITH_SCHEMA_DRIFT"


class DatabaseBootstrapError(RuntimeError):
    """Raised when DB state, configuration, or schema verification fails."""


@dataclass
class BootstrapReport:
    database_url_redacted: str
    dialect: str
    initial_state: str
    final_state: str
    initial_revisions: list[str] = field(default_factory=list)
    final_revision: str | None = None
    expected_head: str | None = None
    action_taken: str = "none"
    dry_run: bool = False
    schema_drift: list[str] = field(default_factory=list)
    business_tables: list[str] = field(default_factory=list)


PRE_1780_TABLE_NAMES = frozenset(
    {
        "users",
        "movies",
        "ratings",
        "user_favorites",
        "watch_history",
        "admin_audit_logs",
    }
)


def redact_database_url(database_url: str) -> str:
    """Return URL safe for logs/diagnostics with any password masked."""
    try:
        return make_url(database_url).render_as_string(hide_password=True)
    except Exception:
        return "<invalid-database-url>"


def get_alembic_config(database_url: str | None = None) -> AlembicConfig:
    """Load backend/alembic.ini with explicit script_location and optional URL."""
    ini_path = _BACKEND_DIR / "alembic.ini"
    if not ini_path.is_file():
        raise DatabaseBootstrapError(f"Missing Alembic config: {ini_path}")
    cfg = AlembicConfig(str(ini_path))
    cfg.set_main_option("script_location", str(_BACKEND_DIR / "alembic"))
    if database_url is not None:
        cfg.set_main_option("sqlalchemy.url", database_url)
    return cfg


def get_migration_graph() -> tuple[str, list[str]]:
    """Introspect Alembic script directory dynamically (head, ordered down->head)."""
    cfg = get_alembic_config()
    script_dir = ScriptDirectory.from_config(cfg)
    heads = script_dir.get_heads()
    if len(heads) != 1:
        raise DatabaseBootstrapError(
            f"Expected single Alembic head revision, found: {heads}"
        )
    head = heads[0]
    ordered = [rev.revision for rev in reversed(list(script_dir.walk_revisions("base", head)))]
    return head, ordered


def build_pre_1780_metadata(dialect_name: str = "sqlite") -> MetaData:
    """
    Reconstruct the exact 6 pre-Alembic baseline tables existing immediately
    before revision ``1780d0eefc59_initial_baseline.py`` (Git commit ``a7b11315^``).

    PostgreSQL uses ``sa.Uuid()`` and ``sa.Boolean()`` so ``1780d0eefc59``'s
    ``alter_column(..., type_=sa.UUID()/sa.Boolean())`` without ``USING`` succeeds,
    while SQLite starts with ``sa.Numeric()`` and ``sa.Integer()`` so ``1780d0eefc59``'s
    ``batch_alter_table`` executes authentically.
    """
    md = MetaData()
    is_pg = dialect_name.startswith("postgres")
    id_type: Any = sa.Uuid() if is_pg else Numeric()
    completed_type: Any = Boolean() if is_pg else Integer()
    completed_default = sa.text("false") if is_pg else sa.text("0")

    Table(
        "admin_audit_logs",
        md,
        Column("id", id_type, nullable=False),
        Column("admin_user_email", String(255), nullable=False),
        Column("action_type", String(50), nullable=False),
        Column("target_type", String(50), nullable=False),
        Column("target_id", String(255), nullable=True),
        Column("description", Text(), nullable=True),
        Column("created_at", DateTime(), nullable=True),
        PrimaryKeyConstraint("id"),
        Index("ix_admin_audit_logs_admin_user_email", "admin_user_email"),
        Index("ix_admin_audit_logs_action_type", "action_type"),
        Index("ix_admin_audit_logs_created_at", "created_at"),
    )

    Table(
        "users",
        md,
        Column("id", id_type, nullable=False),
        Column("email", String(255), nullable=False),
        Column("password_hash", String(255), nullable=False),
        Column("role", String(50), nullable=False),
        Column("status", String(20), nullable=False),
        Column("created_at", DateTime(), nullable=True),
        Column("last_login_ip", String(45), nullable=True),
        Column("last_login_at", DateTime(), nullable=True),
        Column("last_password_change", DateTime(), nullable=True),
        Column("last_email_change", DateTime(), nullable=True),
        Column("failed_login_attempts", Integer(), nullable=False),
        Column("password_reset_token", String(64), nullable=True),
        Column("password_reset_expires", DateTime(), nullable=True),
        Column("avatar_path", String(255), nullable=True),
        PrimaryKeyConstraint("id"),
        Index("ix_users_email", "email", unique=True),
    )

    Table(
        "movies",
        md,
        Column("id", id_type, nullable=False),
        Column("title", String(255), nullable=False),
        Column("overview", Text(), nullable=True),
        Column("release_date", Date(), nullable=True),
        Column("genres", PG_JSON(astext_type=Text()), nullable=True),
        Column("cast", PG_JSON(astext_type=Text()), nullable=True),
        Column("keywords", PG_JSON(astext_type=Text()), nullable=True),
        Column("director", String(100), nullable=True),
        Column("poster_path", String(255), nullable=True),
        Column("backdrop_path", String(255), nullable=True),
        Column("video_source_path", String(255), nullable=True),
        Column("video_original_filename", String(255), nullable=True),
        Column("processing_status", String(50), nullable=True),
        Column("processing_progress", Integer(), nullable=True),
        Column("processing_step", String(100), nullable=True),
        Column("hls_playlist_path", String(255), nullable=True),
        Column("processing_error", Text(), nullable=True),
        Column("available_qualities", String(100), nullable=True),
        PrimaryKeyConstraint("id"),
        Index("ix_movies_title", "title"),
    )

    Table(
        "ratings",
        md,
        Column("id", id_type, nullable=False),
        Column("user_id", id_type, nullable=False),
        Column("movie_id", id_type, nullable=False),
        Column("rating", Integer(), nullable=False),
        Column("created_at", DateTime(), nullable=True),
        Column("updated_at", DateTime(), nullable=True),
        PrimaryKeyConstraint("id"),
        ForeignKeyConstraint(["user_id"], ["users.id"], name="ratings_user_id_fkey"),
        ForeignKeyConstraint(["movie_id"], ["movies.id"], name="ratings_movie_id_fkey"),
        UniqueConstraint("user_id", "movie_id", name="uq_user_movie_rating"),
        CheckConstraint("rating >= 1 AND rating <= 5", name="ck_rating_range"),
        Index("ix_ratings_user_id", "user_id"),
        Index("ix_ratings_movie_id", "movie_id"),
    )

    Table(
        "user_favorites",
        md,
        Column("id", id_type, nullable=False),
        Column("user_id", id_type, nullable=False),
        Column("movie_id", id_type, nullable=False),
        Column("created_at", DateTime(), nullable=True),
        PrimaryKeyConstraint("id"),
        ForeignKeyConstraint(["user_id"], ["users.id"], name="user_favorites_user_id_fkey"),
        ForeignKeyConstraint(["movie_id"], ["movies.id"], name="user_favorites_movie_id_fkey"),
        UniqueConstraint("user_id", "movie_id", name="uq_user_movie"),
        Index("ix_user_favorites_user_id", "user_id"),
    )

    Table(
        "watch_history",
        md,
        Column("id", id_type, nullable=False),
        Column("user_id", id_type, nullable=False),
        Column("movie_id", id_type, nullable=False),
        watched_col := Column("watched_at", DateTime(), nullable=True),
        Column("progress_percent", Integer(), nullable=True),
        Column("playback_position_seconds", Integer(), nullable=True),
        Column("duration_seconds", Integer(), nullable=True),
        Column("is_completed", completed_type, nullable=True, server_default=completed_default),
        PrimaryKeyConstraint("id"),
        ForeignKeyConstraint(["user_id"], ["users.id"], name="watch_history_user_id_fkey"),
        ForeignKeyConstraint(["movie_id"], ["movies.id"], name="watch_history_movie_id_fkey"),
        UniqueConstraint("user_id", "movie_id", name="uq_user_movie_watch"),
        Index("ix_watch_history_user_id", "user_id"),
    )
    del watched_col

    return md


def _normalize_logical_type(col_type: Any) -> str:
    """Normalize SQLAlchemy/reflected column types across SQLite & PostgreSQL."""
    if isinstance(col_type, NullType):
        return "UNKNOWN"
    txt = str(col_type).upper()
    cls_name = type(col_type).__name__.upper()
    if "UUID" in txt or "UUID" in cls_name or txt in ("NUMERIC", "CHAR(32)", "CHAR(36)"):
        return "UUID_OR_NUMERIC"
    if "JSON" in txt or "JSON" in cls_name:
        return "JSON"
    if "BOOL" in txt or "BOOLEAN" in cls_name:
        return "BOOLEAN"
    if "BIGINT" in txt or "BIGINTEGER" in cls_name:
        return "BIGINT"
    if "INT" in txt:
        return "INTEGER"
    if "FLOAT" in txt or "REAL" in txt or "DOUBLE" in txt:
        return "FLOAT"
    if "DATETIME" in txt or "TIMESTAMP" in txt:
        return "DATETIME"
    if "DATE" in txt:
        return "DATE"
    if "TEXT" in txt or "CLOB" in txt:
        return "TEXT"
    if "VARCHAR" in txt or "STRING" in cls_name:
        return f"VARCHAR({getattr(col_type, 'length', None)})"
    return txt


def _normalize_default(raw_default: Any) -> str | None:
    if raw_default is None:
        return None
    s = str(raw_default).strip().lower()
    if "::" in s:
        s = s.split("::", 1)[0].strip()
    s = s.strip("'")
    if s in ("0", "false"):
        return "false"
    if s in ("1", "true"):
        return "true"
    if "now" in s or "current_timestamp" in s:
        return "now()"
    return s


def _read_alembic_revisions(engine: Engine) -> tuple[bool, list[str]]:
    insp = inspect(engine)
    if "alembic_version" not in insp.get_table_names():
        return False, []
    with engine.connect() as conn:
        rows = conn.execute(text("SELECT version_num FROM alembic_version")).fetchall()
    return True, [str(r[0]) for r in rows]


def _check_pre_1780_baseline_shape(engine: Engine) -> list[str]:
    """Verify exact 6 pre-1780 tables and columns without requiring migration cols."""
    diffs: list[str] = []
    insp = inspect(engine)
    business_tables = {t for t in insp.get_table_names() if t != "alembic_version"}
    if business_tables != PRE_1780_TABLE_NAMES:
        diffs.append(
            f"pre-1780 table mismatch: actual={sorted(business_tables)} expected={sorted(PRE_1780_TABLE_NAMES)}"
        )
        return diffs

    pre_md = build_pre_1780_metadata(engine.dialect.name)
    for tname, expected_table in pre_md.tables.items():
        actual_cols = {c["name"] for c in insp.get_columns(tname)}
        expected_cols = {c.name for c in expected_table.columns}
        if actual_cols != expected_cols:
            diffs.append(
                f"pre-1780 column mismatch on {tname}: missing={sorted(expected_cols - actual_cols)} extra={sorted(actual_cols - expected_cols)}"
            )
    return diffs


def verify_schema_parity(engine: Engine) -> list[str]:
    """
    Compare live database schema (excluding alembic_version) against ORM
    ``Base.metadata`` covering tables, columns, normalized types, nullability,
    primary keys, foreign keys, unique constraints, check constraints,
    indexes, and key server defaults.
    """
    diffs: list[str] = []
    insp = inspect(engine)
    is_pg = engine.dialect.name.startswith("postgres")

    actual_tables = {t for t in insp.get_table_names() if t != "alembic_version"}
    expected_tables = set(Base.metadata.tables.keys())
    if actual_tables != expected_tables:
        missing = sorted(expected_tables - actual_tables)
        extra = sorted(actual_tables - expected_tables)
        if missing:
            diffs.append(f"missing_tables={missing}")
        if extra:
            diffs.append(f"extra_tables={extra}")
        return diffs

    for tname in sorted(expected_tables):
        orm_table = Base.metadata.tables[tname]
        actual_cols = {c["name"]: c for c in insp.get_columns(tname)}
        expected_cols = {c.name: c for c in orm_table.columns}

        if set(actual_cols) != set(expected_cols):
            miss_c = sorted(set(expected_cols) - set(actual_cols))
            extra_c = sorted(set(actual_cols) - set(expected_cols))
            diffs.append(f"{tname}: column_mismatch missing={miss_c} extra={extra_c}")
            continue

        for cname, exp_col in expected_cols.items():
            act_col = actual_cols[cname]
            exp_type = _normalize_logical_type(exp_col.type)
            act_type = _normalize_logical_type(act_col["type"])
            # SQLite reflects JSON as TEXT/JSON depending on affinity
            if exp_type == "JSON" and not is_pg and act_type in ("JSON", "TEXT"):
                pass
            elif exp_type != act_type:
                diffs.append(f"{tname}.{cname}: type actual={act_type} expected={exp_type}")

            if bool(act_col["nullable"]) != bool(exp_col.nullable):
                diffs.append(
                    f"{tname}.{cname}: nullable actual={act_col['nullable']} expected={exp_col.nullable}"
                )

            if exp_col.server_default is not None:
                exp_def = _normalize_default(exp_col.server_default.arg)
                act_def = _normalize_default(act_col.get("default"))
                # sa.func.now() renders differently across backends
                if exp_def != act_def and not (exp_def is None and act_def is None):
                    diffs.append(
                        f"{tname}.{cname}: server_default actual={act_def!r} expected={exp_def!r}"
                    )

        # Primary key
        act_pk = insp.get_pk_constraint(tname).get("constrained_columns") or []
        exp_pk = [c.name for c in orm_table.primary_key.columns]
        if act_pk != exp_pk:
            diffs.append(f"{tname}: pk actual={act_pk} expected={exp_pk}")

        # Foreign keys
        act_fks = {
            (
                tuple(fk["constrained_columns"]),
                fk["referred_table"],
                tuple(fk["referred_columns"]),
            ): (fk.get("options") or {}).get("ondelete")
            for fk in insp.get_foreign_keys(tname)
        }
        exp_fks = {
            (
                tuple(fk.parent.name for fk in fkc.elements),
                fkc.referred_table.name,
                tuple(el.column.name for el in fkc.elements),
            ): fkc.ondelete
            for fkc in orm_table.foreign_key_constraints
        }
        if set(act_fks) != set(exp_fks):
            diffs.append(
                f"{tname}: fk_mismatch actual={sorted(act_fks)} expected={sorted(exp_fks)}"
            )
        elif is_pg:
            for fk_sig, exp_ondel in exp_fks.items():
                if (act_fks[fk_sig] or "").upper() != (exp_ondel or "").upper():
                    diffs.append(
                        f"{tname}: fk_ondelete {fk_sig} actual={act_fks[fk_sig]} expected={exp_ondel}"
                    )

        # Unique constraints & unique indexes unified across SQLite/PG dialects
        act_uniques = {
            tuple(uc["column_names"]) for uc in insp.get_unique_constraints(tname)
        } | {
            tuple(ix["column_names"]) for ix in insp.get_indexes(tname) if ix.get("unique")
        }
        exp_uniques = {
            tuple(c.name for c in uc.columns)
            for uc in orm_table.constraints
            if isinstance(uc, UniqueConstraint)
        } | {
            tuple(c.name for c in ix.columns)
            for ix in orm_table.indexes
            if ix.unique
        } | {
            (c.name,) for c in orm_table.columns if c.unique
        }
        if not exp_uniques.issubset(act_uniques):
            diffs.append(
                f"{tname}: missing_unique actual={sorted(act_uniques)} expected={sorted(exp_uniques)}"
            )

        # Non-unique & explicit indexes (unique columns are verified via act_uniques above)
        act_indexes = {tuple(ix["column_names"]) for ix in insp.get_indexes(tname)}
        exp_indexes = {tuple(c.name for c in ix.columns) for ix in orm_table.indexes} | {
            (c.name,) for c in orm_table.columns if c.index
        }
        if not exp_indexes.issubset(act_indexes):
            diffs.append(
                f"{tname}: missing_indexes={sorted(exp_indexes - act_indexes)}"
            )

        # Check constraints (ratings ck_rating_range and movies ck_movies_age_rating)
        exp_checks = [c for c in orm_table.constraints if isinstance(c, CheckConstraint)]
        if exp_checks:
            act_checks = insp.get_check_constraints(tname)
            if not act_checks:
                diffs.append(f"{tname}: missing check constraint(s)")
            elif tname == "ratings":
                sqls = " ".join((c.get("sqltext") or "").lower() for c in act_checks)
                if "rating" not in sqls or "1" not in sqls or "5" not in sqls:
                    diffs.append(f"{tname}: check constraint mismatch ({sqls!r})")
            elif tname == "movies":
                sqls = " ".join((c.get("sqltext") or "").lower() for c in act_checks)
                if "age_rating" not in sqls or "pg16" not in sqls or "pg18" not in sqls:
                    diffs.append(f"{tname}: age_rating check constraint mismatch ({sqls!r})")

        if tname == "movie_subtitles":
            one_def_ix = [
                ix for ix in insp.get_indexes(tname)
                if ix.get("name") == "uq_movie_subtitles_one_default" and ix.get("unique")
            ]
            if not one_def_ix:
                diffs.append("movie_subtitles: missing unique partial index uq_movie_subtitles_one_default")

    return diffs


def inspect_database_state(engine: Engine) -> tuple[DatabaseState, dict[str, Any]]:
    """Inspect database schema & Alembic version state strictly without mutating."""
    expected_head, valid_revisions = get_migration_graph()
    insp = inspect(engine)
    all_tables = set(insp.get_table_names())
    business_tables = sorted(t for t in all_tables if t != "alembic_version")
    has_alembic_table, revisions = _read_alembic_revisions(engine)

    info: dict[str, Any] = {
        "expected_head": expected_head,
        "revisions": revisions,
        "business_tables": business_tables,
        "schema_drift": [],
    }

    if not all_tables:
        return DatabaseState.EMPTY, info

    if not has_alembic_table:
        pre_diffs = _check_pre_1780_baseline_shape(engine)
        if not pre_diffs:
            return DatabaseState.VALID_PRE_1780_BASELINE, info
        info["schema_drift"] = pre_diffs
        return DatabaseState.PARTIAL_OR_INCONSISTENT, info

    # alembic_version exists
    if len(revisions) != 1 or revisions[0] not in valid_revisions:
        return DatabaseState.UNKNOWN_REVISION, info

    current_rev = revisions[0]
    if current_rev == expected_head:
        drift = verify_schema_parity(engine)
        info["schema_drift"] = drift
        if drift:
            return DatabaseState.HEAD_WITH_SCHEMA_DRIFT, info
        return DatabaseState.VALID_HEAD, info

    # Valid intermediate revision: confirm core baseline tables exist
    if not PRE_1780_TABLE_NAMES.issubset(set(business_tables)):
        info["schema_drift"] = [
            f"intermediate revision {current_rev} missing core baseline tables"
        ]
        return DatabaseState.PARTIAL_OR_INCONSISTENT, info

    return DatabaseState.VALID_INTERMEDIATE_REVISION, info


def validate_explicit_database_url(database_url: str | None) -> str:
    """Validate that an explicit non-empty database URL is provided."""
    if not database_url or not database_url.strip():
        raise DatabaseBootstrapError(
            "Explicit --database-url (or DATABASE_URL with --use-env-database-url) "
            "is required. Refusing silent fallback."
        )
    url_str = database_url.strip()
    try:
        parsed = make_url(url_str)
    except Exception as exc:
        raise DatabaseBootstrapError(f"Malformed database URL: {exc}") from exc
    if parsed.get_backend_name() not in ("sqlite", "postgresql"):
        raise DatabaseBootstrapError(
            f"Unsupported database dialect: {parsed.get_backend_name()}"
        )
    return url_str


def _run_alembic_upgrade(engine: Engine, database_url: str) -> None:
    cfg = get_alembic_config(database_url=database_url)
    with engine.connect() as conn:
        cfg.attributes["connection"] = conn
        command.upgrade(cfg, "head")


def bootstrap_database(
    database_url: str,
    *,
    dry_run: bool = False,
    inspect_only: bool = False,
) -> BootstrapReport:
    """
    Execute safe Option A database initialization / migration / validation.
    Raises ``DatabaseBootstrapError`` on unsupported, partial, unknown, or
    drifted schemas without attempting silent repairs or table drops.
    """
    validated_url = validate_explicit_database_url(database_url)
    redacted = redact_database_url(validated_url)
    engine = create_engine(validated_url)

    try:
        state, info = inspect_database_state(engine)
        report = BootstrapReport(
            database_url_redacted=redacted,
            dialect=engine.dialect.name,
            initial_state=state.value,
            final_state=state.value,
            initial_revisions=list(info["revisions"]),
            final_revision=info["revisions"][0] if len(info["revisions"]) == 1 else None,
            expected_head=info["expected_head"],
            dry_run=dry_run or inspect_only,
            schema_drift=list(info["schema_drift"]),
            business_tables=list(info["business_tables"]),
        )

        if state in (
            DatabaseState.UNKNOWN_REVISION,
            DatabaseState.PARTIAL_OR_INCONSISTENT,
            DatabaseState.HEAD_WITH_SCHEMA_DRIFT,
        ):
            raise DatabaseBootstrapError(
                f"Refusing bootstrap on {redacted}: state={state.value}, "
                f"revisions={info['revisions']}, drift={info['schema_drift']}"
            )

        if inspect_only or dry_run:
            report.action_taken = "inspect_only" if inspect_only else "dry_run_planned"
            return report

        if state == DatabaseState.VALID_HEAD:
            report.action_taken = "noop_already_at_head"
            return report

        if state == DatabaseState.EMPTY:
            logger.info("Initializing pre-1780 baseline schema on %s", redacted)
            pre_md = build_pre_1780_metadata(engine.dialect.name)
            with engine.begin() as conn:
                pre_md.create_all(bind=conn)
            _run_alembic_upgrade(engine, validated_url)
            report.action_taken = "initialized_baseline_and_migrated_to_head"
        elif state in (
            DatabaseState.VALID_PRE_1780_BASELINE,
            DatabaseState.VALID_INTERMEDIATE_REVISION,
        ):
            logger.info("Upgrading existing %s database on %s to head", state.value, redacted)
            _run_alembic_upgrade(engine, validated_url)
            report.action_taken = f"migrated_{state.value.lower()}_to_head"

        post_state, post_info = inspect_database_state(engine)
        report.final_state = post_state.value
        report.final_revision = (
            post_info["revisions"][0] if len(post_info["revisions"]) == 1 else None
        )
        report.schema_drift = list(post_info["schema_drift"])
        report.business_tables = list(post_info["business_tables"])

        if post_state != DatabaseState.VALID_HEAD:
            raise DatabaseBootstrapError(
                f"Post-bootstrap verification failed on {redacted}: "
                f"state={post_state.value}, drift={post_info['schema_drift']}"
            )
        return report
    finally:
        engine.dispose()


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Safe Option A MovSug database bootstrap and schema verifier."
    )
    parser.add_argument(
        "--database-url",
        default=None,
        help="Explicit SQLAlchemy database URL (recommended; avoids implicit .env reads).",
    )
    parser.add_argument(
        "--use-env-database-url",
        action="store_true",
        help="Explicitly read DATABASE_URL from process environment / backend/.env.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Inspect state and validate safety without modifying the database.",
    )
    parser.add_argument(
        "--inspect-only",
        action="store_true",
        help="Only inspect current DB state and schema parity.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    args = _parse_args(argv)

    db_url = args.database_url
    if db_url is None and args.use_env_database_url:
        load_dotenv(_BACKEND_DIR / ".env")
        db_url = os.getenv("DATABASE_URL")

    try:
        report = bootstrap_database(
            db_url or "",
            dry_run=args.dry_run,
            inspect_only=args.inspect_only,
        )
        print(json.dumps(asdict(report), indent=2))
        return 0
    except DatabaseBootstrapError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        print(f"ERROR: Unexpected bootstrap failure: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
