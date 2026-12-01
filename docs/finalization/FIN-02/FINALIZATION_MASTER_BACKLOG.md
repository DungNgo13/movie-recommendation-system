# Finalization Master Backlog (FIN-01 → FIN-10) — MovSug (FIN-02)

| Field | Value |
|---|---|
| **Document Status** | `READY_FOR_OWNER_REVIEW` |
| **Date** | 2026-12-01 (UTC+7) |
| **Roadmap Standard** | Strictly follows official `FIN-01` through `FIN-10` numbering |

---

## Official Milestone Mapping

| Phase | Official Phase Name | Target Window | Gate / Key Output |
|---|---|---|---|
| **FIN-01** | Repository Audit & Baseline | Completed (`2026-12-01`) | `ee6b7f7` audited, TEC `1,052/1,052` pass (`ACCEPTED`) |
| **FIN-02** | Product Scope Freeze | `2026-12-01` → `2026-12-10` | `READY_FOR_OWNER_REVIEW`; reconciled scope & P0 plans |
| **FIN-03** | Metrics & Acceptance Criteria | Before `2026-12-12` | Locked numeric thresholds & final commitment doc (`2026-12-12` milestone) |
| **FIN-04** | Product Stabilization | `2026-12-12` → `2026-12-16` | Implement `P0-01`..`P0-11` fixes & verify FFmpeg/HLS locally |
| **FIN-05** | Research & User Experiment | `2026-12-14` → `2026-12-19` | Execute controlled user study (`TC2.7`), SUS & recommendation feedback |
| **FIN-06** | QA, Security & CI/CD | `2026-12-15` → `2026-12-20` | Missing tests (`ratings`, `admin_users`, `HlsPlayer`), `@vitest/coverage-v8`, `ruff`, secret scan, `/health`, GitHub Actions CI, TEC `Phase8DCollector` fix |
| **FIN-07** | Evidence & Documentation | `2026-12-18` → `2026-12-28` | `AI_USAGE_LOG.md`, UML diagrams, synced core docs, unified thesis draft |
| **FIN-08** | Reviewer Presentation | Target `2026-12-21` | Slides, rehearsed demo with seeded DB & HLS stream, reviewer feedback capture |
| **FIN-09** | Final Submission | Target `2026-12-31` | Final thesis PDF/docx, clean repo tag, signed commitment & contribution forms |
| **FIN-10** | Final Defense | Target `2027-01-21` | Defense deck, live/backup demo, Q&A defense sheet |

---

## Consolidated Prioritized Backlog

