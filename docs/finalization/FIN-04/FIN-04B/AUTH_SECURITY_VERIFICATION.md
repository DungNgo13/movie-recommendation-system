# FIN-04B Authentication & Security Verification Matrix (`P0-04` – `P0-07`)

- **Date**: `2026-12-04`
- **Observed Head Commit**: `24092f02059e485cc0e76b36ac1ecb5252c94131`
- **Migration Head**: `c9f1d4e8a723` (forward-only revision on `b8a4e2c1d905`; `8/8` historical revisions byte-for-byte unchanged)

---

## 1. Security Policy & Architecture Decisions

### 1.1 Account State & Suspect Enforcement (`P0-04`)
- **Counter & Lockout Policy**: Implemented atomic SQL increment (`COALESCE(failed_login_attempts, 0) + 1`) followed by atomic conditional status transition (`WHERE email = :email AND status = 'active' AND failed_login_attempts >= 5`) in [auth_service.py](../../../../backend/app/services/auth_service.py).
- **Uniform Enforcement**: [enforce_active_account](../../../../backend/app/routers/auth.py) rejects `status == "suspect"` (`HTTP 403`, `code = "auth_account_suspect"`) and any other non-active state (`HTTP 403`, `code = "auth_account_inactive"`) across `/login` (even when password is valid), `get_current_user` (all protected user & admin routes), and `/refresh`.
- **Non-Enumeration**: Failed password attempts on active or suspect accounts return `HTTP 401 auth_invalid_credentials` (no disclosure prior to verified credentials); `/forgot-password` applies rate limits before DB query and always returns generic `HTTP 200` when within rate budget.
- **Recovery & Audit**: Recovery works strictly via verified `/forgot-password` -> `/reset-password` or admin-only `POST /api/v1/admin/users/{user_id}/unlock` / `force-reset-password` ([admin_users.py](../../../../backend/app/routers/admin_users.py)), restoring `status = "active"`, resetting `failed_login_attempts = 0`, incrementing `token_version`, revoking pending `password_change_requests`, and recording `AdminAuditLog` without secrets. Last-admin demotion protection remains enforced.

### 1.2 JWT Purpose Separation & Legacy Token Transition (`P0-05`)
- **Explicit Token Purpose**:
  - `create_access_token` ([security.py](../../../../backend/app/core/security.py)) always sets `purpose = "access"`, `ver = user.token_version`, `iat`, `exp`.
  - `create_short_lived_token` requires a non-access `purpose` (`change_password`) and raises `ValueError` if any secret-bearing keys (`password`, `new_password`, `new_hash`, `password_hash`) are supplied.
- **Token Consumer Enforcement**:
  - `get_current_user` (governing `/me`, `/refresh`, all protected user endpoints, and `get_current_admin_user`) decodes via `decode_jwt_raw` and strictly enforces `purpose == "access"`, non-empty `sub` + numeric `iat`, active account status, and integer `ver == user.token_version`.
  - `/change-password-confirm` rejects tokens without `purpose == "change_password"`.
- **Legacy-Token Transition Strategy**: Tokens lacking `purpose` (pre-FIN-04B) or lacking valid `ver` are explicitly **rejected** (`HTTP 401`, `auth_invalid_token_purpose` / `auth_session_revoked`), forcing a clean re-login rather than allowing bypass via legacy claimless tokens. Frontend `refreshToken()` and `fetchCurrentUser()` clear stale localStorage tokens immediately on `401`/`403` and emit `auth:session-invalidated` ([authService.ts](../../../../frontend/src/services/authService.ts)).

### 1.3 Atomic Single-Use Password-Change Confirmation (`P0-06`)
- **Server-Side Table & Nonce Design**: Replaced JWT-embedded bcrypt hashes with [password_change_request.py](../../../../backend/app/models/password_change_request.py) storing `token_hash` (SHA-256 hex of 256-bit `secrets.token_hex(32)`) and server-side `new_password_hash`, referencing `users.id` (`ON DELETE CASCADE`).
- **Transaction & Concurrency Safety**: `confirm_password_change` starts the transaction directly with:
  `UPDATE password_change_requests SET consumed_at = :now WHERE token_hash = :nonce_hash AND user_id = :uid AND consumed_at IS NULL AND revoked_at IS NULL AND expires_at > :now`
  before updating `users` (`password_hash`, `last_password_change`, `token_version += 1`, clearing reset tokens) and writing `AdminAuditLog`. Starting directly with `UPDATE` avoids SQLite read-to-write lock upgrade deadlocks and serializes concurrent writers cleanly; rollback occurs atomically if any step fails.
