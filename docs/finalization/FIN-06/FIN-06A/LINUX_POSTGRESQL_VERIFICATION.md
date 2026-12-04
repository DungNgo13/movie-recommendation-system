# FIN-06A Linux Dependency Reproducibility, PostgreSQL Coverage & Deployment Boundary Analysis

- **Date**: `2026-12-04`
- **Reference Commit**: `b71b8bec27f323aae1f69ac5e65cf0fe4c56d0e2` (`main`) -> branch `ci/fin-06a-linux-postgres-gates`
- **TEC Run ID**: `tec-20261204-051357-b71b8be`

---

## 1. Python & Node.js Version Selection (Provisional Linux Justification)

- **Why Python `3.14.3` is NOT assumed for the Ubuntu VPS**:
  - [README.md](../../../../README.md) specifies `Python 3.10+` and [docs/deployment.md](../../../deployment.md) notes `target Ubuntu VPS Python 3.12+`, without locking an exact Ubuntu release version.
  - Direct inspection of `Requires-Python` metadata on the pinned packages in [requirements.txt](../../../../backend/requirements.txt) proves **`numpy==2.5.1` (`Requires-Python >=3.12`)** and **`scipy==1.18.0` (`Requires-Python >=3.12`)** cannot install on Python `3.10` or `3.11`, while all other runtime/dev/research packages support `>=3.10` or `>=3.12`.
- **Selected CI Versions**:
  - **Python `3.12` (Provisional Ubuntu LTS VPS Baseline)**: Earliest Python release compatible with every pinned version in `requirements.txt`, `requirements-dev.txt`, and `requirements-research.txt`. Used in Job A (`3.12`), Job B (`postgres-integration`), Job D (`tec-verification`), and the `requirements-research.txt` compatibility check.
  - **Python `3.14` (Development Parity)**: Matches the Windows developer environment (`Python 3.14.3`) in Job A's dual-version matrix (`["3.12", "3.14"]`).
  - **Node.js `24`**: Matches local `v24.14.0` and satisfies `frontend/package-lock.json` engine constraints (`vitest 4.1.1`: `^20 || ^22 || >=24`, `jsdom 29.0.1`, `vite 8.1.4`).
- **Transitive Dependency & Linux Repeatability Assessment**:
  - Local Windows `.venv` contains `75` resolved distributions (`pip check` clean: `No broken requirements found`), cleanly separated into `requirements.txt` (`16` core pins, including `psycopg2-binary==2.9.12`), `requirements-dev.txt` (`2` dev pins), and `requirements-research.txt` (`6` offline research pins — none imported during unit tests).
  - Exact transitive dependency freezing differs by platform wheel tags (`pywin32` excluded, `colorama` unused on Linux). Therefore, instead of blindly copying Windows `pip freeze`, CI Jobs A & B create clean Linux `.venv`s, run `pip check`, export Linux `pip freeze` manifests as downloadable CI artifacts (`pip-freeze-py3.12.txt`, `pip-freeze-py3.14.txt`, `pip-freeze-research-py3.12.txt`), and treat Linux `pip-freeze` artifacts as the source for any future `--constraint` lock if drift ever appears.

---

## 2. PostgreSQL Integration & Concurrency Test Matrix (`13` `-k "postgres"` Gate Tests)

Designed in [test_postgres_integration.py](../../../../backend/tests/test_postgres_integration.py), [test_db_bootstrap.py](../../../../backend/tests/test_db_bootstrap.py), and [test_auth_security.py](../../../../backend/tests/test_auth_security.py). All `11` live PostgreSQL tests require explicit `TEST_POSTGRES_URL` / `MOVSUG_TEST_POSTGRES_URL` with `"test"` in DB name, refuse `DATABASE_URL` fallback or equality, and **fail hard if unset when `REQUIRE_POSTGRES_TESTS=1`** (locally verified: `11 failed, GATE_EXIT=1`):

