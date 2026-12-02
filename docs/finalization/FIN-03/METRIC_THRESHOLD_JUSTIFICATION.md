# Metric Threshold Justification & Authority Separation — FIN-03

- **Document ID**: `FIN03-DOC-08`
- **Planning Date**: `2026-12-02`
- **Purpose**: Prevent confusion between legally binding university rubric rules, academic drafts, owner product decisions, and engineering acceptance targets.

---

## 1. Five-Tier Threshold Classification System

| Tier Code | Authority Origin | Mutable Without Supervisor? | Rule in MovSug Finalization |
|---|---|---|---|
| **`OFFICIAL_EXTRACT`** | Verified HCMUTE Rubric / Blocking Rules (`TC1`–`TC6`, `G1`–`G10`) | **NO** | Non-negotiable university rules (e.g., `15`-user real study guidance, `>=1` improvement cycle, `>=5` foreign refs, `<=20%` similarity, `>=5` real AI defect catches, `G1`–`G10`). *(Exact primary DOCX wording re-checked once `SRC-01` enters `.local/graduation-inputs/`.)* |
| **`OWNER_SCOPE`** | Owner-approved FIN-02 Decisions (`DEC-01`–`DEC-09`, `2026-12-02`) | **Only via Owner Change Request** | Product scope (`F09A` + `F09B` `>= 2` videos each, mandatory CD to `tltn.laetus.io.vn`, `TF-IDF v1.1` + grounded explanation `MUST`, `SUS >= 80`, `>= 90%` task completion, Option A DB bootstrap, security `DEC-05`). |
| **`ACADEMIC_DRAFT`** | University submission drafts (`DOC-23..DOC-25` prepared in FIN-03) | Yes (until `12-12` freeze & sign-off) | Draft text written cleanly in Vietnamese awaiting owner/supervisor signature and exact DOCX template formatting (`SRC-03`–`SRC-05`). |
| **`FIN03_ACCEPTANCE`** | Engineering / QA / Research floor derived from industry & project baselines (`M07`, `M10`, `M11`, `M12`) | Requires FIN-03 sign-off | Concrete minimum pass gates where the rubric only gives qualitative goals (e.g., `p95 <= 300ms` catalog HTTP, `BE core coverage >= 80%`, `FE >= 65%`, `>= 70%` automation rate, `<= 15 min` rollback). |
| **`TARGET_STRETCH`** | Aspirational quality target above minimum gate | Safe to fall short without blocking pass | Stretch excellence goals (e.g., `BE core >= 85%`, `SUS >= 80` vs `70` academic floor, `p95 <= 200ms`). **Note**: Where owner explicitly chose `SUS >= 80` as target in `DEC-08`, both the academic usability pass floor (`70.0`) and `DEC-08` owner target (`80.0`) are reported honestly! |

---

## 2. Explicit Justification for Each Metric Group (`M01`–`M14`)

1. **`M01` (`100% MUST` Acceptance Pass Rate — `OWNER_SCOPE` / `FIN03_ACCEPTANCE`)**: Because the scope was already trimmed cleanly in FIN-02 (`WONT` items removed, only essential features kept in `F01`–`F10` + `INFRA-CD`), passing `100%` of the remaining `36 MUST` criteria is feasible and necessary to avoid `G5`/`G8` blockers.
2. **`M02` (`>= 90%` WBS Total, `>= 85%` per student — `FIN03_ACCEPTANCE`)**: Protects `G9` against incomplete handoffs while acknowledging real-world calendar compression (`2026-12-02` → `12-30`). Exact weights (`WP-D01..12`, `WP-H01..10` totaling `100`) allow objective non-fabricated measurement.
3. **`M03`, `M04`, `M05` (RecSys Relevance, Grounding & Honesty — `BASELINE_VERIFIED` + `OWNER_SCOPE`)**:
   - **Why `NDCG@10 = 0.007153` is NOT assigned an arbitrary `>= 0.30` gate**: `ml-latest-small` has extreme rating sparsity across `9,742` items with strict temporal holdout where pure content TF-IDF natively scores `~0.007` (`v1.0 = 0.003738` → `v1.1 = 0.007153`, `p = 0.000359`). Inventing an unrealistic `0.30` threshold would force overfitting or data leakage (`G4`). Instead, FIN-03 anchors acceptance on **verified improvement over `v1.0` + benchmark vs a new Popularity baseline + 5 controlled personas + 100% grounded explanations (`P0-11`)**.
