# MovSug — FIN-06A Executive Summary (Linux CI, PostgreSQL Verification & Reproducible Build Gates)

- **Phase**: `FIN-06A` (Linux CI, PostgreSQL Integration & Reproducible Build Verification — **CI only, CD deferred**)
- **Date**: `2026-12-05`
- **Authorization ID**: `AUTH-FIN06A-FIN04BR1-20261204`
- **Base Commit (`main`)**: `b71b8bec27f323aae1f69ac5e65cf0fe4c56d0e2`
- **Working Isolation Branch**: `ci/fin-06a-linux-postgres-gates` *(NOT merged into `main`)*
- **CI Baseline Commit**: `951a8c3dde059993fac181708356dc16949b70e7` -> Remote Run [`47273033191`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47273033191) (`failure` — preserved as genuine baseline catch)
- **Verified Remediation & CI Commit**: `47c4ebe5f383adc76dca20a2f6266cb32fb02ae5` -> Remote Run [`47476838078`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47476838078) (**`success` across all `5/5` jobs**)
- **Remote TEC Run ID**: `tec-20261205-040803-47c4ebe`
- **FIN-06A Verdict**: **`PASS`** *(Linux CI + live PostgreSQL 16 bootstrap/migration/concurrency gates all passed cleanly in GitHub Actions Run `47476838078` with `0` skipped PostgreSQL tests; CD/VPS deploy & `P0-07` multi-worker production validation remain deferred)*
- **Workflow Configuration & Remote Status**: **`REMOTE_RUN_PASSED`** (`attempt=1`)
- **CD / VPS Deployment**: **NOT_IMPLEMENTED / NOT_AUTHORIZED**
- **Rubric `TC2.6` Complete Satisfaction**: **`false`** *(CI complete; production CD, VPS runtime parity, and `P0-07` Nginx multi-worker testing remain pending later phases)*

---

## 1. Remote GitHub Actions CI Progression (`951a8c3` -> `47c4ebe`)

| Run ID | Commit SHA | Attempt | Conclusion | Job Breakdown | Root Causes Diagnosed & Fixed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [`47273033191`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47273033191) | `951a8c3dde059993fac181708356dc16949b70e7` | `1` | `failure` | FE `success`; PG16 `15 pass / 1 fail`; BE `3.12` & `3.14` & TEC `638 pass / 2 fail` | (1) `test_movie_source_status.py` `r2` fixture stubbed boto3 without setting dummy `R2_*` env vars for `is_r2_configured()` on clean CI without `.env`; (2) `with TestClient(app)` in `test_postgres_integration.py` hit `asyncio.Queue` cross-loop error across tests |
| [`47476838078`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47476838078) | `47c4ebe5f383adc76dca20a2f6266cb32fb02ae5` | `1` | **`success`** | **`5/5` jobs `success`** (`Backend 3.12`, `Backend 3.14`, `PG 16`, `Frontend Node 24`, `TEC Safe`) | Fixed both CI failures alongside authorized FIN-04B-R1 auth concurrency fixes (`DEF-PG-RACE-01..04`) and QA fixes (`DEF-TEST-ISOLATION-01`, `DEF-PG-SCRIPT-01`) |

---

## 2. Final Remote CI Verification Snapshot (Run `47476838078`)

- **Backend Linux (`ubuntu-latest`, Python `3.12.16` provisional LTS target)**:
  - Clean `backend/.venv`, `pip install -r backend/requirements-dev.txt`, `pip check` pass, `61` resolved packages (`pip-freeze-py3.12.txt`), isolated `requirements-research.txt` install + `pip check` pass (`67` packages, `pip-freeze-research-py3.12.txt`).
  - `pytest backend/tests/`: **`643 passed, 0 failed, 16 skipped`** (`659` collected; the `16` skips are explicitly the live PG tests executed separately in Job B), coverage **`77.3%`** (`7530/9735` lines).
- **Backend Linux (`ubuntu-latest`, Python `3.14`)**:
  - Clean `backend/.venv`, `pip check` pass (`61` packages, `pip-freeze-py3.14.txt`), `pytest backend/tests/`: **`643 passed, 0 failed, 16 skipped`** (`659` collected), coverage **`77.0%`** (`7395/9602` lines).
- **PostgreSQL Integration (`ubuntu-latest`, `postgres:16-alpine`, `REQUIRE_POSTGRES_TESTS=1`)**:
  - [init_db.py](../../../../backend/scripts/init_db.py): `final_state=VALID_HEAD`, `final_revision=c9f1d4e8a723`, `schema_drift=[]`, `13` application tables.
  - [validate_migration_pg.py](../../../../backend/scripts/validate_migration_pg.py): `upgrade#1 -> downgrade (e5f3a1b2c7d8) -> upgrade#2` -> **`RESULT: PASS (0 failed checks)`**.
  - `-k "postgres"` pytest suite + JUnit gate: **`21 passed, 0 failed, 0 errors, 0 skipped`**.
- **Frontend Verification (`ubuntu-latest`, Node `24`)**:
  - `npm ci`, `npm run lint`, `npx tsc --noEmit`, `vitest run`: **`435 passed, 0 failed`** (`frontend-junit.xml`), `vite build`: **`134` modules built in `461ms`**.
- **TEC Safe Verification (`tec-20261205-040803-47c4ebe`)**:
  - `test_center doctor`, `test_center run --suite all-safe`, `pytest test_center/tests/`: **`51/51` self-tests passed**.

---

## 3. P0 Closure Status & Remaining Boundaries

- **`P0-02` (DB Bootstrap & Migration Parity)**: **`DONE` (PostgreSQL 16 CI Verified)**.
- **`P0-08` (Movie FK `404` & Guest Merge)**: **`PASS` on SQLite & PostgreSQL 16 CI** (`test_postgres_p008_fk_404_and_guest_merge` passed on PG 16).
- **`P0-09` (Dependency Reproducibility)**: **`PASS` on Linux Ubuntu Python `3.12` (incl. research) & `3.14` CI** *(actual VPS runtime still uninspected until deployment)*.
- **`P0-04`, `P0-05`, `P0-06` (Auth Security & Concurrency)**: **`PASS` on SQLite & live PostgreSQL 16 multi-session concurrency** (`DEF-PG-RACE-01..04` remediated and verified in [FIN04BR1_EXECUTIVE_SUMMARY.md](../../FIN-04/FIN-04B-R1/FIN04BR1_EXECUTIVE_SUMMARY.md)).
- **`P0-07` & Remaining Gates**: Reverse-proxy forwarding (`TRUSTED_PROXIES`), multi-worker Nginx `limit_req_zone` vs in-process `SlidingWindowRateLimiter`, production VPS deployment, CD pipeline, and FIN-04D (`P0-10`, `P0-12`) remain outside FIN-06A scope.

---

## 4. Related Evidence Artifacts

- [LINUX_POSTGRESQL_VERIFICATION.md](./LINUX_POSTGRESQL_VERIFICATION.md)
- [CI_WORKFLOW_EVIDENCE.md](./CI_WORKFLOW_EVIDENCE.md)
- [fin06a_summary.json](./fin06a_summary.json)
- [FIN04BR1_EXECUTIVE_SUMMARY.md](../../FIN-04/FIN-04B-R1/FIN04BR1_EXECUTIVE_SUMMARY.md)
- [CONCURRENCY_VERIFICATION.md](../../FIN-04/FIN-04B-R1/CONCURRENCY_VERIFICATION.md)
- [FINALIZATION_MASTER_BACKLOG.md](../../FIN-02/FINALIZATION_MASTER_BACKLOG.md)
