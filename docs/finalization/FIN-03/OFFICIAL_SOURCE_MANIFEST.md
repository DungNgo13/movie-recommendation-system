# Official Source Manifest & Verification Status (FIN-03)

- **Document ID**: `FIN03-DOC-01`
- **Phase**: `FIN-03` — Metrics, Acceptance Criteria & Graduation Commitment Alignment
- **Planning Date**: `2026-12-02`
- **Repository Commit (Baseline Reference)**: `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0`
- **Repository HEAD at Authoring**: `6bba7d0687e0a6c814f0a55e3c0ee6d05577561f` (docs-only delta on `docs/finalization/FIN-01/` and `docs/finalization/FIN-02/`)
- **Overall Source Verification Status**: `BLOCKED_SOURCE_ACCESS`
- **FIN-03 Verdict**: `PARTIAL_BLOCKED_SOURCE_ACCESS`

---

## 1. Six-Level Authority Hierarchy

In resolving conflicts during FIN-03 specification and downstream FIN-04..FIN-10 execution, MovSug enforces a strict six-level precedence hierarchy:

| Precedence | Authority Source | Availability in Workspace | Rule |
|---:|---|---|---|
| **Level 1** | Official HCMUTE graduation rubric, forms, official announcements, and supervisor decisions (`TS. PHAN THỊ THỂ`) | Partially extracted in FIN-02/FIN-03 prompts; primary `.docx`/`.drawio` files **MISSING** (`BLOCKED_SOURCE_ACCESS`) | Overrides all lower levels once primary files or written supervisor rulings are verified. |
| **Level 2** | Project Owner approved scope & architectural decisions (`DEC-01`–`DEC-09` in [`FIN02_OWNER_APPROVAL.md`](../FIN-02/FIN02_OWNER_APPROVAL.md)) | Verified in repo docs (`OWNER_APPROVED`) | Governs product boundaries, R2 source + local HLS split, 15-user study, VPS CD, and security hardening. |
| **Level 3** | Baseline-verified repository code, schemas, config, and immutable experiment/TEC artifacts (`tec-20261201-130128-ee6b7f7`) | Verified in `backend/`, `frontend/`, `test_center/`, `docs/finalization/FIN-01/` | Ground truth for what actually exists and passes today (`PARTIAL`). |
| **Level 4** | FIN-03 metrics, acceptance criteria, and measurement protocols (this directory) | Authored in `docs/finalization/FIN-03/` | Must separate official thresholds from FIN-03 internal engineering/research thresholds. |
| **Level 5** | Prior FIN-02 freeze artifacts (`v1.1` reconciled) | Verified in [`FIN02_CLOSURE_REPORT.md`](../FIN-02/FIN02_CLOSURE_REPORT.md) | Upstream scope freeze reference; FIN-02 `M-01`–`M-20` mapped to FIN-03 `M01`–`M14`. |
| **Level 6** | Historical drafts, README claims, or unverified slide text | Mixed | Never overrides Levels 1–5; mismatches must be logged and corrected before defense. |

---

## 2. Official Source Inventory (13 Primary Files Expected, 0 Accessible)

Workspace scan confirmed that `.local/graduation-inputs/` does not exist (`False`) and zero `.docx`, `.doc`, `.drawio`, or `.pdf` files are present anywhere in the repository working tree. Consequently, primary source byte-level inspection is **blocked** (`BLOCKED_SOURCE_ACCESS`).

