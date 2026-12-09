# FIN-06B CI Quality & Security Gate Extension Report

| Field | Value |
|---|---|
| **Workflow File** | [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml) (`quality/fin-06b-quality-security-gates`, pushed at `87a4b33e8affca12cfae75da0561bed410724342`) |
| **Validation Status** | Validated locally via `yaml.safe_load` & Python `ast.parse` (`0` syntax/structural errors) |
| **Remote Execution** | **Executed on GitHub Actions** (`Run 47763887772` on `87a4b33e` — see [QUALITY_REMOTE_CI_VERIFICATION.md](QUALITY_REMOTE_CI_VERIFICATION.md)) |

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
| **2. Ruff full configured debt audit + ceiling** | **BASELINE + REGRESSION BLOCKING** | Uploads `ruff-report.json` (`--config backend/pyproject.toml`) and **FAILS** if total exceeds `871` baseline ceiling | Tracks legacy `871` style/modernization (`UP045`/`I001`/`W293`) findings while preventing new lint debt growth |
| **3. Bandit SAST gate** | **BLOCKING (HIGH + unapproved MEDIUM)** | Fails if `HIGH > 0` OR any `MEDIUM` outside `scripts/migrate_sqlite_to_pg.py` (`B608` over `6`-table fixed `TABLE_ORDER` FP) | New `MEDIUM`/`HIGH` findings fail CI immediately |
| **4. `npm audit` runtime & critical gate** | **BLOCKING** | Fails if `npm audit --omit=dev --audit-level=high` OR `npm audit --audit-level=critical` reports `> 0` vulnerabilities | Matches post-fix `0` vulnerability baseline |
| **5. `jscpd` code duplication gate** | **BLOCKING** | Fails if duplication across `backend/app` + `frontend/src` (excl. tests) exceeds `3%` (`1.87%` current) | Prevents copy-paste drift |
| **6. `gitleaks` full-history + working-tree secret scan** | **BLOCKING** | Uses `fetch-depth: 0` (`gitleaks 8.30.1`); fails on any leak outside documented commit-SHA false positives in `docs/finalization/FIN-02/scope_matrix.csv` | Scans full commit history and active files |
| **7. `pip-audit` runtime dependency gate** | **BLOCKING PENDING OWNER DECISION** | Runs **last** (`--desc on`) without any allowlist suppression; exits `1` transparently due to unapproved `EXP-FIN06B-01` & `EXP-FIN06B-02` (`python-jose`, `ecdsa`) | **Zero unauthorized exception bypasses**; remains blocking until owner approves exceptions or authorizes `PyJWT` migration |

All generated JSON/coverage artifacts are collected by `actions/upload-artifact@v4` under `quality-security-gate-artifacts`.
