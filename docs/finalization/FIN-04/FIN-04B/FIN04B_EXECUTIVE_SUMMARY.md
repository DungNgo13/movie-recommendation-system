# MovSug — FIN-04B Executive Summary (Auth, Authorization & Security Stabilization)

- **Phase**: `FIN-04B` (`P0-04`, `P0-05`, `P0-06`, `P0-07`)
- **Date**: `2026-12-04`
- **Preflight Base Commit**: `84e047e9ef766a4aabd44b08213907ef81d24142` (`main`, containing committed FIN-04A work)
- **Observed Head Commit**: `24092f02059e485cc0e76b36ac1ecb5252c94131` (`main` — owner commit at `2026-12-04 10:06:25 +07:00` containing the 36 FIN-04B code/test/deployment files; documentation & backlog updates below remain uncommitted in working tree)
- **Reference TEC Run ID**: `tec-20261204-030720-24092f0`
- **FIN-04B Verdict**: **`PARTIAL`** *(All local implementation, SQLite concurrency, frontend compatibility, full regression, and TEC checks pass; live PostgreSQL verification/concurrency and multi-worker Linux/VPS verification remain blocked/unexecuted pending FIN-06A)*
- **Product Readiness**: **`PARTIAL`** (`P0-03`, `P0-08`, `P0-10`, `P0-11`, `P0-12` remain for subsequent gates)
- **Supervisor Approval**: **`PENDING`**

---

## 1. Separated Remediation & Environment Status

| Item | Scope | Local Impl | Local SQLite / Unit | PostgreSQL | Linux / Multi-Worker Deploy |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P0-04** (`DEF-04`, `SEC-01`) | Suspect Account Enforcement & Recovery | `COMPLETE` | **PASS** (5/5 tests + concurrency) | `BLOCKED_POSTGRES_TEST_ENVIRONMENT` | `UNVERIFIED_LINUX_VPS` |
| **P0-05** (`DEF-05`, `SEC-03`) | Strict JWT Purpose Separation & Session Invalidation | `COMPLETE` | **PASS** (`purpose` + `token_version`) | `BLOCKED_POSTGRES_TEST_ENVIRONMENT` | `UNVERIFIED_LINUX_VPS` |
| **P0-06** (`DEF-05`, `SEC-03`) | Atomic Single-Use Password-Change Confirmation | `COMPLETE` | **PASS** (SQLite `threading.Barrier` 1-of-2) | `BLOCKED_POSTGRES_TEST_ENVIRONMENT` | `UNVERIFIED_LINUX_VPS` |
| **P0-07** (`DEF-06`, `SEC-02`) | Auth Rate Limiting & Trusted Proxy Handling | `COMPLETE` | **PASS** (8/8 suite tests + FE UX) | `N/A` (in-memory process store) | **Single-worker only** (requires Nginx/shared store in FIN-06) |

---

## 2. Combined Verification Snapshot (vs. FIN-04A)

