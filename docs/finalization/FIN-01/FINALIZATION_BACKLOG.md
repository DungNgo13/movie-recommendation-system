# Prioritized Finalization Backlog — MovSug (Post FIN-01)

| Field | Value |
|---|---|
| **Audit Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Target Milestones** | M1: `2026-12-12` (Scope & Metrics Lock) · M2: `2026-12-21` (Reviewer Presentation) · M3: `2026-12-31` (Final Submission) · M4: `2027-01-21` (Defense) |

---

## Priority Legend
- **P0 (Blocker / Critical Defect)**: Breaks demo/bootstrap, introduces security flaws, or blocks mandatory graduation requirements. Target: **Before 2026-12-12**.
- **P1 (High — Rubric & Test Readiness)**: Closes major rubric gaps (`TC2.1`, `TC2.3`, `TC2.4`, `TC2.5`, `TC2.6`, `TC2.7`). Target: **Before 2026-12-21**.
- **P2 (Medium — Polish, Hygiene & Documentation Sync)**: Eliminates doc drift, cleans duplicate scripts, hardens edge cases. Target: **Before 2026-12-31**.
- **P3 (Optional / Stretch)**: Only attempt after P0–P2 are done and verified.

---

## Backlog Items

| ID | Priority | Phase | Category | Task | Concrete Evidence / Defect Reference | Acceptance Criteria |
|---|---|---|---|---|---|---|
| **FB-01** | **P0** | FIN-02 | Defect / Demo | Fix `backend/app/seed.py` (`poster_url`/`backdrop_url` → `poster_path`/`backdrop_path`) and verify clean DB seeding | `seed.py` L19–20 causes `TypeError` on `Movie(**movie_data)` | `python -m app.seed` succeeds cleanly on fresh SQLite/Postgres DB; add `test_seed.py` |
| **FB-02** | **P0** | FIN-02 | Defect / i18n | Fix duplicate `"favorites"` keys (3 occurrences) in `frontend/src/i18n/locales/{en,vi}/movies.json` | Python `object_pairs_hook` confirmed duplicate keys overwriting `toggleFavorite` | Zero duplicate JSON keys in all locale files; add automated JSON duplicate-key regression test |
| **FB-03** | **P0** | FIN-02 | DB / Migration | Fix Alembic fresh-DB bootstrap (`1780d0eefc59` only runs `alter_column` without `create_table`) or provide verified baseline init | `1780d0eefc59_initial_baseline.py` fails on empty DB | Fresh empty SQLite/Postgres DB migrates to `head` cleanly and matches ORM metadata; verified by test |
| **FB-04** | **P0** | FIN-02 | Security (`SEC-01`, `SEC-03`) | Enforce `user.status == "suspect"` block/lockout or explicit unlock policy; reject `purpose != None` (e.g., `change_password` tokens) in `get_current_user()`; make password-change token single-use (`last_password_change >= iat` check) | `auth.py` L43–78, L358–398; `auth_service.py` L49–89 | `suspect` users cannot bypass via existing JWT; `change_password` JWT cannot access `/me` and cannot be replayed after use; unit tests added |
| **FB-05** | **P0** | FIN-02 | Quality / Scope | Lock mandatory product scope & evaluation metrics before 2026-12-12 deadline; document explicit exclusion/limitation of unverified R2/large-scale TMDB/hybrid | Prompt deadline `2026-12-12` | Signed-off Scope & Metrics Commitment doc; `requirements.txt` pinned/synced with actual imports |
| **FB-06** | **P1** | FIN-03 | Testing (`TC2.5`) | Add missing backend tests for `ratings` (`test_ratings.py`, covering 404 movie check & 1–5 boundaries) and `admin_users` (`test_admin_users.py`), plus fix 4 SQLite `ResourceWarning`s in `test_watch_progress.py` | `rating_service.py` 38% cov; `admin_users.py` 39% cov | Backend coverage ≥ 80%; `ratings` & `admin_users` routers ≥ 85%; 0 `ResourceWarning`s |
| **FB-07** | **P1** | FIN-03 | Testing (`TC2.5`, `F10`) | Add frontend unit tests for `HlsPlayer.tsx` (mocking `hls.js`/`Plyr`), `FavoritesPage.tsx`, `RecommendationCard.tsx`, and `Admin*Page` smoke tests | `HlsPlayer.tsx` has 0 tests | `HlsPlayer.tsx` quality switching, Auto ABR, resume seek, cleanup covered by Vitest |
| **FB-08** | **P1** | FIN-03 | CI/CD & Ops (`TC2.6`) | Add `.github/workflows/ci.yml` (pytest, vitest, eslint, tsc, `pip-audit`/secret check), `GET /api/v1/health` (DB ping), and `Dockerfile`/`docker-compose.yml` for reproducible local/reviewer run | Currently `NOT_CONFIGURED` across CI, Docker, `/health` | GitHub Actions workflow runs cleanly; `/health` tested; Docker compose brings up API + DB + FE |
| **FB-09** | **P1** | FIN-03 | AI Log (`TC2.3`) | Create `docs/finalization/AI_USAGE_LOG.md` documenting prompts, LLM tools used, human verification, and AI bug-catch case studies (R1/R2, Phase 8E, dotenv fix) | Rubric `TC2.3` gap (currently 1/5) | Complete, verifiable AI usage log referencing actual commits and audits |
| **FB-10** | **P1** | FIN-04 | Real-User Study (`TC2.7`) | Design and run controlled user evaluation (8–15 users, task completion: browse/watch/rate/personalized rec + SUS questionnaire + recommendation usefulness Likert score) | Currently 0 real-user evaluation (`TC2.7` 0.5/5) | Collected anonymized dataset, SUS score, precision/satisfaction summary in thesis & repo |
| **FB-11** | **P1** | FIN-04 | Runtime E2E (`F09`, `F10`) | Verify real FFmpeg multi-quality HLS transcoding + browser playback locally (seeded public-domain video) + capture evidence | Live FFmpeg & browser playback currently `NOT_VERIFIED` | At least 1 real public-domain movie encoded to multi-quality HLS and verified playing in browser |
| **FB-12** | **P2** | FIN-03 | Security (`SEC-02`) | Add lightweight rate limiting on auth endpoints (`/login`, `/register`, `/forgot-password`) and 404 movie-existence checks in `add_favorite`, `upsert_rating`, `save_watch_progress` | `auth.py`, `rating_service.py`, `favorite_service.py`, `history_service.py` | Brute-force attempts throttled; invalid `movie_id` returns 404 instead of 500 FK error |
| **FB-13** | **P2** | FIN-03 | TEC & Hygiene | Remove duplicate `backend/tests/verify_live_*.py` (keep `backend/scripts/verify_live_*.py`), fix `Phase8DCollector` in `test_center` to support `phase8d_pilot_run_002`, and fix `explainer_admin.py` `"Matched genres"` to show actual user-profile intersection | Observed in `ee6b7f7` & `phase8d_collector.py` & `explainer_admin.py` L112 | TEC reports `run_002` accurately; `backend/tests/` contains only pytest files; admin explainer computes true overlap |
| **FB-14** | **P2** | FIN-04 | Docs (`TC4`, `TC2.1`) | Update `README.md`, `docs/REPORT_FACTS_SNAPSHOT.md`, `docs/PROJECT_FILE_MAP.md` to match `ee6b7f7`+ (12 tables, 16 routers, React 19, Vite 8, TEC, Phase 8) & finalize thesis chapters | Severe doc drift since `2661486` (2026-07-19) | Zero stale stats in core docs; thesis chapters match verified facts |
| **FB-15** | **P3** | Optional | Ops / Cloud | Live Cloudflare R2 verification & Playwright browser E2E suite (only if R2 credentials/time available after P0–P2) | R2 currently mocked; Playwright `NOT_CONFIGURED` | Optional live R2 smoke test or E2E Playwright spec |
