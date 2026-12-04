# FIN-06A GitHub Actions CI Workflow Evidence

- **Date**: `2026-12-04`
- **Workflow File**: [ci.yml](../../../../.github/workflows/ci.yml)
- **Target Isolation Branch**: `ci/fin-06a-linux-postgres-gates` (from `b71b8bec27f323aae1f69ac5e65cf0fe4c56d0e2`)
- **Configuration Status**: `WORKFLOW_CONFIGURED`, `WORKFLOW_VALIDATED_LOCALLY`
- **Remote Execution Status**: `REMOTE_RUN_PENDING` *(Requires explicit owner authorization to commit, push branch, and trigger GitHub Actions)*

---

## 1. Workflow Triggers, Security Controls & Safety Guarantees

- **Events**: `push` (`main`, `ci/**`), `pull_request` (`main`), `workflow_dispatch`. Does **not** use `pull_request_target`, eliminating untrusted PR secret-exposure risk.
- **Permissions**: Explicit minimal top-level `permissions: contents: read`.
- **Concurrency**: `group: ${{ github.workflow }}-${{ github.ref }}`, `cancel-in-progress: true`.
- **Timeouts**: Bounded per job (`20` min backend/postgres/tec, `15` min frontend).
- **Secrets & External Services Isolation**:
  - Uses synthetic CI-only `SECRET_KEY: "ci-ephemeral-non-production-secret-key-for-automated-tests-only-0001"` and disposable PostgreSQL password `ci_only_disposable_password` on local container `127.0.0.1:5432/movsug_ci_test`.
  - Sets `TMDB_ENABLE_LIVE_REQUESTS="false"`, `TEC_ALLOW_R2="false"`, `TEC_ALLOW_LOAD_TEST="false"`, `TEC_ALLOW_ZAP="false"`.
  - Zero production `DATABASE_URL`, zero `.env` uploads, zero R2/SMTP/TMDB/VPS credentials.

---

## 2. Artifact Upload Policy

Each job uploads CI evidence to GitHub Actions artifacts via `actions/upload-artifact@v4` while strictly excluding `.env` files, private academic inputs, and user PII dumps:
- `backend-linux-py3.12` / `backend-linux-py3.14`: JUnit XML (`backend-junit-py*.xml`), Cobertura XML (`backend-coverage-py*.xml`), `pip-freeze-py*.txt`, `pip-freeze-research-py3.12.txt`.
- `postgres-integration-artifacts`: `pg-init-db-report.json`, `postgres-junit.xml`, `pip-freeze-postgres-py3.12.txt`.
- `frontend-verification-artifacts`: `frontend-junit.xml`, `frontend-build.log`.
- `tec-verification-artifacts`: `test_center/reports/`, `tec-selftests-junit.xml`.

---

## 3. Execution State Distinction (Zero Fabricated Remote Evidence)

| Gate Stage | State | Evidence / Notes |
| :--- | :--- | :--- |
| **Workflow Configured** | **YES** (`WORKFLOW_CONFIGURED`) | [ci.yml](../../../../.github/workflows/ci.yml) written with all 4 mandatory jobs (`backend-linux`, `postgres-integration`, `frontend-verification`, `tec-verification`) |
| **Workflow Validated Locally** | **YES** (`WORKFLOW_VALIDATED_LOCALLY`) | `yaml.safe_load` + structural & secret-boundary checks pass; isolated `app.main` import pass; `pip check` clean; `REQUIRE_POSTGRES_TESTS=1` confirmed to fail hard on all 11 PG tests locally; local BE `640 passed, 11 skipped`, FE `435/435`, TEC `tec-20261204-051357-b71b8be` (`51/51` self-tests) pass |
| **Remote Run Executed** | **PENDING** (`REMOTE_RUN_PENDING`) | **Run URL / Run ID / Attempt**: `N/A — awaiting owner commit & push authorization` |
| **CD / VPS Deployment** | **NOT STARTED** | Out of scope for FIN-06A |

---

## 4. Exact Owner Authorization Commands to Execute Remote CI

When the project owner is ready to commit and trigger GitHub Actions on `origin`:

```bash
# 1. Inspect staged/untracked FIN-06A files on ci/fin-06a-linux-postgres-gates
git status

# 2. Commit cleanly per PROJECT_RULES.md
git add .github/workflows/ci.yml \
  backend/tests/test_postgres_integration.py \
  backend/tests/test_db_bootstrap.py \
  backend/tests/test_auth_security.py \
  backend/tests/test_tmdb_dotenv_loading.py \
  docs/finalization/FIN-02/FINALIZATION_MASTER_BACKLOG.md \
  docs/finalization/FIN-06/FIN-06A/
git commit -m "ci: add FIN-06A Linux CI workflow and PostgreSQL integration suite"

# 3. Push branch and inspect GitHub Actions run in repository UI / gh CLI
git push -u origin ci/fin-06a-linux-postgres-gates
```

After the remote workflow finishes on GitHub Actions, record the real **Workflow Run URL**, **Run ID**, **Branch**, **Commit SHA**, **Attempt Number**, and download `pg-init-db-report.json` / JUnit XML / `pip-freeze*.txt` to upgrade FIN-06A from `READY_FOR_REMOTE_EXECUTION` to `REMOTE_RUN_PASSED` (`PASS`).