- **Same-Second Session Revocation**: Monotonic `users.token_version` eliminates `int(iat)` second-granularity race conditions when password change and re-login happen inside the same UTC second.

### 1.4 Configurable Auth Rate Limiting & Trusted Proxies (`P0-07`)
- **Process Limiter Config** ([rate_limit.py](../../../../backend/app/core/rate_limit.py)):

| Rule Bucket | Scope Key | Default Limit | Window | Env Override Keys |
| :--- | :--- | :--- | :--- | :--- |
| `login_ip` | Extracted client IP | `10` | `60s` | `RATE_LIMIT_LOGIN_MAX`, `RATE_LIMIT_LOGIN_WINDOW` |
| `register_ip` | Extracted client IP | `5` | `600s` | `RATE_LIMIT_REGISTER_MAX`, `RATE_LIMIT_REGISTER_WINDOW` |
| `forgot_password_ip` | Extracted client IP | `5` | `600s` | `RATE_LIMIT_FORGOT_IP_MAX`, `RATE_LIMIT_FORGOT_IP_WINDOW` |
| `forgot_password_account` | 24-char SHA-256 prefix of lowercased email | `3` | `900s` | `RATE_LIMIT_FORGOT_ACCOUNT_MAX`, `RATE_LIMIT_FORGOT_ACCOUNT_WINDOW` |
| `reset_password_ip` | Extracted client IP | `5` | `600s` | `RATE_LIMIT_RESET_MAX`, `RATE_LIMIT_RESET_WINDOW` |
| `change_password_request_user` | Authenticated `user.id` | `5` | `600s` | `RATE_LIMIT_CHANGE_PWD_REQ_MAX`, `RATE_LIMIT_CHANGE_PWD_REQ_WINDOW` |
| `change_password_confirm_ip` | Extracted client IP | `10` | `600s` | `RATE_LIMIT_CHANGE_PWD_CONFIRM_MAX`, `RATE_LIMIT_CHANGE_PWD_CONFIRM_WINDOW` |

- **Proxy Trust & Limitations**: Proxy headers are honored ONLY when `request.client.host` matches `TRUSTED_PROXIES` (default `127.0.0.1,::1`). `X-Forwarded-For` is walked right-to-left skipping trusted and internal RFC-1918/loopback/link-local/ULA hops. Because `SlidingWindowRateLimiter` is in-process (`max_keys = 10,000`), it does **not** enforce global limits across multiple Uvicorn workers — multi-worker production relies on Nginx `limit_req_zone` (FIN-06).

---

## 2. Database Migration Integrity & New Revision

| Revision File | Classification | SHA-256 | Status |
| :--- | :--- | :--- | :--- |
| `1780d0eefc59_initial_baseline.py` | Historical (`#1`) | `5b940cc6830b1ab979de5917b170257cf722fe691c76904750b5dc823664648f` | Unchanged |
| `87079e588ea0_add_cascade_deletes_and_indexes.py` | Historical (`#2`) | `0afb626ba48239a9fffa6a1ac70511c3d4374180aefc22e29b7b177de28d55d3` | Unchanged |
| `a1e5c7b9d3f2_add_upload_session_cleanup_tracking.py` | Historical (`#3`) | `275fe57cba3d91407c7a1e335677237c90a872a88a9065d83371fb3747c1bf03` | Unchanged |
| `b8a4e2c1d905_add_metadata_enrichment_staging.py` | Historical (`#4`, prev HEAD) | `fa4fd3d02accc2ded2bdea16bdd1be79b4bfcb6c9d65b371c56aeb90dd94175c` | Unchanged |
| `c3a1f7e9d042_add_source_license_fields.py` | Historical (`#5`) | `21f17bd79c8d2d134c088e9263320c6c225ff0bafa2a673f4153e01a89c97e69` | Unchanged |
| `c9f1d4e8a723_add_auth_security_controls.py` | **New Forward Revision** (`HEAD`) | `8fbf50b849b516dfbc44789e4502b792db7b9d520155d55c20dc9c08f79338ef` | Verified (`13` tables, `0` drift) |
| `d4b2e8f1a053_create_movie_assets_table.py` | Historical (`#6`) | `daa404c8f8e0da67ddebad32d27b8e0285ccbd958ae15a39f6fd99fa4294fb1d` | Unchanged |
| `e5f3a1b2c7d8_add_vietnamese_display_metadata.py` | Historical (`#7`) | `385976505838a6cae775e053657cb8d8d64d6fbcee873f54d39cf36c7403019c` | Unchanged |
| `f7c3d9a1b2e4_add_r2_upload_sessions.py` | Historical (`#8`) | `242dda482011e1e34d0e518f62256676b762cbf60fb5cb0918c9a3be147282b7` | Unchanged |

