# FIN-04B Security & Full Regression Report

- **Date**: `2026-12-04`
- **Observed Git HEAD**: `24092f02059e485cc0e76b36ac1ecb5252c94131` (`main`)
- **TEC Run ID**: `tec-20261204-030720-24092f0`
- **Host Execution Environment**: `Windows-11-10.0.26300-SP0` (`amd64`), `Python 3.14.3` (existing project `.venv`), `Node v24.14.0`, `npm 11.9.0`, `vitest/4.1.1`.
- **External Safety Controls Enforced**: `TEC_ALLOW_R2=false`, `TEC_ALLOW_LOAD_TEST=false`, `TEC_ALLOW_ZAP=false`, mocked email delivery, isolated SQLite databases only.

---

## 1. Executed Command Matrix

| Layer / Check | Command | Exit Code | Collected | Passed | Failed | Skipped | Warnings / Notes | Duration |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Targeted Security + Migration** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_auth.py backend/tests/test_user_profile.py backend/tests/test_auth_security.py backend/tests/test_auth_rate_limit.py backend/tests/test_db_bootstrap.py backend/tests/test_migration_validator.py -v` | `0` | `67` | `65` | `0` | `2` | `2` skipped = PG tests (`BLOCKED_POSTGRES_TEST_ENVIRONMENT`) | `34.07s` |
| **Auth Module Coverage** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_auth.py backend/tests/test_user_profile.py backend/tests/test_auth_security.py backend/tests/test_auth_rate_limit.py --cov=app.core.security --cov=app.core.rate_limit --cov=app.services.auth_service --cov=app.routers.auth --cov=app.routers.admin_users --cov-report=term-missing -q` | `0` | `48` | `47` | `0` | `1` | Combined statement coverage: **`86%`** (`577` stmts, `79` miss) | `33.75s` |
| **Backend Complete Suite** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/ -v` | `0` | `620` | `618` | `0` | `2` | `+20` total collected, `+19` passed vs FIN-04A | `49.53s` |
| **Frontend Vitest Suite** | `npm run test:run` (cwd: `frontend`) | `0` | `425` (`25` files) | `425` | `0` | `0` | `+7` passed (`authService.test.ts` 4, `AuthSecurityFlows.test.tsx` 3) | `6.96s` |
| **Frontend ESLint** | `npm run lint` (cwd: `frontend`) | `0` | — | Clean | `0` | — | Zero lint errors | — |
| **Frontend Typecheck** | `npx tsc --noEmit` (cwd: `frontend`) | `0` | — | Clean | `0` | — | Zero TypeScript errors | — |
| **Frontend Production Build** | `npm run build` (cwd: `frontend`) | `0` | — | Built | `0` | — | Vite chunk size warning (`>500 kB` pre-existing bundle JS) | `431ms` |
| **TEC Health Doctor** | `backend/.venv/Scripts/python.exe -m test_center doctor` | `0` | — | Pass | `0` | — | Git commit `24092f02059e`, all environment checks passed | — |
| **TEC All-Safe Suite** | `backend/.venv/Scripts/python.exe -m test_center run --suite all-safe` | `0` | — | Pass | `0` | — | Backend `618/620` (`53.5s`), Frontend `425/425` (`13.3s`), `18` experiments | `63.8s` |
| **TEC Self-Tests** | `backend/.venv/Scripts/python.exe -m pytest test_center/tests/ -v` | `0` | `51` | `51` | `0` | `0` | Unchanged `51/51` | `0.63s` |

---

## 2. Module-Level Coverage Breakdown (Changed Auth Surface)

| Module | Statements | Missed | Coverage |
| :--- | :--- | :--- | :--- |
| `backend/app/routers/auth.py` | `125` | `8` | **`94%`** |
| `backend/app/core/rate_limit.py` | `150` | `12` | **`92%`** |
| `backend/app/core/security.py` | `56` | `8` | **`86%`** |
| `backend/app/services/auth_service.py` | `198` | `39` | **`80%`** |
| `backend/app/routers/admin_users.py` | `48` | `12` | **`75%`** |
| **Combined Security Target** | **`577`** | **`79`** | **`86%`** |

*(Coverage confirms execution of implemented paths only; live PostgreSQL MVCC locking and multi-worker deployment remain outside local `.venv` execution scope.)*

---

## 3. Baseline Comparison (`FIN-04A` vs `FIN-04B`)

| Suite | FIN-04A Baseline | FIN-04B Verified | Delta |
| :--- | :--- | :--- | :--- |
| **Backend (`pytest`)** | `599 passed, 1 skipped` (`600`) | `618 passed, 2 skipped` (`620`) | **`+19 passed`**, `+1 skipped` (PG concurrency) |
| **Frontend (`Vitest`)** | `418 passed` (`23` files) | `425 passed` (`25` files) | **`+7 passed`**, `+2` files |
| **TEC Self-Tests** | `51 passed` | `51 passed` | `0` |
| **Combined Automated Total** | **`1,068 passed` (`1 skipped`)** | **`1,094 passed` (`2 skipped`)** | **`+26 passed` (`0 failed`)** |

---

## 4. Reference TEC Output Locations (Local Gitignored)

- TEC Run Directory: `test_center/reports/tec-20261204-030720-24092f0/` (`metadata.json` + Markdown/HTML reports)
- JUnit XML Artifacts: `test_center/artifacts/pytest-results.xml`, `test_center/artifacts/vitest-results.xml`
