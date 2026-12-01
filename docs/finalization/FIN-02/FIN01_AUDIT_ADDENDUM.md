# FIN-01 Audit Addendum & Reconciliation — MovSug Finalization (FIN-02)

| Field | Value |
|---|---|
| **Document Role** | Formal Reconciliation Addendum to FIN-01 Audit Artifacts |
| **Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Reference TEC Run** | `tec-20261201-130128-ee6b7f7` |
| **FIN-01 Historical Preservation** | All files under [docs/finalization/FIN-01/](../FIN-01/FIN01_EXECUTIVE_SUMMARY.md) are preserved unmodified as historical audit evidence. |

---

## 1. Purpose

This addendum reconciles methodological, arithmetic, attribution, and roadmap alignment findings identified when transitioning from **FIN-01 (Repository Audit & Baseline)** into **FIN-02 (Product Scope Freeze & Graduation Commitment Alignment)**.

---

## 2. Official Rubric Unavailability & Arithmetic Recalculation

### 2.1 Official Document Status (`BLOCKED` / `PENDING_OWNER_INPUT`)
During FIN-01 and FIN-02 workspace inspection, none of the following official graduation documents were present in the repository:
- `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`
- `MovSug_Ban_cam_ket_san_pham_va_metric_DU_THAO.docx`
- `Mục tiêu của đề tài.docx`
- Existing graduation thesis `.docx`/`.pdf`, weekly supervisor progress logs, and formal UML/Use-Case diagram files.

Consequently, the rubric matrix in [FIN-01 RUBRIC_GAP_MATRIX.md](../FIN-01/RUBRIC_GAP_MATRIX.md) relies on previously documented criterion codes (`TC1`–`TC6`, 100 points total) rather than verified wording or weights from the school-issued `.docx`.

### 2.2 Arithmetic Recalculation of FIN-01 Rubric Estimates
Checking the FIN-01 table row-by-row reveals an arithmetic addition error in the FIN-01 summary total row (`31.5 / 75` reported vs `36.5 / 75` actual sum; target `51.5 / 75` reported vs `55.5 / 75` actual sum):

| Code | Criterion | Max Pts | FIN-01 Est. Current | FIN-01 Est. Target | Notes |
|---|---|---:|---:|---:|---|
| `TC1` | Practicality & Problem Understanding | 10.0 | 7.0 | 8.0 | Heuristic pre-defense estimate |
| `TC2.1` | Requirements Analysis & System Design | 10.0 | 5.0 | 7.5 | Heuristic pre-defense estimate |
| `TC2.2` | Product Completeness & Scope | 10.0 | 7.0 | 8.0 | Heuristic pre-defense estimate |
| `TC2.3` | Responsible AI / LLM Usage | 5.0 | 1.0 | 3.5 | Heuristic pre-defense estimate |
| `TC2.4` | Source Code Quality & Security | 10.0 | 6.0 | 7.5 | Heuristic pre-defense estimate |
| `TC2.5` | Software Testing & QA | 5.0 | 3.5 | 4.5 | Heuristic pre-defense estimate |
| `TC2.6` | CI/CD, Deployment & Operations | 5.0 | 1.0 | 3.5 | Heuristic pre-defense estimate |
| `TC2.7` | Real-User Experiments | 5.0 | 0.5 | 2.5 | Heuristic pre-defense estimate |
| `TC4` | Thesis & Documentation | 10.0 | 3.0 | 7.0 | Heuristic pre-defense estimate |
| `TC6` | Outstanding / Bonus | 5.0 | 2.5 | 3.5 | Heuristic pre-defense estimate |
| **Recalculated Quantifiable Subtotal** | **10 pre-defense criteria** | **75.0** | **36.5** *(48.7%)* | **55.5** *(74.0%)* | **Corrected from FIN-01's `31.5` / `51.5`** |
| `TC3` | Presentation Quality | 10.0 | `NOT_ASSESSED` | 7.0 *(illustrative)* | Depends on 2026-12-21 & defense |
| `TC5` | Defense & Q&A | 15.0 | `NOT_ASSESSED` | 10.0 *(illustrative)* | Depends on 2027-01-21 defense |
| **Total Rubric Scale** | **All criteria** | **100.0** | **Pending TC3/TC5** | **72.5 *(illustrative)*** | **Not an official grade** |

### 2.3 Distinction: Estimated Heuristic Readiness vs. Official Grading
- **Estimated Readiness Scores (`36.5 / 75`)**: Internal audit planning figures derived from code/documentation completeness against an *unverified* rubric structure.
- **Official Grading**: Determined exclusively by the HCMUTE supervisor, reviewer (`2026-12-21`), and defense committee (`2027-01-21`) using the official `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`. No FIN-01/FIN-02 numbers may be cited as official grades.

---

## 3. Git Author Attribution & Registered Student Reconciliation