---

## 3. Security Traceability Matrix

| Defect ID | Acceptance Criterion | Verified Test Cases | Local Result | PostgreSQL / Deploy Status |
| :--- | :--- | :--- | :--- | :--- |
| `DEF-04 / SEC-01` (`P0-04`) | Active login, 4 failures stay active, 5th locks `suspect`, correct password/JWT/refresh blocked, reset/admin recovery, RBAC/last-admin, audit logs, 5-thread concurrent failure counter | [test_auth_security.py](../../../../backend/tests/test_auth_security.py) (`test_p004_*` x5) + [AuthSecurityFlows.test.tsx](../../../../frontend/src/pages/AuthSecurityFlows.test.tsx) | **PASS** (SQLite + FE) | `BLOCKED_POSTGRES_TEST_ENVIRONMENT` |
| `DEF-05 / SEC-03` (`P0-05`) | Strict `purpose`, cross-purpose rejection (`/me`, `/favorites/me/ids`, `/admin/users`, `/refresh`, `/change-password-confirm`), missing-purpose/tamper/expiry/sub/role, no password/hash in JWT, session cleanup on 401/403 | [test_auth_security.py](../../../../backend/tests/test_auth_security.py) (`test_p005_*` x2) + [authService.test.ts](../../../../frontend/src/services/authService.test.ts) | **PASS** | `BLOCKED_POSTGRES_TEST_ENVIRONMENT` |
| `DEF-05 / SEC-03` (`P0-06`) | Single-use confirmation, replay/wrong-user/tamper/superseded failure, 2-session `threading.Barrier` race (`[False, True]`), DB failure rollback, same-second revocation, forward schema `b8a4 -> c9f1` | [test_auth_security.py](../../../../backend/tests/test_auth_security.py) (`test_p006_*` x3 SQLite pass, x1 PG skip) + [test_db_bootstrap.py](../../../../backend/tests/test_db_bootstrap.py) + [test_user_profile.py](../../../../backend/tests/test_user_profile.py) | **PASS** (`3/3` SQLite + `13/13` FE/BE confirm) | **`test_p006_concurrent_confirmations_postgresql` SKIPPED (`BLOCKED_POSTGRES_TEST_ENVIRONMENT`)** |
| `DEF-06 / SEC-02` (`P0-07`) | Configurable thresholds, `429` + `Retry-After` + `auth_rate_limited`, window reset & cleanup, IP/endpoint isolation, per-account forgot-pwd without enumeration, untrusted XFF spoof block, right-to-left trusted XFF, 12-thread limiter cap | [test_auth_rate_limit.py](../../../../backend/tests/test_auth_rate_limit.py) (`8/8` pass) + [authService.test.ts](../../../../frontend/src/services/authService.test.ts) + [AuthSecurityFlows.test.tsx](../../../../frontend/src/pages/AuthSecurityFlows.test.tsx) | **PASS** | Single-process verified locally; multi-worker Nginx strategy deferred to FIN-06A |

---

## 4. Documented Updates to Existing Tests (Approved Policy Alignment)

1. **[backend/tests/test_auth.py](../../../../backend/tests/test_auth.py)** (`test_login_records_forwarded_ip`, `test_login_records_real_ip`): Previously assumed proxy headers from unconfigured peers (`testclient`) were trusted unconditionally. Updated only those two tests to configure `TRUSTED_PROXIES="127.0.0.1,::1,testclient"`, explicitly testing trusted proxy forwarding while [test_auth_rate_limit.py](../../../../backend/tests/test_auth_rate_limit.py) verifies untrusted header rejection.
2. **[backend/tests/test_user_profile.py](../../../../backend/tests/test_user_profile.py)** (`TestChangePasswordRequest`, `TestChangePasswordConfirm`): Previously passed JWT-embedded `new_hash` with mocked DB. Updated to use isolated SQLite sessions backing the real `PasswordChangeRequest` table without weakening any assertions.