| Test Case | Category | What It Verifies Against Real PostgreSQL 16 (`postgres:16-alpine`) | Local Status (No PG Host) |
| :--- | :--- | :--- | :--- |
| `test_postgres_guard_never_falls_back_to_database_url` | Offline Guard | Unset PG URL with prod `DATABASE_URL` set never touches `DATABASE_URL` | **PASS** (offline) |
| `test_postgres_guard_fails_instead_of_skipping_when_required` | Offline Guard | `REQUIRE_POSTGRES_TESTS=1` + unset URL triggers `pytest.fail` | **PASS** (offline) |
| `test_postgres_guard_rejects_matching_database_url` | Offline Guard | Rejects test URL equal to `DATABASE_URL` | **PASS** (offline) |
| `test_postgres_guard_rejects_non_test_db_or_non_postgres` | Offline Guard | Rejects non-`test` DB names and non-`postgresql` schemes | **PASS** (offline) |
| `test_postgres_fresh_bootstrap_schema_parity_and_constraints` | PG Bootstrap & Schema | Empty DB -> `head` (`c9f1d4e8a723`), `13` tables, `verify_schema_parity == []`, `ON DELETE` FKs, unique constraints, composite indexes, `ck_rating_range` `IntegrityError`, server defaults (`token_version=0`, `source_storage='local'`) | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_fresh_isolated_postgresql_bootstrap` | PG Bootstrap | End-to-end [init_db.py](../../../../backend/scripts/init_db.py) empty DB -> `VALID_HEAD` (`c9f1d4e8a723`) | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_postgres_pre_1780_baseline_upgrade_preserves_data` | PG Migration | `pre-1780` schema + seeded user/movie -> `head`, data preserved, `0` drift | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_postgres_intermediate_and_b8a4_upgrades_preserve_data` | PG Migration | `c3a1f7e9d042 -> head` & `b8a4e2c1d905 -> c9f1d4e8a723` (`token_version=0`, data preserved) | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_postgres_head_noop_and_invalid_states_rejected` | PG Failure Safety | `noop_already_at_head`, `HEAD_WITH_SCHEMA_DRIFT`, `UNKNOWN_REVISION`, `PARTIAL_OR_INCONSISTENT` fail closed without DB mutation | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_postgres_p008_fk_404_and_guest_merge` | PG `P0-08` FK & Merge | `MovieNotFoundError` (`404`) + tolerant `merge_guest_favorites` & `merge_guest_history` under real PG FK constraints | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_postgres_concurrent_failed_logins_and_suspect_lockout` | PG Concurrency (`P0-04`) | `5` PG sessions + `threading.Barrier(5)` -> strictly `1` transition to `suspect`, `attempts=5`, pending confirmation revoked, audit log created, existing JWT -> `403` | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_postgres_concurrent_same_token_confirmation_atomic` | PG Concurrency (`P0-06`) | `4` PG sessions + `threading.Barrier(4)` on same confirmation nonce -> strictly `1` `True`, `3` `False`, `token_version=1`, `consumed_at` set | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_p006_concurrent_confirmations_postgresql` | PG Concurrency (`P0-06`) | `2` PG sessions + `threading.Barrier(2)` atomic confirmation replacement for previous stub | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_postgres_password_change_transaction_rollback` | PG Atomicity (`P0-06`) | Commit exception leaves old password, `token_version=0`, `consumed_at IS NULL` | `SKIPPED` (`PENDING_REMOTE_CI`) |
| `test_postgres_unlock_reset_and_cross_op_revocation` | PG Recovery & Revocation | `reset_password`, `admin_unlock_user`, `admin_force_reset_password` unlock `suspect`, bump `token_version`, revoke pending confirmation tokens & old JWT (`401`) | `SKIPPED` (`PENDING_REMOTE_CI`) |

---

## 3. Discovered Defects & Cross-Operation Concurrency Audit Findings (`auth_service.py` / Scripts)

Per FIN-06A instructions, material defects found during audit are reproduced and documented cleanly without silently expanding scope into an unauthorized security refactor:

1. **`DEF-PG-RACE-04` (Material — Reproduced)**: `record_login_success` in [auth_service.py](../../../../backend/app/services/auth_service.py#L112-L124) validates `if user.status != "active"` only against the Python ORM snapshot fetched before concurrent updates.
   - **Observed reproduction output**: `RACE2_AFTER_5TH_FAIL locked=True status=suspect attempts=5` -> stale session calls `record_login_success` -> `RACE2_AFTER_STALE_SUCCESS status=suspect attempts=0` (and [auth.py](../../../../backend/app/routers/auth.py#L203-L212) issues an access JWT with stale `ver=0`).
   - **Recommended future remediation (requires owner authorization)**: Replace `record_login_success` ORM assignment with atomic conditional `UPDATE users SET failed_login_attempts=0, last_login_at=:now, last_login_ip=:ip WHERE id=:uid AND status='active'` returning `rowcount == 1`.
2. **`DEF-PG-RACE-01` (Moderate — Partially Mitigated, Observed in Memory)**: Concurrent `create_password_change_request` calls under PostgreSQL `READ COMMITTED` can both execute `revoke_pending_password_change_requests` before committing, briefly leaving `2` unrevoked active rows (`RACE1_SIMULTANEOUS_ACTIVE_COUNT=2 c1=True c2=False`). Consuming one revokes the other (`c2=False`), so replay stays blocked sequentially, though adding a PostgreSQL partial unique index (`WHERE consumed_at IS NULL AND revoked_at IS NULL`) later would close the window completely.
3. **`DEF-PG-RACE-02` / `DEF-PG-RACE-03` (Audit Observation — Row Lock Ordering)**: `confirm_password_change`, `reset_password`, and `admin_force_reset_password` issue separate `UPDATE` statements without `SELECT ... FOR UPDATE` on the `users` row before reading `token_version`/`password_hash`; serializing on the `users` row or guarding `WHERE status='active'` during `reset`/`confirm` is recommended as a follow-up hardening item.
4. **`DEF-PG-SCRIPT-01` (Pre-Existing Helper Bug)**: [validate_migration_pg.py](../../../../backend/scripts/validate_migration_pg.py#L38-L98) upgrades to `HEAD_REVISION` (`c9f1d4e8a723`) while `_verify_upgraded` asserts `version == TARGET_REVISION` (`a1e5c7b9d3f2`). CI Job B uses `init_db.py` + `test_postgres_integration.py` directly instead.
5. **`DEF-CI-DOTENV-01` (Resolved in FIN-06A)**: [test_tmdb_dotenv_loading.py](../../../../backend/tests/test_tmdb_dotenv_loading.py) `TestMainDotenvPath.test_env_file_exists` previously failed if gitignored `backend/.env` did not exist on clean CI runners; updated to validate resolved `backend/` parent path and tracked `.env.example`.

---

## 4. Future Production Reverse Proxy & Worker Deployment Boundary Note (No CD Implemented)

For the later **authorized deployment phase** on Ubuntu + Nginx + Uvicorn (extending [docs/deployment.md](../../../deployment.md)):
1. **Trusted Forwarding Headers**: Configure `TRUSTED_PROXIES=127.0.0.1,::1` so [rate_limit.py](../../../../backend/app/core/rate_limit.py) reads the rightmost non-proxy hop of `X-Forwarded-For` / `X-Real-IP` only when connections arrive from local Nginx.
2. **Uvicorn Network Exposure**: Keep Uvicorn bound strictly to `127.0.0.1:8000` (never `0.0.0.0:8000` publicly) and configure Uvicorn `--proxy-headers --forwarded-allow-ips="127.0.0.1"` so spoofed headers from untrusted clients are stripped/ignored.
3. **Single-Worker vs. Multi-Worker Policy**:
   - `SlidingWindowRateLimiter` stores bounded rate-limit buckets **in process memory** (`1` Uvicorn worker).
   - If multi-worker Uvicorn (`--workers > 1`) is enabled later without Redis, per-IP and **account-level** limits (`forgot_password_account`, `login_ip`, etc.) dilute linearly (`1/N` per worker).
4. **Nginx Auth Rate Limiting**: Terminate public burst protection at Nginx (`limit_req_zone $binary_remote_addr zone=auth_limit:10m rate=10r/m;` on `/api/v1/auth/login`, `/register`, `/forgot-password`, `/reset-password`) while noting Nginx `$binary_remote_addr` still cannot enforce **account-level email hash limits** across multiple app workers unless shared state (e.g., Redis) is later approved.
5. **Remaining Gate**: `P0-07` deployment verification remains incomplete until the live reverse proxy + Uvicorn worker configuration is tested end-to-end in staging/production.
