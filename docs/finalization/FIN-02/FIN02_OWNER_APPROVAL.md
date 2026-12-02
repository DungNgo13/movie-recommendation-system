# FIN-02 Owner Approval Record — MovSug Finalization

| Field | Value |
|---|---|
| **Phase** | FIN-02 — Product Scope Freeze |
| **Document Status** | `OWNER_APPROVED` *(Supervisor approval & official DOCX source reconciliation remain separate open gates)* |
| **Approval Date** | `2026-12-02` (UTC+7) |
| **Actual Git HEAD at Closure** | `6bba7d0687e0a6c814f0a55e3c0ee6d05577561f` |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Reference TEC Run** | `tec-20261201-130128-ee6b7f7` (`1,052 / 1,052` automated tests passed) |

---

## 1. Explicit Governance State Model

| Governance Dimension | Current Status | Notes |
|---|---|---|
| `owner_decisions_status` | **`APPROVED`** | `DEC-01` through `DEC-09` explicitly approved by project owner on `2026-12-02` |
| `owner_scope_status` | **`APPROVED`** | Mandatory (`F01`–`F10` incl. `F09A` + `F09B`, VPS + CD), Optional (`COULD`), and Excluded (`WON'T`) scope accepted by owner |
| `fin02_closure_verdict` | **`OWNER_APPROVED`** | FIN-02 updated to v1.1 reflecting all owner decisions |
| `official_source_verification` | **`BLOCKED_SOURCE_ACCESS`** | Primary/supporting `.docx` & `.drawio` files in owner's ChatGPT Project are absent from `.local/graduation-inputs/` and repository workspace |
| `supervisor_approval` | **`PENDING`** (`approved_by_supervisor = false`) | Supervisor (`TS. PHAN THỊ THỂ`) sign-off not yet obtained |
| `product_readiness` | **`PARTIAL`** | Preserved from FIN-01 (`P0-01`–`P0-12` not yet executed; FIN-04 implementation not yet authorized) |

---

## 2. Owner-Approved Decisions (`DEC-01` – `DEC-09`, 2026-12-02)

| Decision ID | Decision Summary | Owner Status | Key Constraint / Follow-Up |
|---|---|---|---|
| **DEC-01** | Use official documents located in owner's ChatGPT Project (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`, draft commitment, objectives, weekly reports 1–7, thesis draft, `.drawio` diagrams) | `APPROVED` | Local workspace access remains `BLOCKED_SOURCE_ACCESS` until provided in `.local/graduation-inputs/` |
| **DEC-02** | Registered team: **Ngô Đình Dũng (MSSV `24810080`)** and **Nguyễn Thanh Hoàng (MSSV `24810082`)**; Supervisor: **TS. PHAN THỊ THỂ**. Capability-appropriate WBS assignment (`Dũng`: architecture/backend/FE tech/RecSys/research/DB/security/HLS/R2/CI-CD/VPS; `Hoàng`: manual QA/business test cases/UI-responsive/EN-VI L10n/sample media/user study/SUS/manuals/use-cases/weekly docs) | `APPROVED` | Historical Git log (`246` commits under 1 email) kept strictly separate from future assigned work packages; no fabricated contribution ratio |
| **DEC-03** | Mandatory deployment & demonstration on Linux VPS `https://tltn.laetus.io.vn` (Nginx, HTTPS, PostgreSQL, FastAPI/Uvicorn, React SPA, automated **CI/CD**), with reproducible local fallback | `APPROVED` | CD is mandatory; actual VPS availability & access remain `NOT_VERIFIED` until FIN-04/FIN-06 |
| **DEC-04** | Database bootstrap **Option A**: preserve all 8 existing applied Alembic migrations intact; reconstruct historical baseline schema on verified empty DB and run migration chain to head; detect/reject inconsistent DBs | `APPROVED` | `Base.metadata.create_all() + alembic stamp head` is explicitly prohibited; implementation in FIN-04 |
| **DEC-05** | Enforce `suspect` account lockout after 5 failed attempts across login, refresh, and protected routes; recovery via verified reset/admin; strict JWT `purpose` separation; atomic single-use `change-password-confirm`; auth rate limiting | `APPROVED` | Must address enumeration, lockout DoS, trusted proxy, concurrency, audit logs, session invalidation (FIN-04) |
| **DEC-06** | **Supersedes FIN-02 v1.0 R2 proposal**: Both **`F09A` (Local upload + FFmpeg HLS)** and **`F09B` (Cloudflare R2 direct upload + FFmpeg HLS)** are **MANDATORY (`MUST`)**; require >=2 real end-to-end video samples per path; add **`P0-12`** R2 live verification gate | `APPROVED` | Source stored in R2; transcoded HLS output served locally (`media/videos/hls/`) unless requirements specify otherwise; live R2 deferred to FIN-04 |
| **DEC-07** | Recommendation production default: **`TF-IDF v1.1 + Cosine Similarity`** (weighted profile, R1, R2, R3, candidate filtering, **grounded user-facing explanations mandatory**, sparse/empty history handling). MMR & Semantic preserved as optional research extensions | `APPROVED` | No statistically significant MMR ranking claim; no claim Semantic > TF-IDF; no claim mocked TMDB lifts live ranking; no new live TMDB experiments |
| **DEC-08** | Controlled User Study target: **15 real target users** (not classmates only), target completion `>= 90%`, target `SUS >= 80`, with consent, anonymous IDs, tasks, relevance/explanation feedback, >=1 improvement cycle + before/after metrics | `APPROVED` | Protocol/AC in FIN-03; execution in FIN-05 |
| **DEC-09** | Docker remains **optional** for product acceptance, while documenting that official rubric `TC2.6 Level 5` explicitly specifies Docker packaging | `APPROVED` | Supervisor confirmation required if claiming Level 5 equivalence without Docker |

---

## 3. Formal Non-Claims

- This document records **project-owner approval of FIN-02 scope decisions** only.
- It does **not** certify `supervisor_approval = APPROVED`, `official_source_verification = VERIFIED`, or `product_readiness = PASS`.
- No application source code, database, or FIN-01 artifact was modified to record this approval.