| Backlog ID | Priority | Official Phase | Linked Defect / Deliverable | Work Item | Exit Criteria |
|---|---|---|---|---|---|
| **FIN2-01** | **P0** | **FIN-02** *(Owner Gate)* | Official Docs | Collect missing `.docx` docs (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`, draft commitment, topic objective, weekly reports, thesis draft) & resolve open decisions (`DEC-01`..`DEC-08`) | Owner provides docs & signs off FIN-02 scope |
| **FIN3-01** | **P0** | **FIN-03** | `DEL-01`, `M-01..M-20` | Lock numeric acceptance thresholds for all candidate metrics & produce final product commitment for `2026-12-12` deadline | Final commitment approved before `2026-12-12` |
| **FIN4-01** | **P0** | **FIN-04** | `P0-01` (`DEF-01`) | Fix `backend/app/seed.py` (`poster_path`/`backdrop_path`) + add `test_seed.py` | `python -m app.seed` succeeds cleanly |
| **FIN4-02** | **P0** | **FIN-04** | `P0-02` (`DEF-02`) | Fix blank-DB Alembic bootstrap per owner-approved strategy + add fresh-DB migration test | Empty SQLite/Postgres DB migrates to `head` with 12 tables |
| **FIN4-03** | **P0** | **FIN-04** | `P0-03` (`DEF-03`) | Merge duplicate `"favorites"` keys in `en/movies.json` & `vi/movies.json` + add JSON duplicate/parity test | Zero duplicate i18n keys; 100% EN/VI parity |
| **FIN4-04** | **P0** | **FIN-04** | `P0-04` (`DEF-04`/`SEC-01`) | Enforce `user.status == "suspect"` lockout/recovery in `auth_service.py` & `auth.py` | Suspect account blocked from login & JWT access until reset |
| **FIN4-05** | **P0** | **FIN-04** | `P0-05`, `P0-06` (`DEF-05`/`SEC-03`) | Enforce JWT `purpose` separation on `get_current_user()` + single-use password-change confirmation | Token confusion and replay prevented by tests |
| **FIN4-06** | **P0** | **FIN-04** | `P0-07` (`DEF-06`/`SEC-02`) | Add auth rate limiting on `/login`, `/register`, `/forgot-password`, `/reset-password` | Burst attempts return `429`; test suite isolated |
| **FIN4-07** | **P0** | **FIN-04** | `P0-08` (`DEF-07`) | Add `404` movie existence validation in `rating_service`, `favorite_service`, `history_service` | Invalid `movie_id` returns `404` (guest merges remain tolerant) |
| **FIN4-08** | **P0** | **FIN-04** | `P0-09` (`DEF-14`) | Pin `backend/requirements.txt` & split optional ML/dev deps cleanly | Reproducible clean venv install verified |
| **FIN4-09** | **P0** | **FIN-04** | `P0-10` (`DEF-08`) | Verify real local FFmpeg multi-quality HLS transcoding + browser playback end-to-end | Verified HLS encode & browser playback logs/screenshots |
| **FIN4-10** | **P0** | **FIN-04** | `P0-11` (`DEF-11`) | Ground `explainer.py` & `explainer_admin.py` explanations in true positive-profile overlap (preserving i18n) | Explanation accuracy unit tests pass |
| **FIN4-11** | **P2** | **FIN-04** | `DEF-13` | Remove duplicate `backend/tests/verify_live_*.py` (keep `backend/scripts/verify_live_*.py`) | Single canonical copy in `backend/scripts/` |
| **FIN5-01** | **P1** | **FIN-05** | `DEL-12`, `M-18`, `M-19` | Design, execute, and analyze controlled real-user study (`8–15` users: tasks + SUS + recommendation relevance) | Anonymized CSV + statistical summary report |
| **FIN6-01** | **P1** | **FIN-06** | `DEF-07`, `DEF-08`, `DEF-16` | Add `test_ratings.py`, `test_admin_users.py`, `HlsPlayer.test.tsx`, `FavoritesPage.test.tsx`; fix 4 `ResourceWarning`s in `test_watch_progress.py` | Backend coverage raised, `HlsPlayer` tested, 0 warnings |
| **FIN6-02** | **P1** | **FIN-06** | `DEL-06`, `DEL-07`, `DEF-12` | Configure `@vitest/coverage-v8`, `ruff`, secret scanner (`gitleaks`/`detect-secrets`), fix TEC `Phase8DCollector` (`run_002`), implement `GET /api/v1/health` | Full quality/security baseline + accurate TEC run |
| **FIN6-03** | **P1** | **FIN-06** | `DEL-10` (`DEF-09`) | Add `.github/workflows/ci.yml` running backend + frontend + lint + tsc + secret checks *(Docker/CD optional)* | Green GitHub Actions CI run archived |
| **FIN7-01** | **P1** | **FIN-07** | `DEL-09` (`TC2.3`) | Author factual `docs/finalization/AI_USAGE_LOG.md` | Verifiable prompt/audit/verification log complete |
| **FIN7-02** | **P1** | **FIN-07** | `DEL-02..04`, `DEL-13`, `DEL-14`, `DEF-15` | Update `README.md`, `REPORT_FACTS_SNAPSHOT.md`, UML diagrams, contribution evidence, and unified thesis draft | Zero doc drift; complete thesis ready for `2026-12-31` |
| **FIN8-01** | **P1** | **FIN-08** | `DEL-15`, `DEL-16` | Build Reviewer Presentation deck + live/backup demo script (`2026-12-21`) | Presentation delivered & feedback logged |
| **FIN9-01** | **P1** | **FIN-09** | `DEL-13..15` | Finalize submission package, supervisor confirmations, clean commit/tag (`2026-12-31`) | Submission checklist 100% complete |
| **FIN10-01** | **P1** | **FIN-10** | `DEL-16` | Final Defense slides, live demo rehearsal, grounded Q&A sheet (`2027-01-21`) | Defense readiness confirmed |
