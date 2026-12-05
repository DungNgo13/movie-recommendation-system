# FIN-06A Linux Dependency Reproducibility, PostgreSQL Verification & Deployment Boundary Report

- **Date**: `2026-12-05`
- **Final Tested Code Commit**: `47c4ebe5f383adc76dca20a2f6266cb32fb02ae5` (`ci/fin-06a-linux-postgres-gates`)
- **Verified Remote CI Run**: [`47476838078`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47476838078) (`conclusion=success`)
- **Remote TEC Run ID**: `tec-20261205-040803-47c4ebe`

---

## 1. Linux Clean Dependency Installation Results (Verified on `ubuntu-latest`)

- **Why Python `3.12` Was Selected (Provisional Ubuntu LTS Target)**:
  - `numpy==2.5.1` (`Requires-Python >=3.12`) and `scipy==1.18.0` (`Requires-Python >=3.12`) prohibit Python `3.10`/`3.11`; `3.12` is the earliest compatible Python version, while `3.14` matches local Windows dev. Exact VPS Python version remains provisional until VPS inspection.
- **Observed Remote CI Package Results (Run `47476838078`)**:
  - **`Backend Linux (3.12)`** (`Python 3.12.16`): clean `backend/.venv` + [requirements-dev.txt](../../../../backend/requirements-dev.txt) -> `pip check` exit `0`, **`61`** installed distributions (`pip-freeze-py3.12.txt`); clean `/tmp/movsug-research-venv` + [requirements-research.txt](../../../../backend/requirements-research.txt) -> `pip check` exit `0`, **`67`** installed distributions (`pip-freeze-research-py3.12.txt`).
  - **`Backend Linux (3.14)`**: clean `backend/.venv` -> `pip check` exit `0`, **`61`** installed distributions (`pip-freeze-py3.14.txt`).
  - **PostgreSQL 16 Job (`Python 3.12`)**: `pip check` exit `0`, **`61`** installed distributions (`pip-freeze-postgres-py3.12.txt`).
  - Windows-only packages (`pywin32` / console helpers) are absent from Linux `pip freeze` artifacts while core runtime/dev/research pins install identically across Linux `3.12` and `3.14`.

---

## 2. Live PostgreSQL 16 Bootstrap, Migration & Constraint Results (Run `47476838078`)

1. **`init_db.py` Fresh Empty Bootstrap (`pg-init-db-report.json`)**:
   - `dialect: "postgresql"`, `initial_state: "EMPTY"`, `action_taken: "initialized_baseline_and_migrated_to_head"`, `final_state: "VALID_HEAD"`, `final_revision: "c9f1d4e8a723"`, `schema_drift: []`, **`13` business tables**.
2. **`validate_migration_pg.py` Cycle Validation (`pg-validate-migration.log`, fixed via `DEF-PG-SCRIPT-01`)**:
   - Bootstrapped authentic `e5f3a1b2c7d8` state, seeded movie + user, executed `upgrade#1 -> head (c9f1d4e8a723)` -> `downgrade (e5f3a1b2c7d8)` -> `upgrade#2 -> head (c9f1d4e8a723)` -> **`RESULT: PASS (0 failed checks)`** across full schema parity, `ON DELETE CASCADE`/`SET NULL`, `UNIQUE(object_key)`, indexes, `password_change_requests`, `token_version=0`, and data preservation.
3. **`-k "postgres"` Mandatory Test Suite (`postgres-junit.xml`: `21 passed, 0 failed, 0 errors, 0 skipped`)**:
   - All `4` offline guard tests + `test_postgresql_pre_1780_ddl_compiles_cleanly` (`5`) passed.
   - All **`16` live PostgreSQL integration & concurrency tests** passed with zero skips under `REQUIRE_POSTGRES_TESTS=1` and unrelated `DATABASE_URL=sqlite:///./ci_unrelated_unit.db`:
     - `test_fresh_isolated_postgresql_bootstrap`: **PASSED**
     - `test_postgres_fresh_bootstrap_schema_parity_and_constraints`: **PASSED**
     - `test_postgres_pre_1780_baseline_upgrade_preserves_data`: **PASSED**
     - `test_postgres_intermediate_and_b8a4_upgrades_preserve_data`: **PASSED**
     - `test_postgres_head_noop_and_invalid_states_rejected`: **PASSED**
     - `test_postgres_p008_fk_404_and_guest_merge`: **PASSED**
     - `test_postgres_concurrent_failed_logins_and_suspect_lockout`: **PASSED**
     - `test_postgres_concurrent_same_token_confirmation_atomic`: **PASSED**
     - `test_p006_concurrent_confirmations_postgresql`: **PASSED**
     - `test_postgres_password_change_transaction_rollback`: **PASSED**
     - `test_postgres_unlock_reset_and_cross_op_revocation`: **PASSED**
     - `test_postgres_race04_stale_login_cannot_override_suspect_lockout`: **PASSED**
     - `test_postgres_race04_login_bound_to_verified_credential_and_version`: **PASSED**
     - `test_postgres_race01_concurrent_password_change_requests_single_active`: **PASSED**
     - `test_postgres_race02_confirm_vs_reset_and_force_reset_no_deadlock`: **PASSED**
     - `test_postgres_race03_concurrent_admin_unlock_and_force_reset_atomic_version`: **PASSED**

