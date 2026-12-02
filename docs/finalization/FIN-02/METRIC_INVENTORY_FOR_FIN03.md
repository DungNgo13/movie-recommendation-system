# Candidate Metric Inventory & Crosswalk for FIN-03 — MovSug Finalization (FIN-02 v1.1)

| Field | Value |
|---|---|
| **Document Status** | **`OWNER_APPROVED`** *(Handed off to FIN-03 Registry)* |
| **Date** | `2026-12-02` (UTC+7) |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Notice** | All numeric thresholds are standardized and justified in [FIN-03 METRIC_REGISTRY.md](../FIN-03/METRIC_REGISTRY.md) and [FIN-03 metric_id_crosswalk.csv](../FIN-03/metric_id_crosswalk.csv). |

---

## Crosswalk: FIN-02 Candidate Metrics (`M-01`..`M-20`) → FIN-03 Canonical Metrics (`M01`..`M14`)

Per Section 6 of the FIN-03 mandate, the original 14 graduation commitment IDs (`M01`–`M14`) are preserved as canonical IDs, while all 20 FIN-02 candidate metrics remain 100% traceable below (updated in v1.1 to incorporate `F09A`/`F09B`, mandatory CD, and the 15-user study):

| FIN-02 ID | Category | Candidate Metric Name | Mapped Canonical FIN-03 ID(s) | Rubric Ref | Baseline (`ee6b7f7`) | Threshold Status |
|---|---|---|---|---|---|---|
| **M-01** | Functional Acceptance | Mandatory Feature Acceptance Rate (`F01–F10` incl. `F09A`+`F09B`) | `M01` | `TC2.2` | `PARTIAL` (mocked R2 & unverified local FFmpeg/HLS) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-02** | Functional Acceptance | Open P0 Defect Count (`P0-01`..`P0-12`) | `M09` (Stability), `M07` | `TC2.2`, `TC2.4` | `11` code/runtime P0s + `P0-12` R2 live gate | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-03** | Recsys Relevance | Offline `NDCG@K` (`K=5,10,20`) | `M04` (`M04.01`) | `TC6`, `TC2.2` | `0.007153` (`v1.1`, `p=0.000359` vs `v1.0`) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-04** | Recsys Relevance | Offline `Precision/Recall/HitRate/MAP@K` | `M04` (`M04.02`) | `TC6`, `TC2.2` | `P@10=0.004600`, `HR@10=0.040886` (`N=587`) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-05** | Recsys Diversity | `ILD@K` & `Catalog Coverage@K` *(optional MMR extension)* | `M04` (`M04.03`) | `TC6` | `ILD@10=0.571865` (`0.768555` MMR λ=0.5) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-06** | Recsys Explanation | Algorithm Correctness & Explanation Grounding (`P0-11`, `R1–R3`) | `M03`, `M05` | `TC2.2`, `TC6` | `DEF-11` open on grounding; R1–R3 unit-tested | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-07** | API Performance | Recommendation API Latency (`p50`, `p95`, cold vs warm) | `M10` (`M10.02`) | `TC2.2` | Offline `p95=39.66ms` (`NOT_API_LATENCY`); API `NOT_MEASURED` | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-08** | API Performance | Core Catalog / Auth API Latency (`p95`) & Success Rate | `M10` (`M10.01`, `M10.03`) | `TC2.2` | `NOT_MEASURED` | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-09** | Video Processing | Local (`F09A`) & R2 (`F09B`) FFmpeg HLS End-to-End Success | `M06` (`M06.01`, `M06.02`) | `TC2.2` | Mocked only (`NOT_VERIFIED` live for both `F09A` & `F09B`) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-10** | Video Playback | Browser HLS Playback, Quality Switch, Auto ABR & Resume (`F10`) | `M06` (`M06.03`) | `TC2.2`, `TC2.5` | `0` `HlsPlayer` tests; browser playback `NOT_VERIFIED` | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-11** | Code Coverage | Backend Core-Module Statement Coverage | `M07` (`M07.01`) | `TC2.5` | `75%` total (`6,752/8,949` stmts); core routers/services uneven | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-12** | Code Coverage | Frontend Line/Statement Coverage | `M07` (`M07.02`) | `TC2.5` | `NOT_CONFIGURED` (`@vitest/coverage-v8` absent) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-13** | Test Automation | Automated Test Pass Rate & Approved Test-Case Automation Rate | `M07` (`M07.03`, `M07.04`) | `TC2.5` | `1,052/1,052` pass (`583+418+51`); formal TC denominator `TBD` | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-14** | Static Analysis | Lint (`ESLint`, `ruff`), `tsc`, Static Issues & Duplication Rate | `M11` (`M11.01`..`M11.03`) | `TC2.4` | `ESLint=0`, `tsc=0`; `ruff`/duplication `NOT_CONFIGURED` | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-15** | Security | Secret Scan, Dep Scan & Auth Security Regression (`SEC-01..03`) | `M11` (`M11.04`, `M11.05`) | `TC2.4` | `git grep=0`; scanners `NOT_CONFIGURED`; 3 auth SEC gaps open | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-16** | Contribution & Workload | Committed Workload Completion (`M02`) & Authentic Contribution Evidence | `M02`, `M11` (`M11.06`) | `TC2.2`, `TC4`, `G9` | Historical Git: `246` commits / 1 email; 2-student WBS defined | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-17** | CI/CD & Operations | CI/CD Pipeline Stages, Green Rate, Deploys to VPS (`tltn.laetus.io.vn`), Rollback | `M12` (`M12.01`..`M12.06`) | `TC2.6`, `G6` | `NOT_CONFIGURED` (mandatory CD per `DEC-03`) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-18** | User Experiment | Real-User Study Sample (`N=15`), Task Completion & Task Duration | `M08` (`M08.01`..`M08.03`) | `TC2.7`, `G7` | `0` real-user sessions (`DEC-08` target `15`) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-19** | User Experiment | `SUS` Score (`>=80` target), Relevance/Explanation Ratings & Improvement Cycle | `M08` (`M08.04`..`M08.08`) | `TC2.7`, `G7` | `0` real-user sessions (`0` improvement cycles yet) | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
| **M-20** | Documentation & AI | SRS/SDD/Diagram Traceability (`M14`) & AI Ownership Control (`M13`) | `M13`, `M14` | `TC2.1`, `TC2.3`, `TC4` | `AI_USAGE_LOG` missing; `.drawio`/`.docx` `BLOCKED_SOURCE_ACCESS` | `DEFINED_IN_FIN03` (`PENDING_APPROVAL`) |
