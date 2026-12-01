# Scope Decision Register — MovSug Finalization (FIN-02)

| Field | Value |
|---|---|
| **Document Status** | `READY_FOR_OWNER_REVIEW` |
| **Date** | 2026-12-01 (UTC+7) |
| **Rule** | Unresolved decisions MUST be confirmed by the project owner/supervisor; none are auto-approved. |

---

## Decision Register

| Decision ID | Topic | Proposed / Options | Impact | Current Status | Owner Input Needed |
|---|---|---|---|---|---|
| **DEC-01** | Official School Rubric & Topic Docs | Inspect official `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`, `MovSug_Ban_cam_ket_san_pham_va_metric_DU_THAO.docx`, `Mục tiêu của đề tài.docx` | Confirms exact weights, mandatory DevOps/Docker rules, and threshold expectations for FIN-03 | `BLOCKED` / `PENDING_OWNER_INPUT` | Upload or paste these files/excerpts into workspace |
| **DEC-02** | Registered Team Roster & Contribution | Confirm whether team has 1 or >1 registered student + assign non-Git roles | Required for `STUDENT_CONTRIBUTION_MATRIX.md` & graduation sign-off (`TC4`) | `PENDING_OWNER_INPUT` | Provide student names, MSSVs, and authentic module allocation |
| **DEC-03** | Production Deployment vs. Local Demo Scope (`DEL-11`) | Option A: Verify live VPS (`tltn.laetus.io.vn`) with post-FIN-04 code; Option B: Verified local/VPS demo + optional Docker Compose | Determines whether CD/VPS verification is required in FIN-06/FIN-08 | `OPEN` | Confirm if `tltn.laetus.io.vn` is active and whether reviewer/defense demo runs on VPS or local machine |
| **DEC-04** | Empty-DB Bootstrap Strategy (`P0-02`) | Option A: `init_db.py` creates baseline tables only on empty DB + `alembic stamp` / upgrade; Option B: Guarded conditional DDL inside `1780d0eefc59` | Preserves compatibility with any existing production Postgres DB | `OPEN` | Approve Option A (preserves applied migrations untouched) or Option B |
| **DEC-05** | `suspect` Account Lockout Policy (`P0-04`) | Lock `suspect` users after 5 failed logins (`403`), recoverable via `/forgot-password` email or admin `/force-reset-password` | Closes `SEC-01`; ensures no permanent lockout trap | `PROPOSED` | Confirm lockout vs temporary cooldown preference |
| **DEC-06** | Cloudflare R2 Scope (`F09` / `COULD`) | Keep R2 code intact & unit-tested; mark live R2 runtime upload as **optional (`COULD`)** vs local FFmpeg HLS (**mandatory `MUST`**) | De-risks defense demo from external R2 credentials/network availability | `PROPOSED` | Confirm local video+HLS satisfies mandatory demo |
| **DEC-07** | Optional Research Extensions (`MMR` & `Semantic`) | Keep `TF-IDF v1.1` as production default; present `MMR` & `Semantic` as investigated extensions without claiming non-significant MMR ranking gains | Preserves scientific integrity (`TC6`) | `PROPOSED` | Confirm default recommendation strategy for demo & commitment doc |
| **DEC-08** | Controlled User Study Target Cohort (`FIN-05`) | Recruit `N` peers/test users (e.g., 8–15) to run scripted tasks + `SUS` + recommendation satisfaction questionnaire | Closes critical `TC2.7` gap before `2026-12-21` / `2026-12-31` | `OPEN` | Approve study format and participant recruitment timeline |
| **DEC-09** | Docker Packaging (`TC2.6`) | Treat Docker / `docker-compose.yml` as **optional** unless explicitly required by official rubric | Focuses FIN-06 effort on GitHub Actions CI + `/health` + reliable setup | `PROPOSED` | Confirm via `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx` |