---

## 3. Defects Discovered & Remediated (`FIN-06A` / `FIN-04B-R1`)

| Defect ID | Root Cause | Remediation Applied | Status |
| :--- | :--- | :--- | :--- |
| **`DEF-PG-RACE-04`** | `record_login_success` checked ORM `user.status != 'active'` instead of SQL predicate, letting concurrent login reset `failed_login_attempts=0` on a locked `suspect` user and emit a JWT | Replaced with atomic conditional `UPDATE users ... WHERE id=:id AND status='active' AND password_hash=:h AND token_version=:v`; router aborts & enforces fresh DB status (`403`/`401`) without emitting JWT | **FIXED & VERIFIED (SQLite + PG 16 CI)** |
| **`DEF-PG-RACE-01`** | Concurrent `create_password_change_request` calls could both run revoke before insert, leaving `>1` active unrevoked tokens | Locked `users` row first via `_lock_user_row(db, user.id)` (`FOR UPDATE` on PG) before revoking & inserting | **FIXED & VERIFIED (`4` concurrent PG sessions -> `1` active)** |
| **`DEF-PG-RACE-02`** | `confirm_password_change` vs `reset_password` / `admin_force_reset_password` risked ABBA lock ordering across `password_change_requests` and `users` | Standardized canonical lock order **`users -> password_change_requests`** on PostgreSQL via `_lock_user_row` while preserving SQLite conditional `UPDATE` order | **FIXED & VERIFIED (PG barrier race -> `0` deadlocks, `1` winner)** |
| **`DEF-PG-RACE-03`** | `admin_unlock_user` & `admin_force_reset_password` incremented `user.token_version` in Python memory | Locked user row + atomic SQL `COALESCE(token_version, 0) + 1` | **FIXED & VERIFIED (`2` concurrent PG admin calls -> `versions=[1,2]`)** |
| **`DEF-TEST-ISOLATION-01`** | `test_movies.py` `db_session` left `get_current_admin_user` override in global `app.dependency_overrides` | Snapshot, clear & restore `app.dependency_overrides` in `test_movies.py` teardown (`56/56` both orders) | **FIXED & VERIFIED** |
| **`DEF-PG-SCRIPT-01`** | `validate_migration_pg.py` upgraded to `head` (`c9f1d4e8a723`) then asserted `TARGET_REVISION` (`a1e5c7b9d3f2`) | Aligned bootstrap (`init_db` + `e5f3a1b2c7d8`), upgrade->downgrade->upgrade assertions with `HEAD_REVISION` (`c9f1d4e8a723`) & schema parity | **FIXED & VERIFIED (CI PG 16 `0` failures)** |
| **`DEF-CI-DOTENV-01`** | `test_tmdb_dotenv_loading.py` required untracked `backend/.env` file | Verified resolved `backend/` parent + tracked `.env.example` | **FIXED & VERIFIED** |
| **CI R2 Config Fixture** | `test_movie_source_status.py` `r2` fixture stubbed boto3 without dummy `R2_*` env vars | Set dummy `R2_*` env vars via `monkeypatch.setenv` inside `r2` fixture | **FIXED & VERIFIED (BE Linux 3.12/3.14 & TEC)** |

---

## 4. Future Production Reverse Proxy & Multi-Worker Boundary (`P0-07`, Deferred)

1. Bind Uvicorn to `127.0.0.1:8000` behind Nginx; configure `TRUSTED_PROXIES=127.0.0.1,::1` and Uvicorn `--proxy-headers --forwarded-allow-ips="127.0.0.1"`.
2. Enforce Nginx `limit_req_zone $binary_remote_addr zone=auth_limit:10m rate=10r/m;` on public auth endpoints.
3. Because `SlidingWindowRateLimiter` uses in-process memory, running `>1` Uvicorn workers without a shared store dilutes per-account rate limits; keep `1` worker or introduce Redis in a future authorized deployment phase.
4. Production VPS configuration and live proxy testing remain **unverified** outside FIN-06A.