- **Observed Git Evidence** ([FIN-01 GIT_HISTORY_AUDIT.md](../FIN-01/GIT_HISTORY_AUDIT.md)): All `246` commits (`236` under `DungNgo13`, `10` under `Đình Dũng`) carry a single Git email (`lekimhanu8@gmail.com`).
- **Correction to FIN-01 Framing**: FIN-01 referred to this as a "Solo graduation project." That inference is **not supported solely by Git metadata**. A single commit email may reflect: (a) a solo developer, (b) pair programming / shared workstation commits under one account, or (c) team members handling non-code tasks (documentation, UI/UX design, testing, user study, thesis writing) outside Git.
- **Required Owner Input (`PENDING_OWNER_INPUT`)**: Confirm the official number of registered students on the graduation topic, each member's student ID/role, and authentic contribution evidence (see [STUDENT_CONTRIBUTION_MATRIX.md](STUDENT_CONTRIBUTION_MATRIX.md)).

---

## 4. Verdict Preservation & Owner Acceptance Separation

| Layer | Status | Scope / Meaning |
|---|---|---|
| **Original FIN-01 Product Readiness Verdict** | `PARTIAL` *(preserved)* | Offline unit/integration tests pass (`1,052/1,052`), but P0 functional/security defects (`seed.py`, Alembic empty-DB init, i18n duplicates, auth enforcement) and runtime/graduation gaps remain open. |
| **Owner Acceptance of FIN-01 Audit Execution** | `ACCEPTED` *(per FIN-02 prompt)* | The FIN-01 audit execution and baseline artifacts at `ee6b7f7` (`tec-20261201-130128-ee6b7f7`) are accepted as the completed audit baseline. |

---

## 5. Reconciliation of Phase Numbering (`FIN-01` Backlog vs. Official `FIN-01..10`)

FIN-01's [FINALIZATION_BACKLOG.md](../FIN-01/FINALIZATION_BACKLOG.md) used ad-hoc labels (`FIN-02`, `FIN-03`, `FIN-04`) before the official 10-phase roadmap was locked. All backlog items are remapped below and standardized in [FINALIZATION_MASTER_BACKLOG.md](FINALIZATION_MASTER_BACKLOG.md):

| FIN-01 Backlog ID | Old Label in FIN-01 | Official FIN Roadmap Phase | Rationale |
|---|---|---|---|
| `FB-05` | FIN-02 | **FIN-02** (Product Scope Freeze) & **FIN-03** (Metrics) | Scope & metric commitment split cleanly into FIN-02 / FIN-03 |
| `FB-01`..`FB-04` | FIN-02 | **FIN-04** (Product Stabilization) | Source code defect & security fixes belong in FIN-04 (FIN-02 is docs-only) |
| `FB-06`, `FB-07`, `FB-08` (CI, `/health`), `FB-12`, `FB-13` (TEC/Hygiene) | FIN-03 | **FIN-06** (QA, Security & CI/CD) & **FIN-04** (stabilization items) | Testing, security hardening, and CI pipelines map to FIN-04 / FIN-06 |
| `FB-10` (User Study), `FB-11` (FFmpeg/HLS runtime) | FIN-04 | **FIN-05** (Research & User Experiment) & **FIN-04** | User study belongs to FIN-05; local FFmpeg/HLS runtime validation to FIN-04 |
| `FB-09` (`AI_USAGE_LOG`), `FB-14` (Docs/Thesis) | FIN-03 / FIN-04 | **FIN-07** (Evidence & Documentation) | All final evidence consolidation & thesis writing map to FIN-07 |
| Reviewer / Submission / Defense prep | — | **FIN-08**, **FIN-09**, **FIN-10** | Aligned with `2026-12-21`, `2026-12-31`, `2027-01-21` |

---

## 6. Terminology Clarifications: CI vs. CD & Docker

1. **Continuous Integration (CI) vs. Continuous Deployment/Delivery (CD)**:
   - **CI**: Automated repository checks on push/PR (pytest, Vitest, ESLint, `tsc`, dependency/secret checks). Currently `NOT_CONFIGURED`. High value and low infrastructure risk via GitHub Actions.
   - **CD**: Automated deployment to the Ubuntu/Nginx/PostgreSQL production server ([docs/deployment.md](../../deployment.md)). Currently `NOT_CONFIGURED` and `NOT_VERIFIED`. Distinguishing CI from CD prevents over-promising live server automation unless SSH/VPS credentials and rollback plans are approved.
2. **Docker / Containerization Policy**:
   - FIN-01 treated `Dockerfile` / `docker-compose.yml` as an implicit P1 requirement. **Correction**: Docker is **NOT treated as a mandatory school requirement** unless explicitly required in `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`. Without rubric confirmation, Docker remains a **recommended optional reproducibility aid**, whereas reproducible local setup instructions (venv + Node + SQLite/Postgres + FFmpeg) and GitHub Actions CI are prioritized.
