# Official Source Manifest & Verification Status (FIN-03)

- **Document ID**: `FIN03-DOC-01`
- **Phase**: `FIN-03` — Metrics, Acceptance Criteria & Graduation Commitment Alignment
- **Planning Date**: `2026-12-02` *(FIN-03R Reconciled: `2026-12-03`)*
- **Repository Commit (Baseline Reference)**: `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0`
- **Repository HEAD at Reconciliation**: `3e1e05271f5fb024b1d3e3ef7481a82719e915f9` (docs-only chain `623e66c` → `6bba7d0` → `3e1e052`; zero application code changes since `ee6b7f7`)
- **Overall Source Verification Status**: `BLOCKED_SOURCE_ACCESS`
- **FIN-03R Verdict**: `CORRECTED_BUT_SOURCE_BLOCKED`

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

## 2. Official Source & Deliverable Classification (5 Distinct Categories)

Workspace scan (`2026-12-03`) confirmed `.local/graduation-inputs/` does not exist (`False`) and zero `.docx`, `.doc`, `.drawio`, or `.pdf` files are present in the repository working tree. Consequently, primary source inspection remains **`BLOCKED_SOURCE_ACCESS`**.

> [!NOTE]
> Under FIN-03R source taxonomy, items are separated into **Available Source Document**, **Missing Source Document**, **Future Deliverable** (weekly reports W10/W12/W14, future slides, future thesis, future user-study dataset — which do **NOT** block FIN-04 software implementation), **Supervisor Approval Evidence**, and **Historical Evidence**.

| Item ID | Expected File / Record | 5-Category Classification | Workspace Status | Blocks Software Implementation? | Notes / Impact |
|---|---|---|---|---|---|
| `SRC-01` | `Rubric_Do_An_Mon_Hoc_CNPM_v2.docx` | `Missing Source Document` | `MISSING_FROM_WORKSPACE` | No *(rules reconciled via FIN-03R)* | Primary `.docx` unavailable; official weights corrected via owner extract (`TC2.4=10`, `TC2.5=5`, `TC2.7` L3–5). |
| `SRC-02` | Official Blocking Rules Notice (`G1`–`G10`) | `Missing Source Document` | `MISSING_FROM_WORKSPACE` | No (`SUP-01` pending for `12-12`) | `G1` ("written commitment before 50% of implementation time") & `G7` ("absence of real-user experimentation") reconciled. |
| `SRC-03` | `MovSug_Ban_cam_ket_san_pham_va_metric_DU_THAO.docx` | `Missing Source Document` | `MISSING_FROM_WORKSPACE` | No *(thresholds restored)* | Draft text in [`GRADUATION_COMMITMENT_FINAL_DRAFT_VI.md`](./GRADUATION_COMMITMENT_FINAL_DRAFT_VI.md); DOCX sync pending template. |
| `SRC-04` | `Mục tiêu của đề tài.docx` | `Missing Source Document` | `MISSING_FROM_WORKSPACE` | No | Draft text in [`PROJECT_OBJECTIVES_FINAL_DRAFT_VI.md`](./PROJECT_OBJECTIVES_FINAL_DRAFT_VI.md); DOCX sync pending template. |
| `SRC-05` | Scope section / `Phạm vi đề tài` reference | `Missing Source Document` | `MISSING_FROM_WORKSPACE` | No | Draft text in [`PROJECT_SCOPE_FINAL_DRAFT_VI.md`](./PROJECT_SCOPE_FINAL_DRAFT_VI.md); DOCX sync pending template. |
| `SRC-06` | `Báo cáo tuần 1–7.docx` *(Historical)* + `W10 12-14`, `W12 12-28`, `W14 01-11` *(Future)* | `Historical Evidence` (W1–7) / `Future Deliverable` (W10/12/14) | W1–7 `MISSING`; W10/12/14 `FUTURE_DELIVERABLE` | **NO** *(Future weekly reports do NOT block FIN-04)* | Separate historical weekly reconciliation from upcoming `W10`/`W12`/`W14` deliverables. |
| `SRC-07` | Student Contribution Allocation Submission (`2026-12-30`) | `Future Deliverable` | `FUTURE_DELIVERABLE` (`12-30`) | **NO** | Proposed forward weights in [`STUDENT_WORK_ALLOCATION_PLAN.md`](./STUDENT_WORK_ALLOCATION_PLAN.md) (`PROPOSED_REMAINING_WORK_ALLOCATION`). |
| `SRC-08` | Existing Thesis Draft / Final `Bao cao KLTN` (`12-31`) | `Missing Source Document` (draft) / `Future Deliverable` (final) | Draft `MISSING`; Final `FUTURE_DELIVERABLE` | **NO** | Existing thesis DOCX needed for FIN-07 alignment; final thesis due `2026-12-31`. |
| `SRC-09` | Reviewer Presentation Deck (`2026-12-21`) | `Future Deliverable` | `FUTURE_DELIVERABLE` (`12-21`) | **NO** | Built during FIN-08 after FIN-04 stabilization & Round-1 user study. |
| `SRC-10` | `Architecture Diagram.drawio`, `Use Case UML.drawio` | `Missing Source Document` | `MISSING_FROM_WORKSPACE` | No *(code & FIN-02 architecture verified)* | Import existing `.drawio` files into `.local/graduation-inputs/` to verify diagram-to-code sync in FIN-07. |
| `SRC-11` | Early Project Proposal / Git Start History (`2026-03-19` `75d3766`) | `Historical Evidence` | Proposal `MISSING`; Git history `AVAILABLE` | **NO** | Project start date `2026-03-19` verified in repo Git log (`246` app commits to `ee6b7f7`). |
| `SRC-12` | Supervisor Feedback Log & Sign-Offs (`SUP-01`–`SUP-04`) | `Supervisor Approval Evidence` | `PENDING` | Yes for `12-12` / `SUP-01..02` academic gates | Written approvals from `TS. PHAN THỊ THỂ` required for `SUP-01`, `SUP-02`, commitment & FIN-03 metrics. |
| `SRC-13` | Future User-Study Dataset (`N=15` Repeated Measures) & Consent Protocol | `Future Deliverable` | `FUTURE_DELIVERABLE` (`FIN-05`) | **NO** *(execution in FIN-05)* | Designed in [`USER_STUDY_PROTOCOL.md`](./USER_STUDY_PROTOCOL.md); actual data collection occurs in FIN-05. |

---

## 3. Recommended Local Storage & Security Policy

> [!CAUTION]
> **Security Finding (`git check-ignore -v .local`)**: `.gitignore` does **NOT** currently exclude `.local/`! Do **NOT** copy private `.docx`/`.drawio` files into `.local/graduation-inputs/` until `.local/` is added to `.gitignore` (or store them outside the repo working tree until ignored).

1. Ensure `.local/` is excluded via `.gitignore` **before** placing any private student/advisor files inside `.local/graduation-inputs/`.
2. Place missing primary sources (`SRC-01`–`SRC-05`, existing `W1–7`, existing thesis, `SRC-10` `.drawio` files) into `.local/graduation-inputs/`.
3. Record SHA-256 checksums once files arrive so FIN-07/FIN-09 submission audits verify template provenance without committing PII.
4. Keep official Vietnamese drafts inside `docs/finalization/FIN-03/` clean, UTF-8 encoded, with **blank signature blocks** (`[CHỜ KÝ]`).
