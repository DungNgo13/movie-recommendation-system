# Graduation Deliverable Scope Matrix — MovSug Finalization (FIN-02 v1.1)

| Field | Value |
|---|---|
| **Document Status** | **`OWNER_APPROVED`** (`DEC-01`–`DEC-09` integrated `2026-12-02`) |
| **Official Source Verification** | **`BLOCKED_SOURCE_ACCESS`** (Raw `.docx`/`.drawio` files in ChatGPT Project absent locally; aligned using verified rubric extracts from prompt) |
| **Supervisor Approval** | **`PENDING`** |

---

## Deliverable Inventory (Mandatory School Requirements vs. Recommended Implementation Tools)

| ID | Deliverable | Classification | Recommended Format / Tool | Current Status | Target Phase / Date | Gap / Next Action |
|---|---|---|---|---|---|---|
| **DEL-01** | Final Product Commitment (`MovSug_Ban_cam_ket_san_pham_va_metric`) | `MANDATORY_SCHOOL_REQ` (`G1`) | Markdown + signed `.docx` / PDF | `DRAFT_IN_FIN03` (raw draft `.docx` `BLOCKED_SOURCE_ACCESS`) | **FIN-03** (`2026-12-12`) | Inspect owner draft `.docx` via `.local/graduation-inputs/`; obtain G1 supervisor confirmation |
| **DEL-02** | Requirements Specification (`SRS`) | `MANDATORY_SCHOOL_REQ` (`TC2.1`) | Formal SRS in thesis + `Mục tiêu` + AC | `PARTIAL` (`AC-*` ready in FIN-03) | **FIN-07** (`2026-12-31`) | Sync business rules, NFRs, & F01–F10 into thesis |
| **DEL-03** | System Design Document (`SDD`) | `MANDATORY_SCHOOL_REQ` (`TC2.1`) | Data dictionary (12 tables), API spec (16 routers), ADR | `PARTIAL` (`ARCHITECTURE_SCOPE_BASELINE` updated) | **FIN-07** (`2026-12-31`) | Reconcile & add formal data dictionary & ADRs |
| **DEL-04** | Architecture & UML Diagrams | `MANDATORY_SCHOOL_REQ` (`TC2.1`) | Existing `Architecture Diagram.drawio`, `Use Case UML.drawio` + ERD + Sequence | `BLOCKED_SOURCE_ACCESS` (`.drawio` files absent locally) | **FIN-07** (`2026-12-31`) | Import existing `.drawio` files, verify 100% diagram-to-code consistency |
| **DEL-05** | Test Plan & Test-Case Inventory | `MANDATORY_SCHOOL_REQ` (`TC2.5`, `G5`) | TEC + `pytest` + `Vitest` + E2E + Hoàng's manual business TCs | `STRONG_PARTIAL` (`1,052` auto tests; missing `ratings`, `admin_users`, `HlsPlayer`, E2E, manual log) | **FIN-04 / FIN-06** | Add missing automated suites + execute manual business TCs |
| **DEL-06** | Coverage & Static-Analysis Reports | `MANDATORY_SCHOOL_REQ` (`TC2.4`, `TC2.5`) | `pytest-cov` (75%), `@vitest/coverage-v8`, `ESLint`, `tsc`, `ruff`, duplication | `PARTIAL` (`@vitest/coverage-v8`, `ruff`, duplication `NOT_CONFIGURED`) | **FIN-06** | Configure missing tools & archive reports in FIN-06 |
| **DEL-07** | Secret-Scanning & Dep-Scan Report | `MANDATORY_SCHOOL_REQ` (`TC2.4`, `TC2.6 L5`) | `gitleaks`/`detect-secrets` + `pip-audit` + `npm audit` | `PARTIAL` (manual `git grep=0`; automated tools `NOT_CONFIGURED`) | **FIN-06** | Run automated secret & CVE scans in CI |
| **DEL-08** | Coding Conventions & Tech Debt | `MANDATORY_SCHOOL_REQ` (`TC2.4`) | [PROJECT_RULES.md](../../../PROJECT_RULES.md) + linter configs + tech debt register | `CODE_PRESENT` | **FIN-07** | Consolidate conventions, handover doc & debt register |
| **DEL-09** | AI Usage Log (`TC2.3`) | `MANDATORY_SCHOOL_REQ` (`TC2.3`, `G3`, `G4`) | Authentic log traceable to commits + >=5 real AI defect catches | `FRAMEWORK_IN_FIN03` | **FIN-07** | Owner & Dũng/Hoàng populate real prompt/audit entries (never fabricate) |
| **DEL-10** | CI/CD Pipeline & VPS Deployment (`DEC-03`) | `MANDATORY_SCOPE` (`TC2.6`, `G6`) | GitHub Actions (6+ stages) -> VPS `https://tltn.laetus.io.vn` *(Docker optional `DEC-09` with L5 caveat)* | `NOT_CONFIGURED` | **FIN-06** (early start FIN-04) | Build CI/CD pipeline early; record legitimate deployments, rollback & logs |
| **DEL-11** | Deployment URL, Health Checks & Rollback | `MANDATORY_SCOPE` (`DEC-03`, `TC2.2`, `TC2.6`) | `https://tltn.laetus.io.vn` + `GET /api/v1/health` + local fallback | `NOT_VERIFIED` (`/health` missing; VPS access unchecked) | **FIN-04 / FIN-06** | Implement `/health`, verify VPS, test rollback & committee access |
| **DEL-12** | Real-User Experiment Protocol & Report | `MANDATORY_SCHOOL_REQ` (`DEC-08`, `TC2.7`, `G7`) | 15 real target users (not only classmates), SUS >= 80, completion >= 90%, >=1 improvement cycle | `PROTOCOL_IN_FIN03` (`0` real users run) | **FIN-05** | Recruit 15 users (`Hoàng`), run tasks + improvement cycle + before/after |
| **DEL-13** | Graduation Thesis Document (`Bao cao KLTN`) | `MANDATORY_SCHOOL_REQ` (`TC4`) | `Bao cao KLTN...docx` synced with verified stats, >=5 foreign refs, <=20% similarity | `BLOCKED_SOURCE_ACCESS` | **FIN-07 / FIN-09** (`2026-12-31`) | Obtain existing DOCX, update & verify citations/figures |
| **DEL-14** | Student Contribution Evidence | `MANDATORY_SCHOOL_REQ` (`G9`, `2026-12-30`) | `STUDENT_WORK_ALLOCATION_PLAN` + Git + verified task evidence (`Ngô Đình Dũng`, `Nguyễn Thanh Hoàng`) | `DEFINED_IN_FIN02_FIN03` | **FIN-07 / FIN-09** (`2026-12-30`) | Track authentic completed weights without fabricating equal split |
| **DEL-15** | Weekly Reports & Supervisor Confirmations | `MANDATORY_SCHOOL_REQ` (`G1`, `G2`) | `Báo cáo tuần 1–7.docx` + Weeks 10 (`12-14`), 12 (`12-28`), 14 (`01-11`) + G1 confirmation | `BLOCKED_SOURCE_ACCESS` | Ongoing (`12-14`, `12-28`, `01-11`) | Obtain weekly 1–7 docs; Hoàng coordinates Weeks 10/12/14 drafts |
| **DEL-16** | Reviewer Presentation & Defense Evidence | `MANDATORY_SCHOOL_REQ` (`TC3`, `TC5`, `G8`) | Slide deck, live/backup demo (`F09A`+`F09B`+RecSys), committee access, Q&A | `NOT_STARTED` | **FIN-08** (`12-21`), **FIN-10** (`01-21`) | Prepare demo & slides after P0 stabilization & early CI/user-study results |
