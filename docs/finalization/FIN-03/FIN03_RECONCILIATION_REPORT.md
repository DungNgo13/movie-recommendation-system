# FIN-03R Reconciliation Report & FIN-04A Readiness Plan

- **Reconciliation Date**: `2026-12-03`
- **Baseline Application Commit**: `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` (`tec-20261201-130128-ee6b7f7`)
- **Pre-Correction Documentation HEAD**: `3e1e05271f5fb024b1d3e3ef7481a82719e915f9`
- **Project First Commit**: `2026-03-19` (`75d3766`)
- **FIN-03R Verdict**: **`CORRECTED_BUT_SOURCE_BLOCKED`**
- **FIN-02 Status**: `OWNER_APPROVED` | **Product Readiness**: `PARTIAL` | **Supervisor Approval**: `PENDING` | **FIN-04A Authorization**: `PENDING`
- **Machine-Readable Companion**: [`fin03_reconciliation.json`](./fin03_reconciliation.json)

---

## 1. Official Source Verification Audit (`.local/graduation-inputs/`)

- `.local/graduation-inputs/` **does not exist** in the workspace (`Test-Path = False`); zero `.docx`, `.doc`, `.drawio`, or `.pdf` primary sources are accessible.
- **Gitignore Security Warning**: `git check-ignore -v .local` returned empty — `.local/` is **not yet listed in `.gitignore`**. It must be added to `.gitignore` before placing any private academic documents inside `.local/graduation-inputs/`.
- **5-Category Taxonomy Enforced** ([`OFFICIAL_SOURCE_MANIFEST.md`](./OFFICIAL_SOURCE_MANIFEST.md)): Explicitly separates missing primary documents (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`, `MovSug_Ban_cam_ket...DU_THAO.docx`, `Mục tiêu của đề tài.docx`, existing `Báo cáo tuần 1–7.docx`, existing thesis, `.drawio` diagrams) from **Future Deliverables** (`W10 12-14`, `W12 12-28`, `W14 01-11`, `12-21` deck, `FIN-05` dataset) so future deliverables do **not** falsely block FIN-04 software implementation.

---

## 2. Six FIN-03R Corrections Applied (`P0-DOC-01`–`P0-DOC-06`)

| Correction ID | What Was Corrected | Canonical Corrected State |
|---|---|---|
| **`P0-DOC-01`** | `TC2.4` (`5`) and `TC2.5` (`10`) had swapped point weights in FIN-03. | Restored canonical official rubric map: **`TC2.4 = 10`**, **`TC2.5 = 5`**, `TC1=10`, `TC2.1=10`, `TC2.2=10`, `TC2.3=5`, `TC2.6=5`, `TC2.7=5` (`TC2=50`), `TC3=10`, `TC4=10`, `TC5=15`, `TC6=5` (`Total=100`). Validator upgraded to check all `12` individual weights. |
| **`P0-DOC-02`** | Removed misleading `SUS >= 70.0` academic floor wording. | Restored exact official `TC2.7` tiers: **L3** (`3–4` users, `>=60%`, `SUS>=55` or qualitative evidence), **L4** (`5–9` real users, `>=80%`, `SUS>=68`), **L5** (`>=10` real target users not only classmates, `>=90%`, `SUS>=80` or official equiv. + `>=1` cycle w/ quantitative remeasurement). Preserved owner `DEC-08` target: `15` target users, `SUS>=80`. |
| **`P0-DOC-03`** | Stretch latencies (`300ms`/`500ms`) were mislabeled as minimum acceptance gates; cold `N=5` had an unrealistic `p95`. | Restored 3-tier commitment performance thresholds: **Acceptance (`<= 2000ms` Catalog, `<= 3000ms` RecSys, `>= 99%` success)**; **Target (`<= 1000ms` / `<= 1000ms`)**; **Stretch (`<= 300ms` / `<= 500ms`, non-blocking)**. Separated HTTP from offline scoring (`39.66ms`); `N=5` cold runs report raw values, median & max. |
| **`P0-DOC-04`** | Proposed `55/45` WBS split risked reading like a historical contribution split. | Explicitly classified as **`PROPOSED_REMAINING_WORK_ALLOCATION`** covering remaining future WPs (`WP-D01..12 = 55`, `WP-H01..10 = 45`). Separated planning weights, actual completed weights, unfabricated historical evidence, and final `12-30` evaluation. |
| **`P0-DOC-05`** | Some FIN-03 docs mentioned `<= 2.5` / `>= 3.5` decimal thresholds instead of MovSug's actual integer scale. | Aligned all docs/ACs/risks/handoff strictly to **`R2`** ([`user_profile.py`](../../../backend/app/services/recommendation/user_profile.py)): integer `1`–`5` star scale where explicit **`1` or `2` stars** suppress positive weights (`favorite`, `watch_history`) for the same movie. |
| **`P0-DOC-06`** | User study previously described split `Cohort A / Cohort B`. | Replaced with **Repeated-Measures Paired Design on the SAME `15` target users** (`Round 1 Baseline` vs `Round 2 Post-Improvement`) with all `15` protocol requirements, attrition replacement policy, learning-effect limitation disclosure, and strict rule never counting repeat sessions as independent participants. |

---

## 3. Additional Consistency Checks Summary (Section 5)

- Audited all `14` canonical metric groups (`M01`–`M14`), all `44` sub-metric rows, all `20` FIN-02 crosswalk rows (`M-01`–`M-20`), and all `22` Acceptance Criteria (`20 MUST`, `1 SHOULD`, `1 COULD`).
- **AC Sufficiency Ruling**: The existing `22` Acceptance Criteria cover every mandatory business rule cleanly (especially `F09A` + `F09B` >= 2 real videos each, `R2` integer `1–2` vs `3–5` stars, security `DEC-05`, Option A `DEC-04`, CI/CD `DEC-03`) — zero synthetic AC inflation needed.
- Reconciled **`G1`** ("written commitment submitted before 50% of implementation time", distinct from `G9`) and **`G7`** ("absence of real-user experimentation", separating `TC2.7 Level 5` `>=10` real target users), actual project start date **`2026-03-19`** (`75d3766`), and preserved `DEC-01`–`DEC-09` including the `DEC-09` Docker L5 caveat (`SUP-02`).

---

## 4. Concrete FIN-04A Handoff Readiness (`P0-01`, `P0-02`, `P0-09`)

Full line-by-line code-inspected specifications reside in **Section 3** of [`FIN04_IMPLEMENTATION_HANDOFF.md`](./FIN04_IMPLEMENTATION_HANDOFF.md):
- **`P0-01`**: Update `12` entries in `backend/app/seed.py` from `poster_url`/`backdrop_url` to `poster_path`/`backdrop_path` + `test_seed.py`.
- **`P0-02`**: Option A bootstrap in `backend/scripts/init_db.py` reconstructing ONLY the `6` pre-`1780d0eefc59` baseline tables and running all **`8` intact linear Alembic revisions** up to actual head **`b8a4e2c1d905`**, rejecting partial DBs loudly (`test_db_bootstrap.py`).
- **`P0-09`**: Split cross-platform pins into `backend/requirements.txt`, `requirements-dev.txt`, and `requirements-research.txt` (verified against host `Python 3.14.3` & Linux VPS `3.12+`, without blindly freezing `.venv`).
