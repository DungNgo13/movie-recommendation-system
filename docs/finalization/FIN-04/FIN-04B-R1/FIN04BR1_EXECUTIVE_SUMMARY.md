# MovSug — FIN-04B-R1 Executive Summary (Authentication Concurrency Hardening & QA Isolation)

- **Phase**: `FIN-04B-R1` (Remediation Addendum to `FIN-04B` under Authorization `AUTH-FIN06A-FIN04BR1-20261204`)
- **Date**: `2026-12-05`
- **Branch**: `ci/fin-06a-linux-postgres-gates`
- **Verified Remediation Commit**: `47c4ebe5f383adc76dca20a2f6266cb32fb02ae5`
- **Remote PostgreSQL 16 + Linux CI Proof**: Run [`47476838078`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47476838078) (**`5/5` jobs `success`**)
- **FIN-04B-R1 Verdict**: **`PASS`** *(All confirmed auth race defects `DEF-PG-RACE-01..04`, test isolation defect `DEF-TEST-ISOLATION-01`, and migration validator defect `DEF-PG-SCRIPT-01` fixed and verified across SQLite and live PostgreSQL 16 concurrency CI; `P0-07` multi-worker Nginx deployment testing remains open for deployment phase)*

---

## 1. Remediated Defects Summary

| Defect | Summary of Fix | Verification Proof |
| :--- | :--- | :--- |
| **`DEF-PG-RACE-04`** (Material Login Lockout / Token Binding Race) | Rewrote `record_login_success` in [auth_service.py](../../../../backend/app/services/auth_service.py) as an atomic conditional SQL `UPDATE users WHERE id=:id AND status='active' AND password_hash=:h AND token_version=:v`. Updated `login` in [auth.py](../../../../backend/app/routers/auth.py) to bind `ver` & `password_hash`, reload fresh DB status when commit fails (`rowcount != 1`), raise `403 AUTH_ACCOUNT_SUSPECT` or `401 AUTH_INVALID_CREDENTIALS`, and never emit a JWT from stale ORM state. | SQLite (`test_p004_stale_login_*` in [test_auth_security.py](../../../../backend/tests/test_auth_security.py)) + live PG 16 (`test_postgres_race04_*` in [test_postgres_integration.py](../../../../backend/tests/test_postgres_integration.py)) **PASSED** in Run `47476838078` |
| **`DEF-PG-RACE-01`** (Concurrent `create_password_change_request`) | Acquire `_lock_user_row(db, user.id)` (`SELECT ... FOR UPDATE` on PG) inside `create_password_change_request`, verify `status == 'active'`, revoke prior pending tokens, then insert new token atomically. | `4` barrier-synchronized PG sessions -> strictly **`1` active unrevoked token** (`test_postgres_race01_*` **PASSED** in Run `47476838078`) |
| **`DEF-PG-RACE-02`** (Cross-Op ABBA Lock Order & `reset_password` Locking) | Standardized canonical lock order **`users -> password_change_requests`** across `confirm_password_change` (when PostgreSQL), `reset_password`, `create_password_change_request`, `admin_unlock_user`, and `admin_force_reset_password` via `.populate_existing()` + `.with_for_update()`. Preserved SQLite conditional `UPDATE` ordering inside `confirm_password_change` to avoid SQLite `DEFERRED` read-to-write deadlocks. | Barrier-synchronized `confirm_password_change` vs `reset_password` on PG 16 -> `0` deadlocks, `sorted == [False, True]`, `token_version=1` (`test_postgres_race02_*` **PASSED** in Run `47476838078`) |
| **`DEF-PG-RACE-03`** (Non-Atomic `token_version += 1` in Admin Helpers) | Converted `admin_unlock_user` & `admin_force_reset_password` to lock user row + atomic SQL `COALESCE(token_version, 0) + 1`. | `2` concurrent PG admin operations -> exact versions `[1, 2]`, `0` lost increments (`test_postgres_race03_*` **PASSED** in Run `47476838078`) |
| **`DEF-TEST-ISOLATION-01`** | Snapshot, clear, and restore `app.dependency_overrides` inside `db_session` fixture of [test_movies.py](../../../../backend/tests/test_movies.py). | Verified both execution orders (`test_movies` <-> `test_recommendation_explanations`: `56/56` both orders) + `test_movies` -> `test_auth_security` (`61/62`, `1` local PG skip) |
| **`DEF-PG-SCRIPT-01`** | Updated [validate_migration_pg.py](../../../../backend/scripts/validate_migration_pg.py) to bootstrap `e5f3a1b2c7d8` cleanly and verify upgrade/downgrade/upgrade parity at actual `HEAD_REVISION` (`c9f1d4e8a723`) + added head-alignment unit test in [test_migration_validator.py](../../../../backend/tests/test_migration_validator.py). | Executed on live PostgreSQL 16 in Run `47476838078` -> **`RESULT: PASS (0 failed checks)`** |

---

## 2. Related Reports

- [CONCURRENCY_VERIFICATION.md](./CONCURRENCY_VERIFICATION.md)
- [fin04br1_summary.json](./fin04br1_summary.json)
- [FIN06A_EXECUTIVE_SUMMARY.md](../../FIN-06/FIN-06A/FIN06A_EXECUTIVE_SUMMARY.md)
- [FIN04B_EXECUTIVE_SUMMARY.md](../FIN-04B/FIN04B_EXECUTIVE_SUMMARY.md) *(preserved unmodified)*
