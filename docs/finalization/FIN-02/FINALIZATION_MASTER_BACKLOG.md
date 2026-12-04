# Finalization Master Backlog (FIN-01 → FIN-10) — MovSug (FIN-02 v1.1)

| Field | Value |
|---|---|
| **Document Status** | **`OWNER_APPROVED`** (`DEC-01`–`DEC-09` integrated `2026-12-02`) |
| **Roadmap Standard** | Official `FIN-01` through `FIN-10` with parallel CI/CD, R2 live verification & user-study streams |

---

## 1. University Milestones (`2026-12-12` → `2027-01-21`)

| Date | Official University / Project Milestone | Primary Phases Feeding Milestone |
|---|---|---|
| `2026-12-12` | Project objectives, project scope, and final product/metric commitment | **FIN-02**, **FIN-03** (`G1` supervisor check) |
| `2026-12-14` | Required Week 10 progress report | **FIN-04** (`Hoàng` draft, `Dũng` review) |
| `2026-12-21` | Reviewer Presentation (`Bảo vệ thử / Phản biện`) | **FIN-04**, **FIN-05** (initial cycle), **FIN-06**, **FIN-08** |
| `2026-12-28` | Required Week 12 progress report | **FIN-05**, **FIN-06**, **FIN-07** |
| `2026-12-30` | Student contribution and work allocation submission | **FIN-07** (`M02` WBS weights + verified evidence) |
| `2026-12-31` | Final thesis and supporting evidence submission | **FIN-07**, **FIN-09** |
| `2027-01-11` | Required Week 14 progress report | **FIN-09** / **FIN-10** |
| `2027-01-21` | Final Defense (`Bảo vệ khóa luận`) | **FIN-10** |

---

## 2. Prioritized Master Backlog (`FIN-02` → `FIN-10`)

