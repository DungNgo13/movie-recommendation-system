# FIN-01 Executive Summary — MovSug Repository Audit & Baseline Verification

| Field | Value |
|---|---|
| **Audit Phase** | FIN-01 — Repository Audit, Baseline Verification & Rubric Gap Analysis |
| **Execution Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` (`main`) |
| **TEC Baseline Run ID** | `tec-20261201-130128-ee6b7f7` |
| **FIN-01 Verdict** | **PARTIAL** (Offline test baseline & code architecture verified `PASS`; critical runtime/demo/security defects and graduation rubric gaps require remediation before `2026-12-12` / `2026-12-21`) |

---

## 1. Verified Baseline State

1. **Automated Test Baseline (`EXECUTED`, exact match with prior `d7af693` report)**:
   - Backend (`pytest`): **583 / 583 passed** (0 failed, 0 skipped), **75% statement coverage** (8,949 statements, 2,197 missed).
   - Frontend (`vitest`): **418 / 418 passed** across 23 files (0 failed, 0 skipped).
   - TEC Self-Tests (`pytest test_center/tests/`): **51 / 51 passed** in 0.61s.
   - Combined Verified Tests: **1,052 / 1,052 passed**.
   - Frontend Lint & Types: **ESLint 0 errors / 0 warnings** (100 files); **`tsc --noEmit` 0 errors**.
2. **Git & Codebase Scale**:
   - **246 total commits** (`71` commits since `2026-10-05` across `6` active ISO weeks `W43–W48`) by a single developer (`DungNgo13` / `Đình Dũng`, `lekimhanu8@gmail.com`), 1 PR merge (`#1`).
   - Application footprint: ~**36.9k app LOC** (`backend/app` 23,285 + `frontend/src` 13,606) + ~**17.9k test LOC** (`backend/tests` 12,807 + `frontend/src` tests 5,086) + **6,635 LOC** in `test_center/`.
   - **12 database tables**, **16 FastAPI routers**, **8 Alembic migrations**, **15 frontend pages** (+ 2 page tests), **27 components**.

---

## 2. Critical Defects & Blockers Identified

1. **`backend/app/seed.py` Crashes (`TypeError`)**: Passes `poster_url` / `backdrop_url` instead of `poster_path` / `backdrop_path`. Clean demo database seeding will fail until fixed.
2. **Alembic Initial Migration Broken on Empty DB**: `1780d0eefc59_initial_baseline.py` executes `batch_alter_table` on pre-existing tables without `op.create_table(...)`. `alembic upgrade head` cannot bootstrap a blank database.
3. **Duplicate `"favorites"` Keys in i18n JSON**: `frontend/src/i18n/locales/en/movies.json` and `vi/movies.json` each define `"favorites"` 3 times, silently overwriting nested translation keys (`toggleFavorite`, etc.).
4. **Auth Security Gaps (`SEC-01`, `SEC-02`, `SEC-03`)**:
   - `user.status == "suspect"` is never checked in `authenticate_user()` or `get_current_user()`.
   - `change_password` confirmation JWT lacks single-use invalidation AND is accepted by `get_current_user()` as an API bearer token (`purpose` not checked).
   - No rate limiting on `/auth/login`, `/register`, `/forgot-password`.
5. **Test & Collector Blind Spots**:
   - **Zero dedicated backend tests** for `ratings` (`rating_service.py` 38% cov) and `admin_users` (39% cov); invalid `movie_id` in `ratings`/`favorites`/`watch_progress` lacks 404 check.
   - **Zero frontend tests** for `HlsPlayer.tsx` (F10 playback unverified) and 12/15 frontend pages.
   - `test_center` `Phase8DCollector` hardcodes failed `run_001` (`backend/reports/phase8d_pilot/`) instead of successful `run_002` (`backend/reports/phase8d_pilot_run_002/`).
   - Duplicate `verify_live_*.py` scripts exist in both `backend/tests/` and `backend/scripts/` due to merge `ee6b7f7`.

---

