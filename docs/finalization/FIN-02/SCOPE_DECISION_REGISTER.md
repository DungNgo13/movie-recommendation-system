# Scope Decision Register — MovSug Finalization (FIN-02 v1.1 Closure)

| Field | Value |
|---|---|
| **Document Status** | **`OWNER_APPROVED`** *(All `DEC-01`–`DEC-09` approved by owner on `2026-12-02`)* |
| **Official Source Verification** | **`BLOCKED_SOURCE_ACCESS`** |
| **Supervisor Approval** | **`PENDING`** |

---

## 1. Owner Decision Register (`DEC-01` – `DEC-09`)

| Decision ID | Topic | Approved Owner Decision (`2026-12-02`) | Owner Status | Source / Supervisor Gate |
|---|---|---|---|---|
| **DEC-01** | Official Academic Documents | Use the official `.docx`/`.drawio` documents in owner's ChatGPT Project | `APPROVED` | `BLOCKED_SOURCE_ACCESS` (provide in `.local/graduation-inputs/`) |
| **DEC-02** | Registered Students & Allocation | Two students: **Ngô Đình Dũng (`24810080`)**, **Nguyễn Thanh Hoàng (`24810082`)**; Supervisor: **TS. PHAN THỊ THỂ**; capability-aligned WBS (`Dũng` tech/arch/AI/infra; `Hoàng` QA/L10n/media/user-study/manuals/weekly docs) | `APPROVED` | Supervisor sign-off `PENDING` (`2026-12-30` submission) |
| **DEC-03** | Deployment & Demonstration | Primary VPS `https://tltn.laetus.io.vn` (Linux, Nginx, HTTPS, PostgreSQL, FastAPI/Uvicorn, React, **mandatory CI/CD**) + local fallback | `APPROVED` | VPS runtime `NOT_VERIFIED` until FIN-04/FIN-06 |
| **DEC-04** | Database Bootstrap (`P0-02`) | **Option A**: Preserve applied Alembic migrations intact; reconstruct historical baseline schema on verified empty DB & run full chain to head (no `create_all() + stamp head`) | `APPROVED` | Implementation in FIN-04 |
| **DEC-05** | Suspect Account & Auth Hardening | Enforce `suspect` lockout across login/refresh/protected routes; verified recovery; rate limiting + trusted proxy; atomic single-use password-change confirm; JWT purpose separation | `APPROVED` | Implementation in FIN-04 |
| **DEC-06** | Cloudflare R2 & Local HLS (`F09A`/`F09B`) | **Supersedes v1.0**: Both `F09A` (Local) and `F09B` (R2 direct upload + resolver -> FFmpeg local HLS) are **MANDATORY (`MUST`)**; >=2 real video samples each; added `P0-12` R2 live gate | `APPROVED` | Live R2 deferred to FIN-04 (`VERIFICATION_GAP`) |
| **DEC-07** | Recommendation Strategy | **`TF-IDF v1.1 + Cosine Similarity`** default; grounded user explanations **`MUST`**; MMR & Semantic preserved optional; no false statistical/mocked claims; no extra live TMDB runs | `APPROVED` | Offline metrics reconciled in FIN-03 |
| **DEC-08** | Controlled User Study | Target **15 real target users** (not classmates only), `>=90%` completion, `SUS >= 80`, >=1 improvement cycle + before/after data | `APPROVED` | Protocol in FIN-03; execution in FIN-05 |
| **DEC-09** | Docker Packaging | Docker optional for product acceptance; document explicit caveat that `TC2.6 Level 5` specifies Docker packaging | `APPROVED` | Supervisor equivalence sign-off `PENDING` (`SUP-02`) |

---

## 2. Pending Supervisor & Source-Access Decisions (`SUP-01` – `SUP-04`)

| Gate ID | Topic | Required Authority | Current Status | Blocking Impact |
|---|---|---|---|---|
| **SUP-01** | **Rule G1 (`>= 50%` progress before commitment / timely written commitment)** | Supervisor (`TS. PHAN THỊ THỂ`) | `PENDING` | Portal deadline `2026-12-12` alone does not certify G1; missing confirmation risks defense eligibility |
| **SUP-02** | **Non-Docker `TC2.6 Level 5` Equivalence** (`DEC-09`) | Supervisor | `PENDING` | Without Docker or supervisor sign-off, `TC2.6` caps below full Level 5 |
| **SUP-03** | **FIN-03 Numeric Acceptance Thresholds (`M01`–`M14`, `KPI-01..07`)** | Owner + Supervisor | `PENDING` | Proposed FIN-03 thresholds remain drafts until approved |
| **SUP-04** | **Official Source Reconciliation** (`DEC-01` raw `.docx`/`.drawio`) | Owner upload to `.local/graduation-inputs/` | `BLOCKED_SOURCE_ACCESS` | Prevents 100% verification of exact rubric wording, draft commitment & diagrams |