| Source ID | Expected Official / Academic File | Category | Workspace Status | Blocking Impact |
|---|---|---|---|---|
| `SRC-01` | Official HCMUTE SE Graduation Rubric (`Rubric chấm điểm ĐATN`) | Official Rubric (Level 1) | `MISSING_FROM_WORKSPACE` | Primary wording of Level 1–5 sub-clauses relies on verified summary extracts; exact formatting/notes cannot be re-verified yet. |
| `SRC-02` | Official Blocking Rules & Academic Integrity Notice (`G1`–`G10`) | Official Governance (Level 1) | `MISSING_FROM_WORKSPACE` | `G1` 50% threshold edge case for 2-student team requires explicit written confirmation from `TS. PHAN THỊ THỂ`. |
| `SRC-03` | Graduation Commitment Form (`Phiếu cam kết ĐATN` template `.docx`) | Academic Template (Level 1) | `MISSING_FROM_WORKSPACE` | Draft text prepared in [`GRADUATION_COMMITMENT_FINAL_DRAFT_VI.md`](./GRADUATION_COMMITMENT_FINAL_DRAFT_VI.md); DOCX transfer blocked until template supplied. |
| `SRC-04` | Project Objectives Form (`Mục tiêu đề tài` template `.docx`) | Academic Template (Level 1) | `MISSING_FROM_WORKSPACE` | Draft text prepared in [`PROJECT_OBJECTIVES_FINAL_DRAFT_VI.md`](./PROJECT_OBJECTIVES_FINAL_DRAFT_VI.md); DOCX transfer blocked. |
| `SRC-05` | Project Scope Form (`Phạm vi đề tài` template `.docx`) | Academic Template (Level 1) | `MISSING_FROM_WORKSPACE` | Draft text prepared in [`PROJECT_SCOPE_FINAL_DRAFT_VI.md`](./PROJECT_SCOPE_FINAL_DRAFT_VI.md); DOCX transfer blocked. |
| `SRC-06` | Weekly Progress Report Templates (W10 `12-14`, W12 `12-28`, W14 `01-11`) | Academic Schedule (Level 1) | `MISSING_FROM_WORKSPACE` | Exact section headings in weekly `.docx` forms unverified; schedule & deliverables tracked in [`FINALIZATION_SCHEDULE_REVISED.md`](./FINALIZATION_SCHEDULE_REVISED.md). |
| `SRC-07` | Student Contribution Allocation Form (`Bảng phân công đóng góp` `12-30` `.docx`) | Academic Governance (Level 1) | `MISSING_FROM_WORKSPACE` | Formal `.docx` layout unverified; structured weights prepared in [`STUDENT_WORK_ALLOCATION_PLAN.md`](./STUDENT_WORK_ALLOCATION_PLAN.md). |
| `SRC-08` | Final Graduation Thesis / Report Template (`Báo cáo ĐATN` `12-31` `.docx`) | Academic Deliverable (Level 1) | `MISSING_FROM_WORKSPACE` | Exact chapter numbering / formatting stylesheet unverified until `.docx` placed in `.local/graduation-inputs/`. |
| `SRC-09` | Reviewer Presentation Deck Template (`Slide phản biện` `12-21` `.docx`/`.pptx`) | Academic Deliverable (Level 1) | `MISSING_FROM_WORKSPACE` | Exact slide count & mandatory template slides unverified. |
| `SRC-10` | System Architecture & Use-Case Diagrams (`.drawio` sources) | Design Artifacts (Level 3/6) | `MISSING_FROM_WORKSPACE` | Diagram sources unavailable; architecture recreated textually in [`ARCHITECTURE_SCOPE_BASELINE.md`](../FIN-02/ARCHITECTURE_SCOPE_BASELINE.md). |
| `SRC-11` | Early Project Proposal / Registration Form (`Phiếu đăng ký đề tài`) | Historical Reference (Level 6) | `MISSING_FROM_WORKSPACE` | Original scope phrasing cannot be cross-checked directly against frozen `v1.1` scope. |
| `SRC-12` | Supervisor Feedback Log / Meeting Notes (`Nhật ký hướng dẫn`) | Supervisor Evidence (Level 1) | `MISSING_FROM_WORKSPACE` | Prior advisor comments and approvals (`SUP-01`–`SUP-04`) not present in repo as signed records. |
| `SRC-13` | User Study Ethics / Consent Form Template (if issued by faculty) | Research Governance (Level 1) | `MISSING_FROM_WORKSPACE` | Standard academic anonymized consent protocol designed in [`USER_STUDY_PROTOCOL.md`](./USER_STUDY_PROTOCOL.md), pending faculty check. |

---

## 3. Recommended Local Storage & Security Policy

To unblock source verification without polluting public Git history or exposing personal student/advisor information:

1. Create `.local/graduation-inputs/` (ignored via `.gitignore`, verified private local-only storage — **never** committed or pushed to GitHub).
2. Place all 13 `.docx` / `.drawio` / official `.pdf` files into `.local/graduation-inputs/`.
3. Record SHA-256 checksums once files arrive so FIN-07/FIN-09 submission audits can verify exact template provenance.
4. Keep official Vietnamese drafts inside `docs/finalization/FIN-03/` clean, UTF-8 encoded, with **blank signature blocks** ready for verbatim transfer into the official `.docx` forms once `.local/graduation-inputs/` is populated.
