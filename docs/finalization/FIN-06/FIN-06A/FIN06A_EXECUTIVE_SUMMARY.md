# MovSug — FIN-06A Executive Summary (Linux CI, PostgreSQL Verification & Reproducible Build Gates)

- **Phase**: `FIN-06A` (Linux CI, PostgreSQL Integration & Reproducible Build Verification — **CI only, CD deferred**)
- **Date**: `2026-12-04`
- **Reference Commit (Base)**: `b71b8bec27f323aae1f69ac5e65cf0fe4c56d0e2` (`main`)
- **Working Isolation Branch**: `ci/fin-06a-linux-postgres-gates` *(uncommitted working tree, no push)*
- **Latest Local TEC Run ID**: `tec-20261204-051357-b71b8be`
- **FIN-06A Verdict**: **`READY_FOR_REMOTE_EXECUTION`**
- **Workflow Configuration Status**: **`WORKFLOW_VALIDATED_LOCALLY`**
- **Remote CI Execution Status**: **`REMOTE_RUN_PENDING`** *(Git commit, push, and remote GitHub Actions execution await explicit owner authorization)*
- **CD / VPS Deployment**: **NOT_IMPLEMENTED / NOT_AUTHORIZED**
- **Rubric `TC2.6` Complete Satisfaction**: **`false`** *(Remote Linux CI + live PostgreSQL run + multi-worker/deployment verification remain pending)*

---

## 1. Objective & Scope Boundary

FIN-06A establishes an automated, reproducible GitHub Actions CI verification pipeline ([ci.yml](../../../../.github/workflows/ci.yml)) and full PostgreSQL 16 integration + concurrency test coverage ([test_postgres_integration.py](../../../../backend/tests/test_postgres_integration.py)) to close the carried-forward environment blockers once executed remotely on `ubuntu-latest`:

- `BLOCKED_POSTGRES_TEST_ENVIRONMENT` (no local PostgreSQL server/Docker/WSL on Windows host)
- `UNVERIFIED_LINUX_VPS` (Linux wheel/dependency build check; CI establishes Linux venv parity while actual VPS deployment remains separate)
- `P0-02` PostgreSQL bootstrap, historical/intermediate upgrade, FK/unique/check/index/default, and parity verification
- `P0-04` / `P0-06` live PostgreSQL multi-session authentication locking, rollback, recovery, and confirmation concurrency verification

**Hard boundaries honored**: zero git commits, zero git pushes, zero remote CI claims before execution, zero production `DATABASE_URL` or production secrets in CI, zero CD/VPS scripts, and all `9/9` existing Alembic migrations (`1780d0eefc59`..`c9f1d4e8a723`) preserved byte-for-byte.

---

## 2. CI Workflow Architecture Summary (`WORKFLOW_VALIDATED_LOCALLY`)

Configured in [ci.yml](../../../../.github/workflows/ci.yml):

| Job | Runner | Environment / Services | Mandatory Checks & Gates | Artifacts |
| :--- | :--- | :--- | :--- | :--- |
| **`backend-linux`** (Job A) | `ubuntu-latest` | Python `["3.12", "3.14"]`, clean `backend/.venv`, disposable SQLite | `pip install -r backend/requirements-dev.txt`, `pip check`, `pip freeze`, isolated `app.main` import, full `pytest backend/tests/` + coverage XML; plus clean research-venv check of [requirements-research.txt](../../../../backend/requirements-research.txt) on `3.12` | `backend-junit-py*.xml`, `backend-coverage-py*.xml`, `pip-freeze*.txt` |
| **`postgres-integration`** (Job B) | `ubuntu-latest` | Python `3.12` (provisional Ubuntu LTS target) + service `postgres:16-alpine` + explicit `TEST_POSTGRES_URL` + `REQUIRE_POSTGRES_TESTS=1` | `psycopg2` readiness wait, `init_db.py --database-url "$TEST_POSTGRES_URL"`, `13` PostgreSQL & guard tests (`-k "postgres"`), strict Python JUnit gate failing on **any** `skipped > 0`, `failures > 0`, or `errors > 0` | `pg-init-db-report.json`, `postgres-junit.xml`, `pip-freeze-postgres-py3.12.txt` |
| **`frontend-verification`** (Job C) | `ubuntu-latest` | Node.js `24`, `npm ci` | `npm run lint`, `npx tsc --noEmit`, `npx vitest run` (`junit`), `npm run build` | `frontend-junit.xml`, `frontend-build.log` |
| **`tec-verification`** (Job D) | `ubuntu-latest` | Python `3.12` + Node.js `24`, clean `.venv` + `npm ci`, `TEC_ALLOW_R2=false`, `TEC_ALLOW_LOAD_TEST=false`, `TEC_ALLOW_ZAP=false` | `python -m test_center doctor`, `python -m test_center run --suite all-safe`, `pytest test_center/tests/ -v` | `test_center/reports/`, `tec-selftests-junit.xml` |

---

## 3. Local Pre-Push Verification Results (Windows `.venv`)

Because PostgreSQL/Docker/WSL are unavailable on the local Windows host, only offline checks and local suites ran:

- **Workflow YAML & Security Validation**: Passed (`yaml.safe_load`, `permissions: contents: read`, `concurrency.cancel-in-progress: true`, no `pull_request_target`, no production secrets).
- **Local Package Integrity & Isolated Import**: `pip check` exit `0` (`No broken requirements found`); isolated `app.main` import with `SECRET_KEY` and `DATABASE_URL=sqlite:///:memory:` -> `ISOLATED_IMPORT_OK: Mov-Sug API`.
- **Backend `pytest backend/tests/ -v`**: **`640 passed, 11 skipped, 0 failed`** (`651` collected, `59.79s`, exit `0`).
  - `4` new offline PostgreSQL URL-guard tests (`never_falls_back_to_database_url`, `fails_instead_of_skipping_when_required`, `rejects_matching_database_url`, `rejects_non_test_db_or_non_postgres`) passed.
  - All `11` live PostgreSQL tests cleanly skipped locally (`BLOCKED_POSTGRES_TEST_ENVIRONMENT`), AND verified **`11 failed, GATE_EXIT=1`** when `REQUIRE_POSTGRES_TESTS=1` is set (`no silent skips`).
  - Fixed CI blocker `DEF-CI-DOTENV-01` in [test_tmdb_dotenv_loading.py](../../../../backend/tests/test_tmdb_dotenv_loading.py) so clean CI runners without gitignored `backend/.env` pass cleanly.
- **Frontend**: Vitest **`435 passed`** (`28` files, `6.59s`), ESLint exit `0`, `tsc --noEmit` exit `0`, Vite build exit `0` (`336ms`).
- **TEC (`all-safe`)**: `doctor` exit `0`, `all-safe` exit `0` (`tec-20261204-051357-b71b8be`, `74.1s`, BE `640/651`, FE `435/435`, `18` experiments), `test_center/tests/` **`51 passed`** (`0.62s`).
- **Combined Local Total**: **`1,126 passed, 0 failed, 11 skipped`** (`1,137` collected).

---

## 4. P0 Closure Status & Remaining Risks / Defects

- **`P0-02`, `P0-09` (Linux), `P0-04`/`P0-06` (PostgreSQL)**: **Implemented and locally validated (`READY_FOR_REMOTE_EXECUTION`)**; NOT marked closed until an actual remote GitHub Actions CI run (`REMOTE_RUN_PASSED`) executes Linux + PostgreSQL 16 without skips.
- **`P0-07` / Deployment Security Boundary**: In-memory rate limiting remains single-worker only; production multi-worker rate limiting & proxy trust must be enforced via Nginx (`limit_req_zone`) and tested during later deployment verification.
- **Reproduced Cross-Op Security Race & Pre-Existing Script Defects (No Silent Redesign)**:
  - `DEF-PG-RACE-04` (Reproduced): `record_login_success` validates `user.status != "active"` on the stale ORM attribute without an atomic `WHERE status = 'active'` SQL predicate, allowing a concurrent login to reset `failed_login_attempts=0` and issue a token after a 5th failure locked the account as `suspect` (`RACE2_AFTER_5TH_FAIL locked=True status=suspect attempts=5` -> `RACE2_AFTER_STALE_SUCCESS status=suspect attempts=0`). Requires separate remediation authorization.
  - See [LINUX_POSTGRESQL_VERIFICATION.md](./LINUX_POSTGRESQL_VERIFICATION.md) for the full defect ledger (`DEF-PG-RACE-01..04`, `DEF-PG-SCRIPT-01`, `DEF-CI-DOTENV-01`).

---

## 5. Changed Files & Rollback Plan

- **Code / CI / Tests (`4` files on `ci/fin-06a-linux-postgres-gates`, uncommitted)**:
  - Added: [ci.yml](../../../../.github/workflows/ci.yml), [test_postgres_integration.py](../../../../backend/tests/test_postgres_integration.py)
  - Modified: [test_db_bootstrap.py](../../../../backend/tests/test_db_bootstrap.py), [test_auth_security.py](../../../../backend/tests/test_auth_security.py), [test_tmdb_dotenv_loading.py](../../../../backend/tests/test_tmdb_dotenv_loading.py) *(total 5 code/CI/test files)*
- **Docs (`5` files)**:
  - Modified: [FINALIZATION_MASTER_BACKLOG.md](../../FIN-02/FINALIZATION_MASTER_BACKLOG.md)
  - Created: [FIN06A_EXECUTIVE_SUMMARY.md](./FIN06A_EXECUTIVE_SUMMARY.md), [LINUX_POSTGRESQL_VERIFICATION.md](./LINUX_POSTGRESQL_VERIFICATION.md), [CI_WORKFLOW_EVIDENCE.md](./CI_WORKFLOW_EVIDENCE.md), [fin06a_summary.json](./fin06a_summary.json)
- **Rollback**: Since all FIN-06A changes sit uncommitted on branch `ci/fin-06a-linux-postgres-gates`, run `git checkout main` (after discarding or stashing branch changes with `git checkout -- ...` and deleting untracked `.github/workflows/ci.yml`, `backend/tests/test_postgres_integration.py`, `docs/finalization/FIN-06/FIN-06A/`) to leave `main` (`b71b8be`) completely untouched.
