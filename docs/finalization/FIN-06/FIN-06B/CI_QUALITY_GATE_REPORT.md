# FIN-06B CI Quality & Security Gate Extension Report

| Field | Value |
|---|---|
| **Workflow File** | [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml) (`LOCAL-ONLY`, uncommitted on `quality/fin-06b-quality-security-gates`) |
| **Validation Status** | Validated locally via `yaml.safe_load` & Python `ast.parse` (`0` syntax/structural errors) |
| **Remote Execution** | **NOT TRIGGERED** in Track B (strictly prohibited until owner commits/pushes PR update) |

---

## 1. Preserved FIN-06A Baseline Gates & Offline Safety Controls

All **5 verified FIN-06A CI checks** (proven green in GitHub Actions `Run 47657243071`) and top-level offline isolation controls remain completely intact:
- `env`: `TEC_ALLOW_R2="false"`, `TMDB_ENABLE_LIVE_REQUESTS="false"`, `TEC_ALLOW_LOAD_TEST="false"`, `TEC_ALLOW_ZAP="false"`, ephemeral test `SECRET_KEY`.
- `backend-linux` (`Python 3.12` & `3.14` matrix): isolated venv + `pip check` + `pytest --cov=app` + `requirements-research.txt` check on `3.12`.
- `postgres-integration` (`PostgreSQL 16-alpine`): `init_db.py` (`Option A`), `validate_migration_pg.py`, `pytest -k postgres` with **`0` skipped / `0` failed JUnit XML gate**.
- `frontend-verification` (`Node 24`): `npm run lint`, `npx tsc --noEmit`, **`npx vitest run --coverage`** (newly upgraded from non-coverage test run; emits `ci-artifacts/fe-coverage/coverage-summary.json` + JUnit XML), `npm run build`.
- `tec-verification`: `python -m test_center doctor`, `run --suite all-safe`, `pytest test_center/tests/ -v`.

---

## 2. Newly Added FIN-06B Quality & Security Gates (`quality-security-gates`)

| Gate Step | Enforcement Mode | Failure / Blocking Condition | Documented Debt / Exception Policy |
|---|---|---|---|
| **1. Ruff critical logic & syntax gate** | **BLOCKING** | Any `E9`, `F63`, `F7`, or `F82` error across `backend/{app,scripts,tests}` | Strict zero-tolerance for syntax/undefined-name bugs |
| **2. Ruff full configured debt audit** | **BASELINE_REPORT** | Uploads `ruff-report.json` (`--config backend/pyproject.toml`) | Tracks legacy `871` style/modernization (`UP045`/`I001`/`W293`) findings transparently without obscuring output |
| **3. Bandit SAST gate** | **BLOCKING (HIGH + unapproved MEDIUM)** | Fails if `HIGH > 0` OR any `MEDIUM` outside `scripts/migrate_sqlite_to_pg.py` (`B608` fixed `TABLE_ORDER` FP) | New `MEDIUM`/`HIGH` findings fail CI immediately |
| **4. `pip-audit` runtime dependency check** | **BASELINE + UNEXPECTED_CVE BLOCKING** | Fails if any vulnerability appears outside the `2` documented no-upstream-fix packages (`python-jose 3.5.0` mitigated in `security.py:59`, `ecdsa 0.19.2` unused HS256) | Zero silent ignoring of future new CVEs |
| **5. `npm audit` runtime & critical gate** | **BLOCKING** | Fails if `npm audit --omit=dev --audit-level=high` OR `npm audit --audit-level=critical` reports >0 vulnerabilities | Matches post-fix `0` vulnerability baseline |
| **6. `jscpd` code duplication gate** | **BLOCKING** | Fails if duplication across `backend/app` + `frontend/src` (excl. tests) exceeds `3%` (`1.87%` current) | Prevents copy-paste drift |
| **7. `gitleaks` full-history + working-tree secret scan** | **BLOCKING** | Uses `fetch-depth: 0` (`gitleaks 8.30.1`); fails on any leak outside documented commit-SHA false positives in `docs/finalization/FIN-02/scope_matrix.csv` | Scans full commit history and active files |

All generated JSON/coverage artifacts are collected by `actions/upload-artifact@v4` under `quality-security-gate-artifacts`.
