# Revised Finalization Schedule & Critical Path (`2026-12-02` → `2027-01-21`) — FIN-03

- **Document ID**: `FIN03-DOC-19`
- **Planning Date**: `2026-12-02` (`10 days` to `2026-12-12`, `19 days` to `2026-12-21`, `29 days` to `2026-12-31`)

---

## 1. Mandatory University Milestones (`G2`, `G10`)

| Date | Mandatory Milestone | Supporting Phases | Assigned Leads | Hard Readiness Requirement |
|---|---|---|---|---|
| **`2026-12-12`** | **Objectives, Scope & Final Commitment Submission** | `FIN-02`, `FIN-03` | `Dũng` + `Hoàng` + `TS. PHAN THỊ THỂ` | Signed `DOC-23..25`, `SUP-01` (`G1` before 50% implementation time), `SUP-02` Docker decision |
| **`2026-12-14`** | **Required Week 10 Progress Report** | `FIN-04`, `FIN-05` Prep | `Hoàng` (draft) / `Dũng` (tech sync) | Summary of `P0-01`..`P0-12` progress, Round 1 (`15`-user) launch, CI/CD bootstrapping |
| **`2026-12-21`** | **Reviewer Presentation (`Bảo vệ thử / Phản biện`)** | `FIN-04`, `FIN-05` (Round 1), `FIN-06` (CI/CD), `FIN-08` | Both students | Zero open `P0` defects (`M09=0`), live VPS demo (`F09A`+`F09B`+RecSys), Round 1 findings & improvement plan |
| **`2026-12-28`** | **Required Week 12 Progress Report** | `FIN-05`, `FIN-06`, `FIN-07` | `Hoàng` (draft) / `Dũng` (review) | Repeated-measures Round 2 complete (`N=15` matched), M10 perf benchmarks, thesis assembly status |
| **`2026-12-30`** | **Student Contribution & WBS Submission** | `FIN-07` | Both + `TS. PHAN THỊ THỂ` | Verified `M02` WBS weights, PR/artifact proofs (no fabricated split) |
| **`2026-12-31`** | **Final Thesis & Evidence Archive Submission** | `FIN-07`, `FIN-09` | Both students | `Bao cao KLTN` (`>=5` foreign refs, `<=20%` similarity), complete QA/AI/Study evidence |
| **`2027-01-11`** | **Required Week 14 Progress Report** | `FIN-09` / `FIN-10` | `Hoàng` (draft) / `Dũng` (review) | Committee env verification, final polish check, Q&A rehearsal progress |
| **`2027-01-21`** | **Final Defense (`Bảo vệ khóa luận`)** | `FIN-10` | Both students | Live `https://tltn.laetus.io.vn` + local fallback ready, `M13.02` defense mastery |

---

## 2. Parallel Execution Gantt Schedule (Dec 2 → Jan 21)

```text
Date Window       Track A (Dũng: Backend, Security, CI/CD)       Track B (Hoàng: Assets, QA, Users, Docs)
----------------  --------------------------------------------   ---------------------------------------------
Dec 02 – Dec 06   FIN-03 Approval + Source Unblock (.local)      Stakeholder Prep + Source 4 Licensed MP4s (F09A/B)
Dec 04 – Dec 10   FIN-04 P0-01..09 (DB/Seed/Auth/404/Explainer)  Merge P0-03 i18n + Manual TC Plan + STK-01..03
Dec 08 – Dec 12   P0-10/12 Live F09A+R2 HLS + Early CI/CD (VPS)  Final Check 12-12 Drafts + Recruit N=15 Users (P01..15)
  >>> 2026-12-12  HARD GATE 1: Commitment, Objectives, Scope + SUP-01 / SUP-02 Signed <<<
Dec 13 – Dec 16   CI/CD stabilization + FinOps/Rollback drill    W10 Report (12-14) + Browser/Mobile QA + Round 1 (N=15)
Dec 17 – Dec 20   Round 1->2 UX/RecSys Improvement Fix + Pop BL  Reviewer Deck Assembly + Demo Dry-Run (F09A+F09B)
  >>> 2026-12-21  HARD GATE 2: Reviewer Presentation + Live VPS Demo + Reviewer Feedback Log <<<
Dec 22 – Dec 26   Reviewer Fixes + M10 HTTP Load Perf Tests      Round 2 Repeated-Measures Re-Test (Same N=15) + Matched SUS
Dec 27 – Dec 30   SDD/.drawio/RTM + AI Log + WBS Audit (12-30)   W12 (12-28) + Thesis Ch.1 & Ch.5 + User Manuals
  >>> 2026-12-30  HARD GATE 3: Contribution Allocation Submission (M02 Verified Weights) <<<
  >>> 2026-12-31  HARD GATE 4: Final Thesis, Plagiarism Check & Evidence Submission <<<
Jan 01 – Jan 15   Freeze Main Branch + Committee Demo Accounts   W14 Report (01-11) + Dual-Student Q&A Mock Drills
  >>> 2027-01-21  HARD GATE 5: Final Defense (LIVE VPS + Offline Backup Verified) <<<
```

---

## 3. Critical Path & Slippage Contingencies

- **Critical Path**: `FIN-03R Approval + Source Unblock (12-06)` → `P0-01/02/04..07 DB & Security (12-09)` → `P0-10/P0-12 Local+R2 HLS & Early VPS CD (12-12..15)` → `Round 1 (15 users) + >=1 Fix Cycle + Round 2 Matched (12-12..26)` → `Reviewer Demo (12-21)` → `Thesis & Evidence (12-31)` → `Defense (01-21)`.
- **Slippage Rule**: If `P0-12` (live Cloudflare R2 bucket CORS/env) hits external account delay past `12-11`, prioritize `P0-01..11` + CI/CD for `12-14` while locking an immediate isolated R2 troubleshooting block before `12-18` (never quietly drop `F09B`, which is `MUST` per `DEC-06`).
