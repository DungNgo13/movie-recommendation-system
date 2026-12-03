# FIN-04A Database Bootstrap & Seed Verification (`P0-02` / `P0-01`)

- **Date**: `2026-12-03`
- **Status**: `P0-01 = PASS`, `P0-02 = PARTIAL` (SQLite `PASS`, PostgreSQL DDL compile `PASS`, live PostgreSQL `BLOCKED_POSTGRES_TEST_ENVIRONMENT`)

## 1. Architecture Implemented (`P0-02` Option A)

1. **[backend/alembic/env.py](../../../../backend/alembic/env.py)**:
   - Resolves backend `.env` CWD-independently only when neither programmatic `config.attributes.get("connection")` nor an explicit `sqlalchemy.url` option is supplied.
   - Configures `fileConfig(..., disable_existing_loggers=False)` so CLI and test loggers remain intact during Alembic runs.
   - Supports programmatic connection passthrough via `config.attributes.get("connection")` in `run_migrations_online()`.
2. **[backend/scripts/init_db.py](../../../../backend/scripts/init_db.py)**:
   - Never runs `Base.metadata.create_all()` + `alembic stamp head`.
   - Reconstructs the exact pre-`1780d0eefc59` 6-table baseline (`users`, `movies`, `ratings`, `user_favorites`, `watch_history`, `admin_audit_logs`), stamps `1780d0eefc59` pre-history baseline only for truly `EMPTY` databases, and runs `alembic upgrade head` linearly through the historical migration chain (resolved dynamically via `ScriptDirectory`, current head `b8a4e2c1d905`).
   - Classifies target databases into 7 explicit states before mutating: `EMPTY`, `VALID_PRE_1780_BASELINE`, `VALID_INTERMEDIATE_REVISION`, `VALID_HEAD`, `UNKNOWN_REVISION`, `PARTIAL_OR_INCONSISTENT`, and `HEAD_WITH_SCHEMA_DRIFT`.
   - Verifies full 12-table structural parity (`verify_schema_parity`) covering table names, columns, indexes, and unique constraints against `Base.metadata`.
   - Enforces explicit URL targeting (`--database-url` or opt-in `--use-env-database-url`), password redaction in outputs/errors, `--dry-run`, and `--inspect-only`.

## 2. Historical Migration Immutability Check (`8/8` Exact Match)

Computed via PowerShell `Get-FileHash -Algorithm SHA256` before and after FIN-04A implementation (`GUARD_DIFF_COUNT=0` on `backend/alembic/versions`):

| Revision File | Preflight SHA-256 | Post-Verification SHA-256 | Match |
| :--- | :--- | :--- | :--- |
| `1780d0eefc59_initial_baseline.py` | `5b940cc6830b1ab979de5917b170257cf722fe691c76904750b5dc823664648f` | `5b940cc6830b1ab979de5917b170257cf722fe691c76904750b5dc823664648f` | Yes |
| `87079e588ea0_add_cascade_deletes_and_indexes.py` | `0afb626ba48239a9fffa6a1ac70511c3d4374180aefc22e29b7b177de28d55d3` | `0afb626ba48239a9fffa6a1ac70511c3d4374180aefc22e29b7b177de28d55d3` | Yes |
| `a1e5c7b9d3f2_add_upload_session_cleanup_tracking.py` | `275fe57cba3d91407c7a1e335677237c90a872a88a9065d83371fb3747c1bf03` | `275fe57cba3d91407c7a1e335677237c90a872a88a9065d83371fb3747c1bf03` | Yes |
| `b8a4e2c1d905_add_metadata_enrichment_staging.py` | `fa4fd3d02accc2ded2bdea16bdd1be79b4bfcb6c9d65b371c56aeb90dd94175c` | `fa4fd3d02accc2ded2bdea16bdd1be79b4bfcb6c9d65b371c56aeb90dd94175c` | Yes |
| `c3a1f7e9d042_add_source_license_fields.py` | `21f17bd79c8d2d134c088e9263320c6c225ff0bafa2a673f4153e01a89c97e69` | `21f17bd79c8d2d134c088e9263320c6c225ff0bafa2a673f4153e01a89c97e69` | Yes |
| `d4b2e8f1a053_create_movie_assets_table.py` | `daa404c8f8e0da67ddebad32d27b8e0285ccbd958ae15a39f6fd99fa4294fb1d` | `daa404c8f8e0da67ddebad32d27b8e0285ccbd958ae15a39f6fd99fa4294fb1d` | Yes |
| `e5f3a1b2c7d8_add_vietnamese_display_metadata.py` | `385976505838a6cae775e053657cb8d8d64d6fbcee873f54d39cf36c7403019c` | `385976505838a6cae775e053657cb8d8d64d6fbcee873f54d39cf36c7403019c` | Yes |
| `f7c3d9a1b2e4_add_r2_upload_sessions.py` | `242dda482011e1e34d0e518f62256676b762cbf60fb5cb0918c9a3be147282b7` | `242dda482011e1e34d0e518f62256676b762cbf60fb5cb0918c9a3be147282b7` | Yes |

