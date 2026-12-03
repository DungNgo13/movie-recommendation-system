# Official HCMUTE Graduation Rubric Requirements (FIN-03)

- **Document ID**: `FIN03-DOC-02`
- **Authority Level**: Level 1 (reconciled rubric summary) + `BLOCKED_SOURCE_ACCESS` disclosure for missing primary `.docx` (`SRC-01`)
- **Total Maximum Score**: **100 points** (equivalent to 10.0 scale)
- **Baseline Product Readiness**: `PARTIAL` (reference commit `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0`)

---

## 1. Canonical Point Distribution Table (100 Points Total)

> [!NOTE]
> Sub-criterion mappings below are aligned identically with [`metric_inventory.csv`](../FIN-02/metric_inventory.csv) and [`GRADUATION_DELIVERABLE_MATRIX.md`](../FIN-02/GRADUATION_DELIVERABLE_MATRIX.md). Where primary `.docx` (`SRC-01`) has not yet been inspected, fine-grained point splits on `TC5`/`TC6` carry `DRAFT_SUMMARY_SUBJECT_TO_SRC01` tagging while strictly preserving `TC2 = 50` and `TOTAL = 100`.

| Criterion ID | Criterion Name | Max Points | Share | Parent Group | Level 4/5 Benchmarks & Evidence Focus |
|---|---|---:|---:|---|---|
| **TC1** | **Problem Analysis & Business Understanding** | **10** | 10% | `TC1` | Clear problem definition & gap analysis; structured consultation with `>= 3` domain stakeholders (documented notes/logs); `>= 3` competing platforms compared quantitatively; defined business KPIs (`KPI-01`..`KPI-07`). |
| **TC2.1** | **Requirements (SRS), Design (SDD) & Architecture/UML** | **10** | 10% | `TC2` | Complete SRS (`AC-*`), System Design (`SDD`, 12 DB tables, 16 API routers, ADRs), synced `.drawio` Architecture/UML/ERD/Sequence diagrams (`DEL-02`..`DEL-04`, `M14`). |
| **TC2.2** | **Functional Completeness, RecSys Accuracy & Runtime Perf** | **10** | 10% | `TC2` | `100%` of `MUST` features (`F01`–`F10` incl. `F09A` + `F09B`) passing without open `P0` defects (`M01`, `M09`); TF-IDF v1.1 + grounded explanation (`M03`, `M05`); measured API latency (`M10`) & video E2E (`M06.01`, `M06.02`). |
| **TC2.3** | **Effective AI Usage & Code Ownership Control** | **5** | 5% | `TC2` | Verifiable AI usage log (`>= 5` real defect/design catches, 14 fields, traceable to commits) plus full technical ownership & oral comprehension (`DEL-09`, `M13`). |
| **TC2.4** | **Code Quality, Static Analysis & Application Security** | **10** | 10% | `TC2` | `0` ESLint/`tsc`/`ruff` errors, controlled duplication (`M11.01..03`), secret & CVE scans (`DEL-07`, `M11.04`), coding conventions (`PROJECT_RULES.md`), and security regression fixes (`P0-04`..`P0-07`, `M11.05`). |
| **TC2.5** | **Testing Rigor, Coverage & Browser Playback QA** | **5** | 5% | `TC2` | Multi-layer testing (BE `pytest`, FE `Vitest`, E2E, `HlsPlayer` `M06.03`, Hoàng's manual business TCs); backend core-module coverage `>= 80%` & FE `@vitest/coverage-v8` (`M07.01`..`M07.04`). |
| **TC2.6** | **CI/CD Pipeline, VPS Production Deployment & Operations** | **5** | 5% | `TC2` | Automated `>= 6`-stage CI/CD deploying to live VPS `https://tltn.laetus.io.vn` (`DEC-03`), `GET /api/v1/health`, rollback verification (`M12`). **Level 5 Caveat (`DEC-09`)**: Official Level 5 specifies Docker packaging; omission requires explicit `SUP-02` equivalence sign-off. |
| **TC2.7** | **Evaluation with Real Users & Iterative Improvement** | **5** | 5% | `TC2` | Official tiers: **L3** `3–4` users, `>=60%` comp, `SUS >=55` (or qualitative evidence); **L4** `5–9` real users, `>=80%` comp, `SUS >=68`; **L5** `>=10` real target users (not only classmates), `>=90%` comp, `SUS >=80` (or official equiv.) + `>=1` cycle w/ remeasurement. Owner `DEC-08` target: **`15`** participants, `SUS >=80`. |
| *Subtotal* | *TC2 Total (`TC2.1`–`TC2.7`)* | ***50*** | *50%* | *TC2* | *All seven engineering dimensions must show primary verifiable artifacts.* |
| **TC3** | **Reviewer Presentation & Mid-Term Technical Review** | **10** | 10% | `TC3` | Reviewer milestone `2026-12-21` (`DEL-16`), accurate slide deck, rehearsed live VPS demo (`F09A` + `F09B` + RecSys) + local fallback, constructive reviewer-defect closure. |
| **TC4** | **Final Thesis, Documentation & Authentic Teamwork** | **10** | 10% | `TC4` | `Bao cao KLTN` (`2026-12-31`, `>= 5` foreign refs, `<= 20%` similarity), weekly reports (`W10/W12/W14`), consistent Git discipline, and authentic WBS contribution split (`Ngô Đình Dũng` & `Nguyễn Thanh Hoàng`, `12-30`, `M02`, `M11.06`). |
| **TC5** | **Final Defense & Live Engineering Demonstration** | **15** | 15% | `TC5` | Final defense `2027-01-21` (`DEL-16`): cohesive demo, technical poise under committee Q&A, honest discussion of tradeoffs, architecture, and operational readiness. |
| **TC6** | **Recommendation Research Depth & Scientific Rigor** | **5** | 5% | `TC6` | Reproducible MovieLens `ml-latest-small` benchmark (`M04`: `NDCG@K`, `P/R/HR/MAP@K`, `ILD@K`), Popularity baseline comparison, 5 controlled user scenarios, grounded EN/VI explanations (`M05`), statistical honesty (`p`-values, temporal mismatch). |
| **TOTAL** | **Full Rubric Maximum** | **100** | **100%** | — | **Target score band**: `65–70` (`6.5–7.0/10`) baseline minimum goal; `>= 80` attainable once `FIN-04..FIN-07` close open gaps. |

---

## 2. Mathematical Verification & Threshold Separation

- `TC1 (10) + TC2 (10 + 10 + 5 + 10 + 5 + 5 + 5 = 50) + TC3 (10) + TC4 (10) + TC5 (15) + TC6 (5) = 100`.
- All numeric thresholds not explicitly verified from primary `SRC-01` text (e.g., exact API latency budgets, core-module coverage `%`) carry explicit authority tags (`OWNER_SCOPE`, `PROPOSED_ACCEPTANCE`, `PROPOSED_TARGET`, `PROPOSED_STRETCH`, `FIN03_ACCEPTANCE`) in [`METRIC_THRESHOLD_JUSTIFICATION.md`](./METRIC_THRESHOLD_JUSTIFICATION.md). Official `TC2.7` SUS benchmarks (`55`/`68`/`80`) and owner target (`15` users, `SUS >= 80`) preserve strict provenance without claiming `SUS >= 70` as an official rule.
