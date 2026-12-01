# HCMUTE Graduation Rubric Gap Matrix — MovSug Finalization (FIN-01)

| Field | Value |
|---|---|
| **Audit Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Rubric Baseline Warning** | The official `.docx` file (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`) was **not found in the workspace**. Criterion weights/levels (`TC1`–`TC6`, 100 pts) follow the previously documented HCMUTE rubric structure from `MOVSUG_AUDIT_REPORT.md` and remain subject to owner verification against the school's issued rubric file. |

---

## 1. Rubric Gap Matrix (`TC1`–`TC6`)

| Code | Criterion | Max Pts | Current Evidence Score (Est.) | Target Pts (6.5–7.0+ Readiness) | Status | Verified Strengths | Blocking / Major Gaps | Required Finalization Action |
|---|---|---:|---:|---:|---|---|---|---|
| **TC1** | Practicality & Problem Understanding | 10 | 7.0 | 8.0 | `PARTIAL` | Real streaming + content-based recommendation domain; bilingual EN/VI UX; academic non-commercial disclaimer (`SiteFooter.tsx`) | No structured comparison table vs existing streaming/RecSys solutions in thesis docs | Add competitive/baseline comparison section in final thesis report |
| **TC2.1** | Requirements Analysis & System Design | 10 | 5.0 | 7.5 | `GAP` | 3-tier FastAPI/SQLAlchemy/React architecture; 12 DB tables; 8 Alembic migrations; 16 routers; `ARCHITECTURE_CURRENT.md` | **Core docs severely drifted** (README/snapshot still claim 7 tables, 5 migrations, React 18); **Alembic `1780d0eefc59` cannot initialize an empty DB**; no verified thesis UML (Use Case, ERD, Sequence) in repo | Fix Alembic bootstrap or document DB init; sync architecture/ERD docs to 12 tables & 16 routers; include UML diagrams in thesis |
| **TC2.2** | Product Completeness & Engineering Scope | 10 | 7.0 | 8.0 | `PARTIAL` | Full-stack app (~36.9k app LOC + ~17.9k test LOC), F01–F10 implemented in code, TMDB enrichment fixed & live-verified (`d7af693`), TF-IDF + MMR + Semantic | **`seed.py` crashes with `TypeError`** (`poster_url`); duplicate `"favorites"` keys in i18n `movies.json`; `HlsPlayer` & live FFmpeg/R2 playback not E2E-verified | Fix `seed.py` & i18n duplicate keys; execute clean local demo/E2E walkthrough (upload/HLS/playback/rec); freeze mandatory scope |
| **TC2.3** | Responsible AI / LLM Usage | 5 | 1.0 | 3.5 | `GAP` | High code consistency; `.agents/` skills present | **No AI Usage Log** documenting prompts, human verification, AI failure catches (e.g., R1/R2, dotenv, Phase 8E fallback audit) | Author `AI_USAGE_LOG.md` with honest breakdown of AI-assisted tasks, human audits, and verification workflow |
| **TC2.4** | Source Code Quality & Security | 10 | 6.0 | 7.5 | `PARTIAL` | Clean router→service→model layering; `SECRET_KEY` strict guard; bcrypt; ESLint 0 err/0 warn; `tsc` 0 err; env-driven CORS | **`user.status='suspect'` unenforced**; no auth rate limiting; `change-password-confirm` token reusable & accepted by `get_current_user`; **14/15 `requirements.txt` unpinned**; no Python linter (`ruff`/`mypy`) | Enforce `suspect` lock or document policy; fix `purpose` check on `get_current_user`; pin `requirements.txt`; add Ruff/CI check; add `/health` endpoint |
| **TC2.5** | Software Testing & QA | 5 | 3.5 | 4.5 | `STRONG_PARTIAL` | **1,052 passing tests** (583 BE + 418 FE + 51 TEC); 75% BE coverage; TEC harness with JUnit XML | **0 dedicated backend tests for `ratings` (`rating_service` 38%) & `admin_users` (39%)**; **0 frontend tests for `HlsPlayer.tsx` & 12/15 pages**; 0 E2E tests; TEC Phase8DCollector reads stale `run_001` | Add `test_ratings.py`, `test_admin_users.py`, `HlsPlayer.test.tsx`; fix `Phase8DCollector` target; add Playwright smoke or recorded E2E check |
| **TC2.6** | CI/CD, Deployment & Operations | 5 | 1.0 | 3.5 | `GAP` | `docs/deployment.md` (Nginx + systemd); R2/Postgres migration scripts | **No `.github/workflows/` CI pipeline**; **no `Dockerfile`/`docker-compose.yml`**; no `/health` endpoint; production server `NOT_VERIFIED` | Add GitHub Actions CI (`pytest`, `vitest`, `eslint`, `tsc`); add `/health` endpoint & `Dockerfile` or `docker-compose.yml` for reproducible demo |
| **TC2.7** | Real-User Experiments & Evaluation | 5 | 0.5 | 2.5 | `CRITICAL_GAP` | Strong **offline** MovieLens evaluation (TF-IDF v1.0/v1.1, MMR, Phase 8B/8C/8D/8E) | **Zero real-user evaluation / user study** (no SUS usability test, no user relevance feedback survey, no deployment metrics) | Design & execute a lightweight controlled user study (e.g., 5–10 test users evaluating search, playback, recommendations & explanations + SUS) |
| **TC3** | Presentation Quality (12-21 & Defense) | 10 | TBD | 7.0 | `NOT_ASSESSED` | Admin Recsys Explainer (`explainer_admin.py`) ready for demo | Slides & live demo script not yet in repo; demo seeding currently broken (`seed.py`) | Fix demo dataset seeding, prepare stable local/staging demo + defense slides |
| **TC4** | Thesis / Documentation | 10 | 3.0 | 7.0 | `GAP` | 64 audit docs in `docs/audit/` + phase reports | **No unified graduation thesis document**; existing `README.md` / `REPORT_FACTS_SNAPSHOT.md` are outdated (July 2026); `Phase 8E` & offline caveats need clear thesis framing | Sync core docs, draft thesis chapters with verified metrics & honest limitations |
| **TC5** | Defense & Q&A | 15 | TBD | 10.0 | `NOT_ASSESSED` | Deep architectural and statistical records available | Must reconcile subtle gaps (why semantic < TF-IDF on sparse data, why Phase 8C had 200 mock rows, temporal mismatch) | Prepare Q&A defense sheet grounded in FIN-01/8E evidence |
| **TC6** | Outstanding / Bonus Achievements | 5 | 2.5 | 3.5 | `PARTIAL` | Custom TEC framework (1,052 tests + regression analyzer), statistical ablation (t-test/Wilcoxon/CI), bilingual metadata & provenance | Lacks live large-scale TMDB eval & live user telemetry | Package TEC + statistical ablation + Human-in-the-Loop provenance cleanly as bonus highlight |
| **TOTAL** | *(75 pts quantifiable pre-defense)* | **75** | **~31.5 / 75** | **~51.5 / 75** | — | — | Current quantifiable evidence (~42% of 75) + presentation/defense (25 pts) puts project in **~50–55/100** risk zone without FIN-02..05 | Closing TC2.1, TC2.3, TC2.4, TC2.5, TC2.6, TC2.7, TC4 raises quantifiable baseline toward **~50–52/75** → **67–72/100** |

---

## 2. Deadline Alignment

- **2026-12-12 (Scope, Objectives, Metrics Commitment)**: Must finalize mandatory vs optional scope (Section 5/6 of Executive Summary), commit exact metric definitions (Offline MovieLens TF-IDF v1.1 + MMR + Phase 8D live pilot + Controlled User Study), and freeze schema/docs.
- **2026-12-21 (Reviewer Presentation)**: Must have `seed.py` fixed, core flows E2E-verified, CI + `/health` working, `AI_USAGE_LOG.md` ready, and initial user-study results collected.
- **2026-12-31 (Final Submission)**: Complete thesis document synced with `ee6b7f7`+ finalization commits, all rubric artifacts verified.
- **2027-01-21 (Final Defense)**: Rehearsed live demo + Q&A defense sheet.