## 3. Bootstrap Test Matrix ([backend/tests/test_db_bootstrap.py](../../../../backend/tests/test_db_bootstrap.py))

Verified in both project `.venv` (part of `599 passed, 1 skipped` full run) and clean isolated `.local/venv_fin04a_runtime`:

| Test Case | Outcome | Coverage Scope |
| :--- | :--- | :--- |
| `test_fresh_sqlite_bootstrap_reaches_head_with_full_parity` | `PASSED` | Fresh empty SQLite DB -> `b8a4e2c1d905` with 12-table parity |
| `test_repeated_bootstrap_invocation_is_safe_noop` | `PASSED` | Repeated `init_db` call is a safe no-op |
| `test_valid_pre_1780_baseline_upgrades_to_head_and_preserves_data` | `PASSED` | Existing pre-1780 6-table DB upgrades cleanly without data loss |
| `test_valid_intermediate_revision_upgrades_and_preserves_data` | `PASSED` | Mid-chain Alembic DB upgrades cleanly preserving existing rows |
| `test_unknown_revision_rejected_without_mutation` | `PASSED` | Fail-closed rejection when `alembic_version` is unknown |
| `test_partial_or_inconsistent_schema_rejected_without_auto_repair` | `PASSED` | Rejects missing business tables without silent mutation |
| `test_same_table_count_missing_columns_still_rejected` | `PASSED` | Rejects column-level drift even when table count matches |
| `test_head_with_schema_drift_rejected` | `PASSED` | Rejects drifted DB stamped at `head` |
| `test_dry_run_and_inspect_only_do_not_mutate_empty_db` | `PASSED` | `--dry-run` and `--inspect-only` leave empty DB untouched |
| `test_missing_or_unsafe_configuration_and_password_redaction` | `PASSED` | Missing URL rejection + secret/password redaction check |
| `test_postgresql_pre_1780_ddl_compiles_cleanly` | `PASSED` | Pre-1780 SQLAlchemy DDL compilation with `postgresql.dialect()` |
| `test_fresh_isolated_postgresql_bootstrap` | `SKIPPED` | Skipped: `BLOCKED_POSTGRES_TEST_ENVIRONMENT` (no local PostgreSQL/Docker/WSL) |

## 4. Seed Repair Verification (`P0-01` — [backend/app/seed.py](../../../../backend/app/seed.py) & [backend/tests/test_seed.py](../../../../backend/tests/test_seed.py))

- Fixed invalid model keyword arguments (`poster_url`/`backdrop_url` -> `poster_path`/`backdrop_path`) across all 12 curated records and fixed indentation formatting on record `Spirited Away`.
- Added idempotent summary return (`{"inserted": ..., "skipped": ...}`), rollback + exception re-raise on failure, `--database-url` CLI flag, and nonzero exit status (`sys.exit(1)`) on failure.

| Test Case | Outcome |
| :--- | :--- |
| `test_first_seed_inserts_all_12_movies_with_poster_and_backdrop_paths` | `PASSED` |
| `test_second_seed_is_idempotent_without_duplicates` | `PASSED` |
| `test_seed_preserves_unrelated_movies_and_does_not_overwrite_existing` | `PASSED` |
| `test_seed_rollback_and_error_propagation_on_forced_failure` | `PASSED` |
| `test_seed_cli_isolated_execution_and_failure_exit_code` | `PASSED` |
