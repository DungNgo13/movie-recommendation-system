# FIN-04B-R1 Authentication Concurrency & QA Isolation Verification Details

- **Date**: `2026-12-05`
- **Commit Verified**: `47c4ebe5f383adc76dca20a2f6266cb32fb02ae5` (`ci/fin-06a-linux-postgres-gates`)
- **Live PostgreSQL 16 CI Evidence**: GitHub Actions Run [`47476838078`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47476838078)

---

## 1. Canonical PostgreSQL Lock Ordering & Conditional Login Commit Design

1. **Helper `_lock_user_row(db, user_id)`** in [auth_service.py](../../../../backend/app/services/auth_service.py):
   - Executes `db.query(User).populate_existing().filter(User.id == user_id).with_for_update()` on PostgreSQL dialects (`.populate_existing()` ensures SQLAlchemy's identity map reflects committed concurrent mutations acquired behind `FOR UPDATE`).
   - All PostgreSQL auth state mutations (`record_login_failure`, `create_password_change_request`, `confirm_password_change`, `reset_password`, `admin_unlock_user`, `admin_force_reset_password`) acquire locks in strict order **`users` -> `password_change_requests` -> `admin_audit_logs`**.
   - On SQLite, `confirm_password_change` retains leading atomic conditional `UPDATE password_change_requests` followed by conditional `UPDATE users WHERE status='active'` so file-backed SQLite concurrent barrier tests do not hit `DEFERRED` read-to-write `database is locked` errors.
2. **Atomic Conditional `record_login_success(...)`** ([auth_service.py](../../../../backend/app/services/auth_service.py), [auth.py](../../../../backend/app/routers/auth.py)):
   - Issues SQL `UPDATE users SET last_login_at=..., last_login_ip=..., failed_login_attempts=0 WHERE id=:uid AND status='active' AND password_hash=:expected_hash AND COALESCE(token_version, 0)=:expected_ver`.
   - When `rowcount != 1`, rolls back cleanly, returns `False`, and router `login()` reloads committed state: `suspect`/inactive returns `403` (`AUTH_ACCOUNT_SUSPECT`/`AUTH_ACCOUNT_INACTIVE`), password/version drift returns `401` (`AUTH_INVALID_CREDENTIALS`), and **no JWT is issued**.

---

## 2. Deterministic Concurrency & Isolation Test Evidence

| Verification Check | Environment | Outcome |
| :--- | :--- | :--- |
| `test_movies.py` -> `test_recommendation_explanations.py` (`Order 1`) | Local Windows `.venv` | **`56 passed` (`18.95s`)** |
| `test_recommendation_explanations.py` -> `test_movies.py` (`Order 2`) | Local Windows `.venv` | **`56 passed` (`4.59s`)** |
| `test_movies.py` -> `test_auth_security.py` | Local Windows `.venv` | **`61 passed, 1 skipped` (`18.22s`)** |
| Local `pytest backend/tests/ -v` | Local Windows `.venv` | **`643 passed, 16 skipped, 0 failed` (`56.83s`)** |
| `test_postgres_concurrent_failed_logins_and_suspect_lockout` (`5` barrier sessions) | Remote PG 16 (Run `47476838078`) | **PASSED** (`1` lockout transition, `attempts=5`, `403 AUTH_ACCOUNT_SUSPECT`) |
| `test_postgres_concurrent_same_token_confirmation_atomic` (`4` barrier sessions) | Remote PG 16 (Run `47476838078`) | **PASSED** (`1` `True`, `3` `False`, `token_version=1`) |
| `test_p006_concurrent_confirmations_postgresql` (`2` barrier sessions) | Remote PG 16 (Run `47476838078`) | **PASSED** (`[False, True]`, `token_version=1`) |
| `test_postgres_race04_stale_login_cannot_override_suspect_lockout` | Remote PG 16 (Run `47476838078`) | **PASSED** (`ok is False`, `attempts=5`, `403`, no JWT) |
| `test_postgres_race04_login_bound_to_verified_credential_and_version` | Remote PG 16 (Run `47476838078`) | **PASSED** (`ok is False`, `token_version=1`, `last_login_at is None`) |
| `test_postgres_race01_concurrent_password_change_requests_single_active` (`4` barrier sessions) | Remote PG 16 (Run `47476838078`) | **PASSED** (`1` active / `4` total rows) |
| `test_postgres_race02_confirm_vs_reset_and_force_reset_no_deadlock` (`2` barrier sessions) | Remote PG 16 (Run `47476838078`) | **PASSED** (`0` deadlocks, `[False, True]`, `token_version=1`) |
| `test_postgres_race03_concurrent_admin_unlock_and_force_reset_atomic_version` (`2` barrier sessions) | Remote PG 16 (Run `47476838078`) | **PASSED** (`versions == [1, 2]`, `token_version == 2`) |
| `validate_migration_pg.py` upgrade/downgrade/upgrade parity | Remote PG 16 (Run `47476838078`) | **`RESULT: PASS (0 failed checks)`** |
