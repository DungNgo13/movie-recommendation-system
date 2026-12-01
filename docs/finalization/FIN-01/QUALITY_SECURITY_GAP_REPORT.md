# Quality & Security Gap Report — MovSug Finalization (FIN-01)

| Field | Value |
|---|---|
| **Audit Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Constraint** | No tools were installed and no source code was modified during FIN-01 |

---

## 1. Quality, CI/CD & Testing Tool Readiness

| Capability | Status | Execution Result / Evidence | Gaps / Notes |
|---|---|---|---|
| **Python Lint (`ruff` / `flake8`)** | `NOT_CONFIGURED` | Checked `PATH` and `backend/.venv/Scripts/`: both `False`; no `ruff.toml` or `pyproject.toml` | No Python static linter or style check configured |
| **Python Type Checking (`mypy`)** | `NOT_CONFIGURED` | Not installed (`PATH=False`, `VENV=False`); no `mypy.ini` | Type annotations in FastAPI/services are unchecked statically |
| **Frontend ESLint (`eslint`)** | `EXECUTED` | `npx eslint .` exited `0`; JSON output: **100 files checked, 0 errors, 0 warnings** ([eslint.config.js](file:///d:/TLTN/movie-recommendation-system/frontend/eslint.config.js)) | Clean |
| **TypeScript Type Check (`tsc`)** | `EXECUTED` | `npx tsc --noEmit` exited `0` (0 errors) | Clean |
| **Backend Coverage (`pytest-cov`)** | `EXECUTED` | `pytest --cov=app`: **8,949 statements, 2,197 missed, 75% total** (`pytest-cov 7.1.0` installed in `backend/.venv`) | Critical low-coverage modules: `rating_service.py` (38%), `admin_users.py` (39%), `avatar_service.py` (46%), `movie_assets.py` (58%), `admin_recommendations.py` (59%), `mail_service.py` (60%), `admin_service.py` (64%), `favorite_service.py` (65%), `hls_service.py` (67%) |
| **Frontend Coverage (`@vitest/coverage-v8`)** | `NOT_CONFIGURED` | Checked `frontend/node_modules/@vitest/coverage-v8` and `coverage-istanbul`: both `False` | `vitest run --coverage` cannot produce metrics without installing coverage provider; notably **12/15 pages and `HlsPlayer.tsx` have 0 tests** |
| **Secret Scanning (`gitleaks` / `detect-secrets`)** | `NOT_CONFIGURED` *(tool missing)*; manual `git grep` `EXECUTED` | Neither `gitleaks` nor `detect-secrets` installed; `git grep` across tracked files found **0 real secrets** (only 2 test fixture strings in `test_tmdb_client.py`); `git ls-files *.env` empty; `.gitignore` ignores `.env` & `.env.*` | Install/enable CI secret scanning |
| **Python Security/Dep Scanning (`bandit`, `pip-audit`, `safety`)** | `NOT_CONFIGURED` | Checked `PATH` and `backend/.venv`: all `False` | No SAST or Python CVE dependency scan |
| **Frontend Dependency Scanning (`npm audit`)** | `NOT_VERIFIED` | `npm audit` requires registry network access; not executed in offline audit (`package-lock.json` present) | Verify during CI setup |
| **Code Duplication Analysis** | `NOT_CONFIGURED` | No `jscpd` / `pylint` duplicate detector configured | Manual audit noted duplicate `verify_live_*.py` scripts in `backend/tests/` & `backend/scripts/`, and overlapping `history.py` vs `watch_progress.py` |
| **End-to-End Testing (`playwright` / `cypress`)** | `NOT_CONFIGURED` | No `@playwright/test` in `frontend/package.json`; 0 `*.spec.*` / `*.e2e.*` files in repo (global Python has `playwright 1.65.2`, unused) | Zero browser E2E smoke tests for auth, playback, admin upload, or recommendation UI |
| **GitHub Actions CI/CD** | `NOT_CONFIGURED` | No `.github/workflows/` directory | No automated test, lint, build, or security pipeline |
| **Deployment & Health Check** | `PARTIAL` (`CODE_PRESENT`, runtime `NOT_VERIFIED`) | [docs/deployment.md](file:///d:/TLTN/movie-recommendation-system/docs/deployment.md) defines Nginx + systemd; `main.py` has `GET /` welcome route (`{"message": "Welcome to Mov-Sug API"}`), **no `/health` or DB readiness probe** | No `/health` endpoint checking DB connectivity / Alembic state; no Dockerfile |

---

## 2. Security & Integrity Findings (Direct Code Inspection)

| ID | Severity | Area | Evidence | Finding |
|---|---|---|---|---|
| **SEC-01** | **HIGH** | Auth / Account Status | [auth.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/auth.py#L43-L91), [auth_service.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/auth_service.py#L49-L89) | `record_login_failure()` sets `user.status = "suspect"` after 5 failures, **but `authenticate_user()` and `get_current_user()` never check `user.status`**, allowing `suspect` accounts to log in and use APIs normally. |
| **SEC-02** | **HIGH** | Auth / Brute Force | [auth.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/auth.py#L196-L292) | **No rate limiting** on `/login`, `/register`, `/forgot-password`, `/reset-password`. |
| **SEC-03** | **MEDIUM** | Password Change JWT | [auth.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/auth.py#L342-L398) | `/change-password-confirm` accepts a 15-minute JWT embedding `new_hash` with **no single-use `jti`/nonce tracking**, making it replayable until expiry (`exp`). Uses the same `SECRET_KEY` as session JWTs (`purpose` claim prevents session misuse on `/me`? Wait: `get_current_user` does NOT reject tokens with `purpose == "change_password"` — a password-change confirmation token ALSO authenticates on `get_current_user`!). |
| **SEC-04** | **MEDIUM** | Upload / Magic Bytes | `movie_asset_service.py`, `upload_session_service.py` | Extension/MIME check on upload without server-side magic-byte inspection on local image/video uploads. |
| **SEC-05** | **LOW** | Dotenv Loading | [mail_service.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/mail_service.py#L23) | `mail_service.py` still calls `load_dotenv()` without an explicit path (mitigated when imported via `main.py` which loads `backend/.env` first, but fragile if imported standalone). |
| **SEC-06** | **PASS** | Secrets & CORS | [security.py](file:///d:/TLTN/movie-recommendation-system/backend/app/core/security.py#L11-L17), [main.py](file:///d:/TLTN/movie-recommendation-system/backend/app/main.py#L97-L106) | `SECRET_KEY` has no hardcoded fallback (raises `RuntimeError` if unset); bcrypt password hashing; CORS is env-driven (`CORS_ORIGINS`), not wildcard `*`; `.env` files are gitignored and untracked. |

> [!IMPORTANT]
> **Extra Finding in SEC-03 verified directly in [auth.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/auth.py#L43-L78)**: `get_current_user()` checks `decode_access_token(token)` and `payload.get("sub")` without checking `payload.get("purpose")`, so a short-lived `change_password` email token is also accepted as a bearer token by protected endpoints!
