# FIN-04D Remote & Local CI Verification Report

| Field | Value |
|---|---|
| **Authorization ID** | `AUTH-FIN04D-INT-FIN06B-20261206` |
| **Workflow Run** | [GitHub Actions Run `47657243071`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47657243071) |
| **Trigger / Attempt** | `workflow_dispatch` on `feat/fin-04d1-local-hls-e2e` (Attempt `1`) |
| **Verified Remote Commit SHA** | `dbd8c4c4d44f3d98edd86f153bdab4527fcc132d` |
| **Offline Safety Flags** | `TEC_ALLOW_R2=false`, `TMDB_ENABLE_LIVE_REQUESTS=false`, `TEC_ALLOW_LOAD_TEST=false`, `TEC_ALLOW_ZAP=false` |
| **Overall Remote CI Conclusion** | **`success` (`5 / 5` jobs passed, `0` failed)** |

---

## 1. Remote GitHub Actions Job Results (`Run 47657243071`)

| # | Job Name | Job ID | Conclusion | Verified Counts & Evidence Highlights |
|---|---|---|---|---|
| 1 | `Backend Linux (3.12)` | `146106408979` | **`success`** | Clean venv `pip install` + `pip check`, `app.title == 'Mov-Sug API'`, research deps on Py 3.12, **`654 passed, 16 skipped, 1 warning`** (`65.81s`), `78%` cov (`9798` stmts, `2182` miss) |
| 2 | `Backend Linux (3.14)` | `146106409060` | **`success`** | Clean venv `pip install` + `pip check`, **`654 passed, 16 skipped, 5 warnings`** (`66.47s`), `77%` cov (`9665` stmts, `2184` miss) |
| 3 | `PostgreSQL Integration (PG 16)` | `146106408773` | **`success`** | `postgres:16-alpine`, `REQUIRE_POSTGRES_TESTS=1`, `init_db.py`: `final_state="VALID_HEAD"`, `validate_migration_pg.py`: `RESULT: PASS (0 failed checks)`, `PostgreSQL JUnit Gate`: **`tests=21, failures=0, errors=0, skipped=0`** (`19.26s`) |
| 4 | `Frontend Verification (Node 24)` | `146106408964` | **`success`** | `npm ci`, ESLint `0`, `tsc --noEmit` `0`, **`29` files / `449 passed`**, Vite build `376ms` (`0` errors) |
| 5 | `TEC Safe Verification & Self-Tests` | `146106408923` | **`success`** | `test_center doctor` green, `tec-20261206-135050-dbd8c4c` (`BE 654/670, 16 skipped`, `FE 449/449`), **`51 passed in 0.13s`** |

### Uploaded Remote CI Artifacts

- `backend-linux-py3.12` (`37,517` B)
- `backend-linux-py3.14` (`36,518` B)
- `postgres-integration-artifacts` (`3,204` B)
- `frontend-verification-artifacts` (`15,634` B)
- `tec-verification-artifacts` (`57,547` B)

---

## 2. Local Offline Verification Checkpoint on Exact `dbd8c4c4`

Executed cleanly on Windows (`Python 3.14.3`, `Node v24.14.0`) with `TEC_ALLOW_R2=false`, `R2_*` unset, `TMDB_ENABLE_LIVE_REQUESTS=false`, `SMTP_PASSWORD=""`:

- Backend `pytest backend/tests/ -q`: **`654 passed, 16 skipped in 58.41s`** (`0` failed; `16` PostgreSQL tests skipped cleanly on local Windows due to absence of local Postgres daemon, verified **`21/21` passed / `0` skipped** remotely on `postgres:16-alpine`).
- Frontend `npm run test:run`: **`29` files, `449 passed`** (`6.81s`, exit `0`); `npm run lint` (`0`); `npx tsc --noEmit` (`0`); `npm run build` (`134` modules, `338ms`, exit `0`).
- TEC `doctor` (exit `0`), `test_center run --suite all-safe` (`tec-20261206-135151-dbd8c4c`, `72.1s`, exit `0`, `Git dirty: False`), `pytest test_center/tests/ -v` (**`51 passed in 0.33s`**, exit `0`).
- Unique offline checkpoint total: **`1,154 passed, 0 failed, 16 skipped`** (exact match to FIN-04D2-R1 baseline).

---

## 3. Subsequent Evidence-Only Commit Attribution Note

Commit `dbd8c4c4d44f3d98edd86f153bdab4527fcc132d` is the verified code & streaming-test SHA executed by Run `47657243071`. The subsequent commit on `feat/fin-04d1-local-hls-e2e` adds only the 4 documentation/JSON artifacts under `docs/finalization/FIN-04/FIN-04D-INTEGRATION/` without modifying application code or tests, so CI was intentionally not re-triggered solely for Track A documentation.
