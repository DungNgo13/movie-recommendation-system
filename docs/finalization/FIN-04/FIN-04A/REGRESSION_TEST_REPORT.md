# FIN-04A Full Regression & TEC Test Report

- **Date**: `2026-12-03`
- **Git Base Commit**: `94d9411de3c6310f73de86fa1109e405fc37ecd2`
- **TEC Run ID**: `tec-20261203-132144-94d9411`
- **Safety Flags Enforced**: `TEC_ALLOW_R2=false`, `TEC_ALLOW_LOAD_TEST=false`, `TEC_ALLOW_ZAP=false`

## 1. Executed Command Matrix

| Layer | Command | Exit Code | Result Summary |
| :--- | :--- | :--- | :--- |
| **Backend Targeted (`P0-01` + `P0-02` + Movies)** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_db_bootstrap.py backend/tests/test_seed.py backend/tests/test_movies.py -v` | `0` | `65 passed, 1 skipped` in `16.97s` |
| **Clean Venv (`P0-09` + Bootstrap/Seed)** | `.local/venv_fin04a_runtime/Scripts/python.exe -m pytest backend/tests/test_db_bootstrap.py backend/tests/test_seed.py -v` | `0` | `16 passed, 1 skipped` in `5.57s` |
| **Backend Full Suite** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/ -v` | `0` | `599 passed, 1 skipped` in `30.92s` (`600` collected) |
| **Frontend Tests (`Vitest`)** | `npm run test:run` (cwd: `frontend`) | `0` | `418 passed` across `23` files in `7.92s` (`0` failed, `0` skipped) |
| **Frontend Lint (`ESLint`)** | `npm run lint` (cwd: `frontend`) | `0` | Clean (`0` errors) |
| **Frontend Types (`tsc`)** | `npx tsc --noEmit` (cwd: `frontend`) | `0` | Clean (`0` errors) |
| **TEC Doctor** | `backend/.venv/Scripts/python.exe -m test_center doctor` | `0` | All health checks passed (`Python 3.14.3`, `Node v24.14.0`, `vitest 4.1.1`) |
| **TEC All-Safe Suite** | `backend/.venv/Scripts/python.exe -m test_center run --suite all-safe` | `0` | `43.8s`; Backend `599/600` (`34.5s`), Frontend `418/418` (`11.9s`), `18` experiment records |
| **TEC Self-Tests** | `backend/.venv/Scripts/python.exe -m pytest test_center/tests/ -v` | `0` | `51 passed` in `0.61s` |

## 2. Skip & Blocker Breakdown

- **Skipped Case (`1` of `600` backend tests)**: `backend/tests/test_db_bootstrap.py::test_fresh_isolated_postgresql_bootstrap`
  - **Reason**: `BLOCKED_POSTGRES_TEST_ENVIRONMENT` (no local PostgreSQL client/server binaries, service, Docker engine, or WSL distro on host).
- **Combined Verified Counts**:
  - Backend: `599` passed, `0` failed, `1` skipped (`+16` passing tests over historical `583` baseline).
  - Frontend: `418` passed, `0` failed, `0` skipped.
  - TEC Self-Tests: `51` passed, `0` failed, `0` skipped.
  - **Total**: **`1,068 passed, 0 failed, 1 skipped`** (`1,069` collected).

## 3. Environment & TEC Artifact Reference

- **Host Toolchain**: `Windows-11-10.0.26300-SP0` (`amd64`), `Python 3.14.3`, `Node v24.14.0`, `npm 11.9.0`, `vitest/4.1.1`.
- **Local Gitignored TEC Outputs**: Detailed run metadata and JUnit XML results are stored locally under gitignored `test_center/reports/tec-20261203-132144-94d9411/` (`metadata.json`) and `test_center/artifacts/` (`pytest-results.xml`, `vitest-results.xml`).