## 3. Missing Graduation Deliverables & Readiness Gaps

- **Real-User Experiment (`TC2.7`)**: 0 user-study records (only offline MovieLens evaluation exists).
- **CI/CD & Containerization (`TC2.6`)**: No `.github/workflows/`, no `Dockerfile`/`docker-compose.yml`, no `/health` endpoint.
- **Python Quality/Security Tooling (`TC2.4`)**: `ruff`, `mypy`, `bandit`, `pip-audit`, `gitleaks`, `@vitest/coverage-v8`, and Playwright are all `NOT_CONFIGURED`. 14/15 `requirements.txt` packages unpinned.
- **Responsible AI Log (`TC2.3`)**: Absent.
- **Updated Documentation & Thesis (`TC2.1`, `TC4`)**: `README.md` / `REPORT_FACTS_SNAPSHOT.md` are ~4.5 months behind actual code; no thesis document or official `.docx` rubric found in repo.

---

## 4. Recommended Scope Decision (For `2026-12-12` Lock)

- **Mandatory Core Product Scope**:
  1. Web platform core (F01–F06) with security fixes (`SEC-01`/`SEC-03`), working `seed.py`, clean Alembic DB bootstrap, and fixed i18n keys.
  2. Personalized Recommendation Engine (F07–F08): `TF-IDF v1.1` (with R1/R2/R3 fixes + optional MMR re-ranking) + grounded explanations + Admin Recsys Explainer + Offline MovieLens ablation & Phase 8D.6 live TMDB enrichment workflow (`d7af693`).
  3. Local Multi-Quality FFmpeg HLS Streaming & Playback (F09–F10 local path) verified end-to-end in browser with `HlsPlayer` tests.
  4. Engineering & Academic Evidence: GitHub Actions CI + `/health` + `AI_USAGE_LOG.md` + Small Controlled User Study (SUS + relevance survey) + Updated Architecture/Thesis Docs.
- **Optional / Non-Blocking Scope (Mark as Research Extension / Optional Infra)**:
  1. Large-scale MovieLens TMDB enrichment (9,742 movies) — keep as future work due to 4 RPS / ~19.5k-request budget & 1996–2018 temporal mismatch.
  2. Semantic Embeddings (`all-MiniLM` / `multilingual`) — present as an investigated research extension explaining *why* TF-IDF outperformed sparse-metadata embeddings (`NDCG@10`: `0.00715` vs `0.00493`) rather than forcing it as production default.
  3. Live Cloudflare R2 upload runtime — keep unit-tested (`test_admin_uploads.py`, `test_r2_storage_service.py`), demonstrate local storage/HLS reliably in defense unless live R2 bucket validation is separately completed.

---

## 5. Artifact Index (`docs/finalization/FIN-01/`)

- [REPOSITORY_AUDIT.md](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/REPOSITORY_AUDIT.md)
- [GIT_HISTORY_AUDIT.md](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/GIT_HISTORY_AUDIT.md)
- [FEATURE_ACCEPTANCE_MATRIX.md](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/FEATURE_ACCEPTANCE_MATRIX.md)
- [TEC_BASELINE_REPORT.md](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/TEC_BASELINE_REPORT.md)
- [QUALITY_SECURITY_GAP_REPORT.md](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/QUALITY_SECURITY_GAP_REPORT.md)
- [RECOMMENDATION_EVIDENCE_AUDIT.md](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/RECOMMENDATION_EVIDENCE_AUDIT.md)
- [RUBRIC_GAP_MATRIX.md](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/RUBRIC_GAP_MATRIX.md)
- [FINALIZATION_BACKLOG.md](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/FINALIZATION_BACKLOG.md)
- [feature_status.csv](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/feature_status.csv)
- [rubric_gap_matrix.csv](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/rubric_gap_matrix.csv)
- [defect_register.csv](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/defect_register.csv)
- [baseline_summary.json](file:///d:/TLTN/movie-recommendation-system/docs/finalization/FIN-01/baseline_summary.json)
