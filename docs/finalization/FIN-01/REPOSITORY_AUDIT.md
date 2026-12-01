# Repository Audit — MovSug Finalization (FIN-01)

| Field | Value |
|---|---|
| **Audit Phase** | FIN-01 — Repository Audit, Baseline Verification & Rubric Gap Analysis |
| **Audit Date** | 2026-12-01 (UTC+7) |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` (`ee6b7f7`) |
| **Branch** | `main` (up to date with `origin/main`) |
| **Working Tree at Audit Start** | Clean (no modified, staged, or untracked files) |
| **Audit Mode** | Read-only code/artifact audit + offline TEC execution |

---

## 1. Repository Structure & Verified Scale

Measured directly across tracked/workspace source directories (excluding `.venv`, `venv`, `node_modules`, `__pycache__`, `dist`, and generated `reports/`):

| Component | File Count | Line Count (LOC) | Notes |
|---|---:|---:|---|
| `backend/app/` (`.py`) | 106 | 23,285 | Application + recommendation engine + evaluation framework |
| `backend/tests/` (`.py`) | 35 | 12,807 | 32 `test_*.py` suites + `__init__.py` + 2 duplicate `verify_live_*.py` scripts |
| `backend/scripts/` (`.py`) | 12 | 1,561 | Migration, R2 check/cleanup, importers, manual TMDB verification scripts |
| `frontend/src/` app (`.ts/.tsx/.css`) | 75 | 13,606 | 17 pages, 27 components, services, hooks, theme, i18n, utils |
| `frontend/src/` tests (`.test.*`, `test/`) | 25 | 5,086 | 23 Vitest test files + `fakeXhr.ts` + `setup.ts` |
| `test_center/` (`.py`) | 33 | 6,635 | CLI, collectors, parsers, regression analyzer, HTML/MD/JSON reporters, 7 self-test files |
| `docs/` | 64+ `.md` | — | Includes `docs/audit/` (64 markdown audit/phase reports), `docs/deployment.md`, `docs/FINAL_PROJECT_AUDIT.md`, etc. |
| `backend/alembic/versions/` | 8 | — | Linear migration chain (`1780d0eefc59` → `a1e5c7b9d3f2` / check head) |

### Key Architecture Inventory (Verified at `ee6b7f7`)

- **Backend**: FastAPI `0.139.0` + SQLAlchemy `2.0.51` + Pydantic `2.13.4` + Alembic `1.18.5` running on Python `3.14.3` (`backend/.venv`).
- **Database Models (12 tables in `Base.metadata.tables`)**:
  `users`, `movies`, `ratings`, `user_favorites`, `watch_history`, `admin_audit_logs`, `movie_assets`, `upload_sessions`, `metadata_enrichment_jobs`, `metadata_candidates`, `metadata_review_events`, `metadata_field_provenances`.
- **FastAPI Routers (16 included in `backend/app/main.py`)**:
  `movies`, `auth`, `favorites`, `history`, `watch_progress`, `ratings`, `recommendations`, `admin_users`, `admin_dashboard`, `admin_logs`, `admin_recommendations`, `users`, `movie_assets`, `admin_uploads`, `admin_movie_source`, `admin_metadata_enrichment`.
- **Frontend**: React `19.2.4`, TypeScript `~5.9.3`, Vite `8.0.1`, `hls.js ^1.6.15`, `plyr ^3.8.4`, `i18next ^26.3.6`, Vitest `4.1.1`.
  - **Pages (17)**: `HomePage`, `MovieDetailPage`, `FavoritesPage`, `LoginPage`, `RegisterPage`, `ForgotPasswordPage`, `ResetPasswordPage`, `ProfilePage`, `ConfirmPasswordChangePage`, `AdminDashboardPage`, `AdminMoviesPage`, `AdminUsersPage`, `AdminAuditLogsPage`, `AdminSecurityAuditPage`, `RecsysMonitorPage`. (Note: 15 `.tsx` page files + 2 page test files = 17 `.tsx` files in `frontend/src/pages/`.)
  - **Components (27 `.tsx` non-test files)**: including `Navbar`, `SiteFooter`, `HlsPlayer`, `MovieCard`, `RecommendationCard`, `ContinueWatchingCard`, `FavoriteHeart`, `StarRating`, `MetadataEnrichmentPanel`, `MovieForm`, `MovieTable`, `R2DirectUpload`, etc.

---

## 2. Environment, Workflow & Deployment Configuration

| Area | Status | Evidence | Observations / Gaps |
|---|---|---|---|
| **CI/CD (`.github/workflows/`)** | `NOT_CONFIGURED` | No `.github/` directory exists | No automated CI checks on push/PR |
| **Containerization (`Dockerfile`, `docker-compose.yml`)** | `NOT_CONFIGURED` | Root file scan | Deployment assumes manual Ubuntu + systemd + Nginx |
| **Deployment Documentation** | `CODE_PRESENT` | [docs/deployment.md](file:///d:/TLTN/movie-recommendation-system/docs/deployment.md) | Documents Nginx reverse proxy, `laetus-backend.service`, `tltn.laetus.io.vn` / `api.laetus.io.vn`; production runtime `NOT_VERIFIED` in audit |
| **Local Python Environments** | `CODE_PRESENT` | `.venv/`, `backend/.venv/`, `backend/venv/` | Three virtualenvs exist on disk; `backend/.venv` is used by TEC (`pytest 9.1.1`, `pytest-cov 7.1.0`), while system PATH `python` has `pytest 9.0.2` |
| **Local SQLite Files** | `CODE_PRESENT` | `backend/test.db` (241,664 bytes, 2026-07-17), root `test.db` (0 bytes, 2026-11-04), `backend/app.db` (0 bytes) | Dev/test artifacts only; `.gitignore` ignores `*.db` |
| **Environment Secret Protection** | `EXECUTED` | `.gitignore` lines 24–27; `git ls-files --cached` | `.env` and `.env.*` ignored; `backend/.env` and `frontend/.env*` are untracked |
| **Dependency Pinning** | `PARTIAL` | [backend/requirements.txt](file:///d:/TLTN/movie-recommendation-system/backend/requirements.txt), [frontend/package-lock.json](file:///d:/TLTN/movie-recommendation-system/frontend/package-lock.json) | 14 of 15 packages in `requirements.txt` are unpinned (only `boto3==1.43.118` pinned); optional ML/test packages (`numpy`, `onnxruntime`, `huggingface_hub`, `tokenizers`, `pytest-cov`) are installed in `backend/.venv` but missing from `requirements.txt` |

---

## 3. Repository Hygiene & Documentation Findings

1. **Duplicate Verification Scripts in `ee6b7f7`**:
   Merge commit `ee6b7f7` merged `d7af693` (where `verify_live_tmdb.py` and `verify_live_enrichment_workflow.py` were moved to `backend/scripts/`) with `origin/main` (`ab22ba1`, where they were added under `backend/tests/`). Consequently, identical copies exist in both `backend/scripts/` and `backend/tests/` (`CODE_PRESENT`). They do not match `test_*.py`, so pytest collects 0 tests from them (`EXECUTED`).
2. **Severe Documentation Drift in Core Project Docs**:
   - [README.md](file:///d:/TLTN/movie-recommendation-system/README.md) & [docs/REPORT_FACTS_SNAPSHOT.md](file:///d:/TLTN/movie-recommendation-system/docs/REPORT_FACTS_SNAPSHOT.md) still reflect July 2026 (`2661486`): claim React 18 (actual 19.2.4), 5 migrations (actual 8), 7 tables (actual 12), 14 routers (actual 16), 176 backend / 271 frontend tests (actual 583 / 418), and omit Phase 8A–8D / R2 / TEC features.
3. **Database Bootstrap & Seed Defects (`CRITICAL`)**:
   - [backend/app/seed.py](file:///d:/TLTN/movie-recommendation-system/backend/app/seed.py#L19-L20): Uses `poster_url` and `backdrop_url`, whereas `Movie` model defines `poster_path` and `backdrop_path`. Running `seed.py` raises `TypeError` (`CODE_PRESENT` confirmed by direct inspection; not executed against prod DB).
   - [backend/alembic/versions/1780d0eefc59_initial_baseline.py](file:///d:/TLTN/movie-recommendation-system/backend/alembic/versions/1780d0eefc59_initial_baseline.py): Performs `batch_alter_table` on pre-existing tables without `op.create_table(...)`. A blank database cannot be initialized via `alembic upgrade head` alone while `Base.metadata.create_all()` is commented out in `main.py`.
4. **Missing Graduation Deliverables in Repository**:
   - No thesis/graduation report `.docx`/`.pdf` or structured `docs/thesis/` chapters found in repo.
   - No HCMUTE grading rubric document (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) in workspace.
   - No `AI Usage Log` documenting responsible LLM usage.
   - No `User Study` / real-user experiment protocol or dataset.
