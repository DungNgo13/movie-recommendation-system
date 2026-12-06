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
| **FIN4-02** | **P0** | **FIN-04** | `Dũng` | `P0-02` (`DEF-02`, `DEC-04`) | **[DONE (CI / PG 16 Verified) — FIN-06A]** Option A baseline reconstruction (`init_db.py`, `alembic/env.py`), upgrade/downgrade cycle (`validate_migration_pg.py`), & fail-closed verification | Verified on live `postgres:16-alpine` (CI Run `47476838078`): `init_db.py` `VALID_HEAD` (`c9f1d4e8a723`, `13` tables, `0` drift), `validate_migration_pg.py` `RESULT: PASS`, `21/21` `-k postgres` tests PASS (`0` skipped) |
| **FIN4-03** | **P0** | **FIN-04** | `Dũng` / `Hoàng` | `P0-03` (`DEF-03`) | **[DONE — FIN-04C]** Merge 3 duplicate `"favorites"` blocks into 1 complete 10-key object in EN/VI `movies.json` + Vitest integrity (`locales.integrity.test.ts`) & UI (`FavoritesPage.test.tsx`) | Zero duplicate locale keys (`10/10` namespaces clean); `435/435` Vitest, `lint`/`tsc`/`build` exit `0` |
| **FIN4-04** | **P0** | **FIN-04** | `Dũng` | `P0-04..07` (`DEC-05`) | **[PARTIAL (`P0-04/05/06` PG Concurrency PASS; `P0-07` Multi-Worker Open) — FIN-04B-R1 / FIN-06A]** Suspect lockout, JWT separation, single-use `PasswordChangeRequest`, canonical lock order + atomic conditional `record_login_success` (`DEF-PG-RACE-01..04`) | SQLite (`643` BE + `435` FE + `51` TEC) & live PostgreSQL 16 concurrency/cross-op recovery (`21/21` `-k postgres` PASS, CI Run `47476838078`) verified; `P0-07` Nginx/multi-worker runtime check open for VPS/CD |
| **FIN4-05** | **P0** | **FIN-04** | `Dũng` | `P0-08` (**PASS CI PG16**), `P0-09` (**PASS Linux CI; VPS Uninspected**) | **[FIN-06A Verified CI]** Pinned `requirements*.txt` (`3.12` incl. research + `3.14`), `movie_lookup.py` `404` guards + tolerant guest merges tested on SQLite & live PostgreSQL 16 | Ubuntu CI `3.12`/`3.14` `pip check` + full pytest pass & `test_postgres_p008_fk_404_and_guest_merge` PASS on PG 16 (CI Run `47476838078`); live VPS runtime version remains open |
| **FIN4-06** | **P0** | **FIN-04** | `Dũng` | `P0-11` (`DEF-11`, `DEC-07`) | **[DONE — FIN-04C]** Implement grounded user & admin explanations (`user_profile.py` single source of truth, `explainer.py`, `engine.py`, `explainer_admin.py` + EN/VI `recommendation.json`, `recommendationReason.ts`, `RecommendationCard.tsx`) | `14/14` verified claims (`100.0%` grounding, `66.7%` overlap coverage), bit-for-bit ranking invariance, `79/79` recsys tests pass |
| **FIN4-07** | **P0** | **FIN-04** | `Dũng` & `Hoàng` | `P0-10` (`F09A`+`F10`) | **[DONE — FIN-04D1]** Fix streaming/player defects (`DEF-HLS-DEVPROXY-01`, `DEF-HLS-MIME-01`, `DEF-HLS-EXT-01`, `DEF-HLS-EMPTY-01`, `DEF-HLS-VERIFY-01`, `DEF-HLS-UPSCALE-FB-01`, `DEF-HLS-PLAYER-UI-01`, `DEF-HLS-ABR-STORAGE-01`, `DEF-HLS-MANIFEST-RETRY-01`), add `HlsPlayer.test.tsx` (`12`) & `test_local_video_streaming.py` (`11`), execute `2/2` real local MP4 -> FFmpeg HLS -> Chrome `158` playback/ABR/resume E2E | `2/2` real local samples + Chrome ABR (`2200->550 kbps`) + resume (`Δ=0.38s/0.379s <= 5s`) + `654` BE / `447` FE / `51` TEC pass (`tec-20261205-080856-a2bb288`) |
| **FIN4-08** | **P0** | **FIN-04** | `Dũng` & `Hoàng` | `P0-12` (`F09B`, `DEC-06`) | **[DONE — FIN-04D2 / FIN-04D2-R1]** Following initial `BLOCKED_R2_CORS_CONFIGURATION` (`4/25`) and owner CORS confirmation on `movsug-media-test`, completed `2/2` Chrome presigned `PUT` + `HeadObject` + `GetObject` SHA-256 + real FFmpeg + Chrome `158` playback/ABR (`480p->360p`)/resume (`Δ=0.943s/0.863s`), fixed `DEF-R2-ENCODE-BTN-01` (`MovieForm.tsx` + 2 tests), rejected `R2-NEGATIVE-01` (`422 upload_verification_failed`), & cleaned all objects (`18/25` cumulative S3 attempts, `0` leftovers) ([FIN04D2R1_EXECUTIVE_SUMMARY.md](../FIN-04/FIN-04D/FIN04D2R1_EXECUTIVE_SUMMARY.md), [R2_LIVE_E2E_VERIFICATION.md](../FIN-04/FIN-04D/R2_LIVE_E2E_VERIFICATION.md)) | `2/2` live R2 E2E + `1` negative rejection + exact cleanup verified (`1,154` offline tests pass, `tec-20261206-132156-fa22256`) |
| **FIN4-09** | **P1** | **FIN-04** | `Dũng` | `POST_BASELINE_ADDITION` | Add `GET /api/v1/health` (DB check), fix `test_watch_progress.py` `ResourceWarning`s, remove duplicate `backend/tests/verify_live_*.py` | Health route tested; 0 warnings; clean test dir |
| **FIN6-01** | **P0** | **FIN-06** *(Early Start w/ FIN-04)* | `Dũng` | `DEC-03`, `M12`, `G6` | **[FIN-06A PASS (Remote CI Green) / CD Deferred]** 4-job GitHub Actions CI pipeline ([ci.yml](../../../.github/workflows/ci.yml): Linux Py 3.12/3.14, PG 16 bootstrap/migration/concurrency, Node 24 FE, TEC safe suite); CD/VPS auto-deploy deferred to later phase | Remote GitHub Actions Run `47476838078` (`5/5` jobs `success`, `0` skipped PG tests on commit `47c4ebe5f383`) verified; CD remains out of FIN-06A scope |
| **FIN6-02** | **P1** | **FIN-06** | `Dũng` & `Hoàng` | `M07`, `M10`, `M11`, `G5` | **[PARTIAL (`FIN-06B` Local Quality/Security Gates Verified; `M10` HTTP Perf & `Hoàng` Manual TCs Open)]** Add `test_ratings.py`, `test_admin_users.py`, `test_core_services_coverage.py`, FE auth/admin/hook tests, `@vitest/coverage-v8`, `ruff`, `bandit`, `pip-audit`, `npm audit fix`, `gitleaks`, `jscpd`, extend [ci.yml](../../../.github/workflows/ci.yml) (`quality-security-gates`) | FE lines `70.06%` (`HlsPlayer 93.22%`), BE non-eval runtime `87.72%` (`78.43%` all `app/`), Bandit `0 HIGH`, `npm audit 0`, `gitleaks 0` real secrets, `jscpd 1.87%`, `1,181` offline tests pass (`tec-20261206-141226-67bd139`); `M10` VPS load & `Hoàng` manual QA pending `FIN-06C`/`FIN-05` |
| **FIN5-01** | **P0** | **FIN-05** *(Early Prep)* | `Hoàng` (coord) / `Dũng` (analysis & fix cycle) | `DEC-08`, `M08`, `TC1`, `G7` | Recruit **15 real target users** (non-classmates included), run scripted tasks + `SUS` + relevance/explanation survey, implement >=1 UI/RecSys improvement cycle & re-measure; consult >=3 stakeholders (`TC1`) | `N >= 15` (target), `SUS >= 80`, before/after metrics |
| **FIN7-01** | **P1** | **FIN-07** | `Dũng` & `Hoàng` | `M13`, `M14`, `TC2.1`, `TC2.3`, `TC4` | Complete `AI_USAGE_LOG.md` (>=5 real error catches), sync UML/`.drawio`/README/Snapshot docs, compile user manuals (`Hoàng`), finalize thesis draft (`Bao cao KLTN`) & Week 10/12/14 reports | Complete thesis & contribution evidence (`12-30`, `12-31`) |
| **FIN8-01** | **P0** | **FIN-08** | `Dũng` & `Hoàng` | `TC3`, `DEL-16` | Reviewer presentation slides, rehearsed live VPS demo (`F09A`+`F09B`+RecSys), offline backup (`2026-12-21`) | Presentation delivered; reviewer defects logged |
| **FIN9-01** | **P0** | **FIN-09** | `Dũng` & `Hoàng` | `DEL-13..15` | Contribution submission (`12-30`) + final thesis, plagiarism/reference check, & repository package (`12-31`) | Complete final submission package |
| **FIN10-01** | **P1** | **FIN-10** | `Dũng` & `Hoàng` | `TC5`, `DEL-16` | Week 14 report (`01-11`), committee access verification, defense rehearsal & Q&A sheet (`2027-01-21`) | Defense readiness confirmed |