4. **`M06.01`, `M06.02`, `M06.03` (`>= 2` Local + `>= 2` Live R2 Videos + Player QA — `OWNER_SCOPE` `DEC-06`)**: Requires `>= 2` distinct real videos per pipeline so multi-file encoding, no-upscaling guards, R2 `HeadObject`, `tmp_sources` cleanup, quality switching, and Auto ABR are proven non-fluky without needing large storage quotas.
5. **`M07.01`–`M07.04` (Coverage & Automation — `FIN03_ACCEPTANCE`)**:
   - **Baseline realism**: Overall BE coverage is already `75%` (`~6,752/8,949`), but `rating_service.py` (`38%`) and `admin_users.py` (`39%`) drag critical paths. Requiring `>= 80%` overall BE and `>= 75%` per core module closes real blind spots rather than padding tests on trivial DTOs. Frontend starts from `NOT_CONFIGURED`, making `>= 65%` overall FE (+ `HlsPlayer.tsx >= 60%`) realistic before `12-31`.
   - **Automation Rate (`>= 70%`)**: Measured transparently over the frozen formal TC register (`Automated TCs / (Automated + Hoàng Manual Business TCs)`).
6. **`M08.01`–`M08.08` (User Study: `N >= 15`, Completion `>= 90%`, `SUS >= 70/80` — `OFFICIAL_EXTRACT` + `DEC-08`)**:
   - `N = 15` follows Virzi / Nielsen-Landauer empirical discovery economics and satisfies `DEC-08` & `G7` (including diverse non-classmates).
   - **Honest separation on `SUS`**: Classic usability benchmark `>= 68–70` marks "Good / Acceptable" (`FIN03_ACCEPTANCE` floor = `70.0`), while Owner `DEC-08` explicitly targets **`SUS >= 80.0`** ("Excellent / Grade A"). Both values are published cleanly; failing `80` while reaching `72` triggers root-cause analysis rather than dishonest score inflation.
7. **`M09` (`0` Open P0 Defects — `FIN03_ACCEPTANCE`)**: `11` code/runtime defects + `P0-12` directly undermine `G5` (auth bypass, FK 500s, ungrounded explanations, broken seed/migration, untested R2/HLS). Must hit `0` before `2026-12-21` reviewer demo if possible, strictly before `12-31`.
8. **`M10.01`–`M10.03` (Runtime HTTP Performance — `FIN03_ACCEPTANCE`)**:
   - Strictly distinguishes **offline matrix scoring (`p95 = 39.66 ms`)** from **live HTTP over TLS on VPS** (`Catalog/Auth warm p95 <= 300 ms`, `RecSys HTTP warm p95 <= 500 ms`, `cold p95 <= 2000 ms`, `>= 99%` error-free under `10–20` concurrent virtual users). Achievable on standard single-node VPS PostgreSQL + Uvicorn without premature Redis/cluster complexity.
9. **`M11.01`–`M11.06` (Lint, Security & Team Cadence — `FIN03_ACCEPTANCE`)**: Enforces zero lint/type errors, `<= 5%` code duplication, automated secret/CVE scanning, 100% pass on `SEC-01..03`, and forward-only weekly discipline (`>= 85%` active weeks `12-02..01-21`).
10. **`M12.01`–`M12.06` (CI/CD & VPS Operations — `OWNER_SCOPE` `DEC-03`, `DEC-09`)**: Starting CI/CD early in `FIN-04` yields `>= 3` legitimate production releases and reliable rollback `<= 15 min` before `12-21`/`12-31`. Explicit `DEC-09` Docker caveat ensures honest rubric scoring on `TC2.6 Level 5`.
11. **`M13.01`–`M13.02` & `M14.01`–`M14.04` (AI Ownership, Schedule & Source Governance — `OFFICIAL_EXTRACT`)**: Guarantees both students can defend the system orally (`M13.02`), maintain auditable AI accountability (`>= 5` real catches), hit all `8` university dates (`M14.01`), and reconcile primary `.docx`/`.drawio` files (`M14.04`).
