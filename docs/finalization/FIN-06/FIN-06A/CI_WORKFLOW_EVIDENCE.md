# FIN-06A GitHub Actions CI Workflow Evidence

- **Date**: `2026-12-05`
- **Workflow File**: [ci.yml](../../../../.github/workflows/ci.yml)
- **Branch**: `ci/fin-06a-linux-postgres-gates` (never pushed or merged to `main`)
- **Configuration & Remote Status**: **`WORKFLOW_CONFIGURED` -> `WORKFLOW_VALIDATED_LOCALLY` -> Baseline `REMOTE_RUN_FAILED` (`47273033191`) -> Final `REMOTE_RUN_PASSED` (`47476838078`)**

---

## 1. Remote Workflow Run Ledger

| Run ID | URL | Commit SHA | Attempt | Status / Conclusion | Summary |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`47273033191`** | https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47273033191 | `951a8c3dde059993fac181708356dc16949b70e7` | `1` | `completed` / `failure` | Baseline run exposed: (1) missing dummy `R2_*` env vars in `test_movie_source_status.py` `r2` fixture on clean CI (`2` failures in BE 3.12, BE 3.14, TEC); (2) `with TestClient(app)` asyncio `Queue` cross-loop error in `test_postgres_unlock_reset_and_cross_op_revocation` (`1` failure in PG 16). Preserved in full. |
| **`47476838078`** | https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47476838078 | `47c4ebe5f383adc76dca20a2f6266cb32fb02ae5` | `1` | `completed` / **`success`** | **All `5/5` CI jobs passed**: `Backend Linux (3.12)` (`145538194596`), `Backend Linux (3.14)` (`145538194550`), `PostgreSQL Integration (PG 16)` (`145538194685`: `21/21` pass, `0` skipped + `validate_migration_pg.py` PASS), `Frontend Verification (Node 24)` (`145538194271`: `435/435` + lint/tsc/build), `TEC Safe Verification & Self-Tests` (`145538194486`: `tec-20261205-040803-47c4ebe`, `51/51` self-tests). |

---

## 2. Downloaded Remote Artifacts Verified from Run `47476838078`

| Artifact Archive | Artifact ID | Size (Bytes) | Key Verified Contents |
| :--- | :--- | :--- | :--- |
| `backend-linux-py3.12` | `15914109702` | `37,024` | `backend-junit-py3.12.xml` (`659` total, `643` passed, `0` failed, `16` skipped PG), `backend-coverage-py3.12.xml` (`77.3%`, `7530/9735` lines), `pip-freeze-py3.12.txt` (`61` pkgs), `pip-freeze-research-py3.12.txt` (`67` pkgs) |
| `backend-linux-py3.14` | `15914450651` | `36,072` | `backend-junit-py3.14.xml` (`659` total, `643` passed, `0` failed, `16` skipped PG), `backend-coverage-py3.14.xml` (`77.0%`, `7395/9602` lines), `pip-freeze-py3.14.txt` (`61` pkgs) |
| `postgres-integration-artifacts` | `15913349745` | `3,212` | `pg-init-db-report.json` (`VALID_HEAD`, `c9f1d4e8a723`, `drift=[]`, `13` tables), `pg-validate-migration.log` (`RESULT: PASS (0 failed checks)`), `postgres-junit.xml` (`21` passed, `0` failed, **`0` skipped**), `pip-freeze-postgres-py3.12.txt` (`61` pkgs) |
| `frontend-verification-artifacts` | `15914203702` | `14,501` | `frontend-junit.xml` (`435` passed, `0` failed), `frontend-build.log` (`134` modules transformed, built in `461ms`) |
| `tec-verification-artifacts` | `15914660152` | `56,467` | `tec-20261205-040803-47c4ebe/` report bundle + `tec-selftests-junit.xml` (`51` passed, `0` failed) |

---

## 3. Workflow Security Controls Maintained

- Triggers limited to `push` (`main`, `ci/**`), `pull_request` (`main`), and `workflow_dispatch`; zero `pull_request_target`.
- Minimal repository permission `permissions: contents: read`.
- Zero production `DATABASE_URL`, zero `.env` uploads, zero live TMDB/R2/SMTP/ZAP operations, and `REQUIRE_POSTGRES_TESTS=1` enforced with disposable container DB.