- **Backend Full Pytest**: **`618 passed, 2 skipped`** (`620` collected, `49.53s`, exit `0`; FIN-04A: `599 passed, 1 skipped` -> **`+19 passed`**, **`0 failed`**). The only `2` skipped cases are `test_fresh_isolated_postgresql_bootstrap` and `test_p006_concurrent_confirmations_postgresql` (`BLOCKED_POSTGRES_TEST_ENVIRONMENT`).
- **Auth / Security Module Coverage**: **`86%` combined** (`577` stmts, `79` missed) across [rate_limit.py](../../../../backend/app/core/rate_limit.py) (`92%`), [security.py](../../../../backend/app/core/security.py) (`86%`), [admin_users.py](../../../../backend/app/routers/admin_users.py) (`75%`), [auth.py](../../../../backend/app/routers/auth.py) (`94%`), and [auth_service.py](../../../../backend/app/services/auth_service.py) (`80%`).
- **Frontend Verification**: Vitest **`425 passed (425)`** across `25` files in `6.96s` (`+7 passed` over FIN-04A `418`); ESLint exit `0`; `tsc --noEmit` exit `0`; `vite build` exit `0` (`431ms`, dist bundle size warning noted).
- **TEC Suite (`TEC_ALLOW_R2=false`, `TEC_ALLOW_LOAD_TEST=false`, `TEC_ALLOW_ZAP=false`)**: `doctor` exit `0`, `run --suite all-safe` exit `0` (`tec-20261204-030720-24092f0`, `63.8s`), `test_center/tests/` **`51/51 passed`** (`0.63s`).
- **Combined Automated Pass Count**: **`1,094 passed, 0 failed, 2 skipped`** (`1,096` total tests; `+26` passing tests over FIN-04A's `1,068`).
- **Safety & Integrity Guards**:
  - `8/8` historical Alembic migration files (`1780d0eefc59`..`b8a4e2c1d905`): unchanged byte-for-byte (`GUARD_DIFF_COUNT=0`).
  - `1` forward-only additive Alembic migration added: [c9f1d4e8a723_add_auth_security_controls.py](../../../../backend/alembic/versions/c9f1d4e8a723_add_auth_security_controls.py).
  - Historical `FIN-01` and `FIN-04A` evidence artifacts: untouched.
  - Zero production DB connections, zero live SMTP/TMDB/R2 operations, zero VPS deployments.

---

## 3. FIN-06A Parallel CI Handoff Checklist (Not Implemented Here)

To close the remaining environment and PostgreSQL gates during **FIN-06A** (`github/workflows`):

1. **Runner & Python Matrix**: GitHub Actions `ubuntu-latest` runner testing pinned Python `3.12` (target VPS LTS) and `3.14` against [requirements.txt](../../../../backend/requirements.txt) + [requirements-dev.txt](../../../../backend/requirements-dev.txt) + `pip check`.
2. **PostgreSQL Service Container**: Ephemeral PostgreSQL container with throwaway CI-only database credentials containing `test` (`MOVSUG_TEST_POSTGRES_URL`, never production credentials).
3. **Bootstrap & Migration Parity**: Execute [init_db.py](../../../../backend/scripts/init_db.py) on empty PostgreSQL -> `head` (`c9f1d4e8a723`), verify linear upgrade from historical/baseline states including `b8a4e2c1d905 -> c9f1d4e8a723` user data preservation, and assert `verify_schema_parity == []`.
4. **PostgreSQL Concurrency Verification**: Execute both `test_fresh_isolated_postgresql_bootstrap` and `test_p006_concurrent_confirmations_postgresql` (extending the CI job to assert strict 1-of-N success on real PostgreSQL row locks).
5. **Security & Full Quality Gates**: Execute `pytest backend/tests/ -v` (`0` skips in PostgreSQL-enabled CI), `npm run test:run`, `npm run lint`, `npx tsc --noEmit`, `npm run build`, and `test_center` checks, retaining JUnit XML and coverage/TEC outputs as CI artifacts.
6. **Nginx Single-Worker -> Multi-Worker Strategy**: Validate documented Nginx `limit_req_zone` rate limiting in deployment runbook so multi-worker Uvicorn cannot dilute in-memory `SlidingWindowRateLimiter` enforcement.

---

## 4. Authentic AI-Assisted Implementation & Verification Activity (`M13` / `TC2.3`)

During FIN-04B verification on the real codebase and SQLite driver, execution uncovered four concrete technical nuances that required targeted fixes (no synthetic/fabricated issues):

1. **SQLite `NUMERIC` Affinity Coercing Numeric-Only UUID Strings**: In [test_user_profile.py](../../../../backend/tests/test_user_profile.py), static synthetic UUID `00000000-0000-0000-0000-000000000001` (zero `a-f` hex chars) was stored by SQLite's `NUMERIC` column affinity as integer `1`, causing `AttributeError` inside Python's `uuid.UUID` processor on `db_session.refresh(user)`. Replaced test ID with a hex-letter UUID (`a0000000-0000-4000-8000-000000000001`).
2. **Python `ipaddress.is_private` Treating RFC 5737 Test CIDRs as Internal**: `ipaddress.ip_address("203.0.113.50").is_private` evaluates `True` in Python stdlib, causing initial right-to-left `X-Forwarded-For` filtering to skip documentation test IPs. Tightened `_is_non_public_ip()` in [rate_limit.py](../../../../backend/app/core/rate_limit.py) to match explicit proxy-internal networks (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `127.0.0.0/8`, `169.254.0.0/16`, `0.0.0.0/8`, `::1/128`, `fc00::/7`, `fe80::/10`).
3. **Migration Chain Validator & Endpoint Route Discovery**: `test_auth_security.py` initially checked non-existent `/api/v1/favorites/ids` (`405`) instead of `/api/v1/favorites/me/ids`, and lacked `RATE_LIMIT_LOGIN_MAX=50` on the double-lockout admin recovery test (`>10` logins hit HTTP `429`). Updated both cleanly and updated the 5-revision head check in [validate_migration_pg.py](../../../../backend/scripts/validate_migration_pg.py).

---

## 5. Changed Files Inventory

- **Committed locally in `24092f02059e485cc0e76b36ac1ecb5252c94131` (36 files: 27 modified, 9 added)**:
  - **Backend core/models/migrations**: [api_errors.py](../../../../backend/app/core/api_errors.py), [rate_limit.py](../../../../backend/app/core/rate_limit.py), [security.py](../../../../backend/app/core/security.py), [main.py](../../../../backend/app/main.py), [user.py](../../../../backend/app/models/user.py), [password_change_request.py](../../../../backend/app/models/password_change_request.py), [env.py](../../../../backend/alembic/env.py), [c9f1d4e8a723_add_auth_security_controls.py](../../../../backend/alembic/versions/c9f1d4e8a723_add_auth_security_controls.py), [init_db.py](../../../../backend/scripts/init_db.py), [validate_migration_pg.py](../../../../backend/scripts/validate_migration_pg.py), [.env.example](../../../../backend/.env.example).
  - **Backend services/routers**: [auth_service.py](../../../../backend/app/services/auth_service.py), [auth.py](../../../../backend/app/routers/auth.py), [admin_users.py](../../../../backend/app/routers/admin_users.py).
  - **Backend tests**: [conftest.py](../../../../backend/tests/conftest.py), [test_auth.py](../../../../backend/tests/test_auth.py), [test_user_profile.py](../../../../backend/tests/test_user_profile.py), [test_auth_security.py](../../../../backend/tests/test_auth_security.py), [test_auth_rate_limit.py](../../../../backend/tests/test_auth_rate_limit.py), [test_db_bootstrap.py](../../../../backend/tests/test_db_bootstrap.py), [test_migration_validator.py](../../../../backend/tests/test_migration_validator.py).
  - **Frontend**: [authService.ts](../../../../frontend/src/services/authService.ts), [authErrorMessages.ts](../../../../frontend/src/utils/authErrorMessages.ts), [useAuth.tsx](../../../../frontend/src/hooks/useAuth.tsx), [useAutoRefreshSession.ts](../../../../frontend/src/hooks/useAutoRefreshSession.ts), [en/auth.json](../../../../frontend/src/i18n/locales/en/auth.json), [vi/auth.json](../../../../frontend/src/i18n/locales/vi/auth.json), [LoginPage.tsx](../../../../frontend/src/pages/LoginPage.tsx), [ForgotPasswordPage.tsx](../../../../frontend/src/pages/ForgotPasswordPage.tsx), [ResetPasswordPage.tsx](../../../../frontend/src/pages/ResetPasswordPage.tsx), [RegisterPage.tsx](../../../../frontend/src/pages/RegisterPage.tsx), [ConfirmPasswordChangePage.tsx](../../../../frontend/src/pages/ConfirmPasswordChangePage.tsx), [ChangePasswordForm.tsx](../../../../frontend/src/components/ChangePasswordForm.tsx), [authService.test.ts](../../../../frontend/src/services/authService.test.ts), [AuthSecurityFlows.test.tsx](../../../../frontend/src/pages/AuthSecurityFlows.test.tsx).
  - **Docs**: [deployment.md](../../../deployment.md).
- **Working-tree FIN-04B documentation & backlog updates (`5` files, uncommitted)**:
  - [FINALIZATION_MASTER_BACKLOG.md](../../FIN-02/FINALIZATION_MASTER_BACKLOG.md)
  - [FIN04B_EXECUTIVE_SUMMARY.md](./FIN04B_EXECUTIVE_SUMMARY.md)
  - [AUTH_SECURITY_VERIFICATION.md](./AUTH_SECURITY_VERIFICATION.md)
  - [SECURITY_REGRESSION_REPORT.md](./SECURITY_REGRESSION_REPORT.md)
  - [fin04b_summary.json](./fin04b_summary.json)

---

## 6. Scoped Rollback Procedure (Preserving FIN-04A `84e047e` & Owner Work)

1. **Database Rollback Warning**: Reverting Python application code does **not** automatically revert schema revision `c9f1d4e8a723`. Before downgrading any persistent database that may contain rows in `password_change_requests`, take a full backup (`pg_dump -Fc`), verify active downtime, and run `python -m alembic downgrade b8a4e2c1d905` only if dropping `users.token_version` and `password_change_requests` is explicitly intended.
2. **Working Tree Docs Rollback**:
   - Restore [FINALIZATION_MASTER_BACKLOG.md](../../FIN-02/FINALIZATION_MASTER_BACKLOG.md) with `git checkout -- docs/finalization/FIN-02/FINALIZATION_MASTER_BACKLOG.md` and remove `docs/finalization/FIN-04/FIN-04B/`.
3. **Code Commit Rollback (without touching FIN-04A `84e047e`)**:
   - Use non-destructive `git revert --no-commit 24092f02059e485cc0e76b36ac1ecb5252c94131` (reviewing staging carefully before any owner-authorized commit) instead of `git reset --hard`, leaving FIN-04A commit `84e047e` and any unrelated owner files intact.

---

## 7. Related Evidence Artifacts

- [AUTH_SECURITY_VERIFICATION.md](./AUTH_SECURITY_VERIFICATION.md)
- [SECURITY_REGRESSION_REPORT.md](./SECURITY_REGRESSION_REPORT.md)
- [fin04b_summary.json](./fin04b_summary.json)
