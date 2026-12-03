# FIN-02 Revision Changelog (v1.0 → v1.1 Closure)

| Field | Value |
|---|---|
| **Baseline v1.0** | `2026-12-01` — Commit `6bba7d0687e0a6c814f0a55e3c0ee6d05577561f` (`READY_FOR_OWNER_REVIEW`) |
| **Closure v1.1** | `2026-12-02` — Owner-approved closure incorporating `DEC-01`..`DEC-09` & rubric extracts (`OWNER_APPROVED`) |

---

## Summary of Changes from v1.0 to v1.1

| Area | FIN-02 v1.0 Proposal (`6bba7d0`) | FIN-02 v1.1 Closure (`2026-12-02`) | Governing Decision |
|---|---|---|---|
| **Overall Governance Status** | `READY_FOR_OWNER_REVIEW`, `approved_by_owner: false` | `OWNER_APPROVED`, `owner_decisions_status: APPROVED`, `owner_scope_status: APPROVED`, `official_source_verification: BLOCKED_SOURCE_ACCESS`, `supervisor_approval: PENDING`, `product_readiness: PARTIAL` | Owner Closure Gate |
| **Registered Students** | Unknown / `PENDING_OWNER_INPUT` | **2 registered students**: `Ngô Đình Dũng (24810080)`, `Nguyễn Thanh Hoàng (24810082)`; Supervisor: **TS. PHAN THỊ THỂ**; explicit capability-aligned work allocation | `DEC-02` |
| **Cloudflare R2 (`F09`)** | `COULD HAVE` (optional extension, non-blocking) | **Superseded**: `F09` split into **`F09A` (Local upload + FFmpeg HLS)** and **`F09B` (Cloudflare R2 direct upload + FFmpeg HLS)** — **BOTH `MUST HAVE`**. Added `P0-12` R2 live verification gate (`>=2` real samples each) | `DEC-06` |
| **VPS & CD (`DEL-10`/`DEL-11`)** | `OPEN` (`DEC-03` VPS vs local demo) | **CD is MANDATORY** targeting `https://tltn.laetus.io.vn` (Linux VPS, Nginx, HTTPS, PostgreSQL, FastAPI/Uvicorn, React, CI/CD) + reproducible local fallback (`NOT_VERIFIED` until FIN-04/FIN-06) | `DEC-03` |
| **Database Bootstrap (`P0-02`)** | Open choice between Option A vs Option B | **Option A APPROVED**: Reconstruct historical baseline schema on verified empty DB + run existing migration chain to head; explicitly reject `create_all() + stamp head` | `DEC-04` |
| **Suspect Account & Auth (`P0-04..07`)** | High-level security remediation | Expanded with enumeration, lockout DoS, trusted proxy, concurrent requests, recovery expiry, audit logging, session invalidation, and **atomic** single-use confirmation | `DEC-05` |
| **User Explanations (`F08` / `P0-11`)** | Grounded explanations listed with minor MUST/SHOULD ambiguity | Grounded user-facing explanations explicitly **`MUST`**; Admin Recsys Explainer & existing HITL TMDB workflow **`SHOULD`** | `DEC-07` & Sec. 9 |
| **User Study (`FIN-05`)** | Proposed `8–15` participants | Locked target: **15 real target users** (not only classmates), `>= 90%` completion, `SUS >= 80`, >=1 improvement cycle + before/after data | `DEC-08` |
| **Docker (`TC2.6`)** | Optional (`COULD`) | Still optional (`COULD`) for product acceptance, with explicit note that official rubric `TC2.6 Level 5` specifies Docker packaging (limits Level 5 alignment unless supervisor approves equivalence) | `DEC-09` |
| **Official Rubric Structure** | Inferred heuristic structure (`36.5/75`) | Reconciled against verified 100-pt rubric extracts (`TC1`–`TC6`, `TC2=50`, `G1`–`G10`), with raw `.docx` files tracked in `.local/graduation-inputs/` as `BLOCKED_SOURCE_ACCESS` | `DEC-01` & Sec. 4 |
| **Timeline & Deliverables** | 4 dates (`12-12`, `12-21`, `12-31`, `01-21`) | All **8 university milestones** (`12-12`, `12-14`, `12-21`, `12-28`, `12-30`, `12-31`, `2027-01-11`, `01-21`) + early parallel CI/CD & R2 verification | Sec. 11 |
| **New Artifacts Added** | 17 files | +3 closure docs (`FIN02_OWNER_APPROVAL.md`, `FIN02_CLOSURE_REPORT.md`, `FIN02_REVISION_CHANGELOG.md`) = **20 files total** | Sec. 5 |

---

## FIN-03R Reconciliation Addendum (`2026-12-03`)

- **Preservation Notice**: Historical v1.0 (`6bba7d0`) and v1.1 (`2026-12-02`) entries above remain unmodified.
- **Reconciliation Updates**:
  1. Aligned `SUP-01` wording in [`SCOPE_DECISION_REGISTER.md`](./SCOPE_DECISION_REGISTER.md) with exact `G1` definition: written commitment submitted **before 50% of implementation time**.
  2. Synchronized `TC2.4=10` / `TC2.5=5` rubric weight correction note and current doc HEAD (`3e1e05271f5fb024b1d3e3ef7481a82719e915f9`) cleanly into FIN-03R reconciliation records.