| ID | Priority | Official Phase | Owner | Linked Ref | Work Item | Exit Criteria |
|---|---|---|---|---|---|---|
| **FIN2-01** | **P0** | **FIN-02/03** | Owner / Both | `DEC-01` | Supply official `.docx`/`.drawio` files into `.local/graduation-inputs/` & resolve `official_source_verification = BLOCKED_SOURCE_ACCESS` | All primary sources hashed & reconciled |
| **FIN3-01** | **P0** | **FIN-03** | `Dũng` (+ `Hoàng` KPIs/TMs) | `M01`–`M14`, `G1` | Owner & Supervisor (`TS. PHAN THỊ THỂ`) sign off commitment draft + `G1` 50% milestone confirmation before `2026-12-12` | `fin03_approval = APPROVED` |
| **FIN4-01** | **P0** | **FIN-04** | `Dũng` | `P0-01` (`DEF-01`) | **[DONE — FIN-04A]** Fix `seed.py` (`poster_path`/`backdrop_path`, idempotent summary, rollback/error propagation) + `test_seed.py` | Clean idempotent seeding verified (`backend/tests/test_seed.py`: 5/5 passed) |
| **FIN4-02** | **P0** | **FIN-04** | `Dũng` | `P0-02` (`DEF-02`, `DEC-04`) | **[PARTIAL — FIN-04A]** Implement Option A baseline reconstruction (`backend/scripts/init_db.py`, `backend/alembic/env.py`) + empty/baseline/intermediate Alembic upgrade & fail-closed verification | SQLite bootstrap & parity verified (`11/11` passed); PostgreSQL DDL compilation verified (`1/1` passed), live PostgreSQL skipped (`BLOCKED_POSTGRES_TEST_ENVIRONMENT`) |
| **FIN4-03** | **P0** | **FIN-04** | `Dũng` / `Hoàng` | `P0-03` (`DEF-03`) | **[DONE — FIN-04C]** Merge 3 duplicate `"favorites"` blocks into 1 complete 10-key object in EN/VI `movies.json` + Vitest integrity (`locales.integrity.test.ts`) & UI (`FavoritesPage.test.tsx`) | Zero duplicate locale keys (`10/10` namespaces clean); `435/435` Vitest, `lint`/`tsc`/`build` exit `0` |
| **FIN4-04** | **P0** | **FIN-04** | `Dũng` | `P0-04..07` (`DEC-05`) | **[PARTIAL — FIN-04B]** Enforce `suspect` lockout/recovery (`/unlock`, `/force-reset-password`), strict JWT `purpose` & `token_version` separation, atomic server-side single-use `PasswordChangeRequest`, configurable rate limits & `TRUSTED_PROXIES` + frontend compat | Local impl & SQLite/Vitest/TEC verified (`618` BE + `425` FE + `51` TEC pass, `86%` auth cov); PG concurrency (`BLOCKED_POSTGRES_TEST_ENVIRONMENT`) & Linux/Nginx multi-worker open for `FIN-06A` |
| **FIN4-05** | **P0** | **FIN-04** | `Dũng` | `P0-08` (**LOCAL_PASS — FIN-04C**), `P0-09` (**DONE — FIN-04A**) | **[FIN-04A: `P0-09` DONE / FIN-04C: `P0-08` LOCAL_PASS]** Split & pin `requirements.txt` + `requirements-dev.txt` + `requirements-research.txt` (**DONE** in clean venv); add `movie_lookup.py` + `404` movie existence checks (`ratings`, `favorites`, `watch_progress`, `history`) + tolerant guest merges (**LOCAL_PASS — FIN-04C**) | Clean venv build + `pip check` pass (**DONE**); `36/36` rating/favorite/watch-progress tests pass with `PRAGMA foreign_keys=ON` (`PG FK/concurrency`: `BLOCKED_POSTGRES_TEST_ENVIRONMENT` for `FIN-06A`) |
| **FIN4-06** | **P0** | **FIN-04** | `Dũng` | `P0-11` (`DEF-11`, `DEC-07`) | **[DONE — FIN-04C]** Implement grounded user & admin explanations (`user_profile.py` single source of truth, `explainer.py`, `engine.py`, `explainer_admin.py` + EN/VI `recommendation.json`, `recommendationReason.ts`, `RecommendationCard.tsx`) | `14/14` verified claims (`100.0%` grounding, `66.7%` overlap coverage), bit-for-bit ranking invariance, `79/79` recsys tests pass |
| **FIN4-07** | **P0** | **FIN-04** | `Dũng` & `Hoàng` | `P0-10` (`F09A`+`F10`) | Add `HlsPlayer.test.tsx`; execute `>=2` real local MP4 → FFmpeg HLS → browser playback samples | 2/2 real local videos verified end-to-end |
| **FIN4-08** | **P0** | **FIN-04** | `Dũng` & `Hoàng` | `P0-12` (`F09B`, `DEC-06`) | Execute **`>=2` real Cloudflare R2 direct upload → HeadObject → resolver → FFmpeg HLS → browser playback samples** + negative/cleanup checks | 2/2 real R2 live samples verified end-to-end |
| **FIN4-09** | **P1** | **FIN-04** | `Dũng` | `POST_BASELINE_ADDITION` | Add `GET /api/v1/health` (DB check), fix `test_watch_progress.py` `ResourceWarning`s, remove duplicate `backend/tests/verify_live_*.py` | Health route tested; 0 warnings; clean test dir |
| **FIN6-01** | **P0** | **FIN-06** *(Early Start w/ FIN-04)* | `Dũng` | `DEC-03`, `M12`, `G6` | **[FIN-06A READY_FOR_REMOTE_EXECUTION — CI configured & locally validated; CD deferred]** Build GitHub Actions CI/CD pipeline (4-job `.github/workflows/ci.yml`: Linux Py 3.12/3.14, PG 16 bootstrap/concurrency, Node 24 FE, TEC safe suite; CD/VPS deploy remains deferred) | Pipeline configured on branch `ci/fin-06a-linux-postgres-gates`; remote push + GitHub Actions green run pending owner authorization (`FIN-06A`); CD remains later phase |
| **FIN6-02** | **P1** | **FIN-06** | `Dũng` & `Hoàng` | `M07`, `M10`, `M11`, `G5` | Add `test_ratings.py`, `test_admin_users.py`, `@vitest/coverage-v8`, `ruff`, secret/dep scans, `Phase8DCollector` (`run_002`), API perf tests (`M10`), `Hoàng` manual business TCs | Target coverage/automation/security gates met |
| **FIN5-01** | **P0** | **FIN-05** *(Early Prep)* | `Hoàng` (coord) / `Dũng` (analysis & fix cycle) | `DEC-08`, `M08`, `TC1`, `G7` | Recruit **15 real target users** (non-classmates included), run scripted tasks + `SUS` + relevance/explanation survey, implement >=1 UI/RecSys improvement cycle & re-measure; consult >=3 stakeholders (`TC1`) | `N >= 15` (target), `SUS >= 80`, before/after metrics |
| **FIN7-01** | **P1** | **FIN-07** | `Dũng` & `Hoàng` | `M13`, `M14`, `TC2.1`, `TC2.3`, `TC4` | Complete `AI_USAGE_LOG.md` (>=5 real error catches), sync UML/`.drawio`/README/Snapshot docs, compile user manuals (`Hoàng`), finalize thesis draft (`Bao cao KLTN`) & Week 10/12/14 reports | Complete thesis & contribution evidence (`12-30`, `12-31`) |
| **FIN8-01** | **P0** | **FIN-08** | `Dũng` & `Hoàng` | `TC3`, `DEL-16` | Reviewer presentation slides, rehearsed live VPS demo (`F09A`+`F09B`+RecSys), offline backup (`2026-12-21`) | Presentation delivered; reviewer defects logged |
| **FIN9-01** | **P0** | **FIN-09** | `Dũng` & `Hoàng` | `DEL-13..15` | Contribution submission (`12-30`) + final thesis, plagiarism/reference check, & repository package (`12-31`) | Complete final submission package |
| **FIN10-01** | **P1** | **FIN-10** | `Dũng` & `Hoàng` | `TC5`, `DEL-16` | Week 14 report (`01-11`), committee access verification, defense rehearsal & Q&A sheet (`2027-01-21`) | Defense readiness confirmed |
