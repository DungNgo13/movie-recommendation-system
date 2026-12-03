# Student Work Allocation & Measurable WBS Plan (`M02`, `G9`, `DEC-02`) — FIN-03

- **Document ID**: `FIN03-DOC-17`
- **Registered Students**: **Ngô Đình Dũng (`24810080`)** & **Nguyễn Thanh Hoàng (`24810082`)**
- **Supervisor**: **TS. PHAN THỊ THỂ**
- **Contribution Submission Milestone**: `2026-12-30` (`DEL-14`)
- **Machine-Readable Companion**: [`student_work_allocation.csv`](./student_work_allocation.csv)

---

## 1. Historical Separation, Remaining-Work Classification & Fair Accounting Rule

- **Classification Tag**: **`PROPOSED_REMAINING_WORK_ALLOCATION`** *(Applies strictly to remaining work packages from FIN-03 through FIN-10; NOT an approved historical contribution ratio!)*
- **Four Separate Accounting Layers (Never Conflated)**:
  1. **Remaining-work planning weights (`PROPOSED_REMAINING_WORK_ALLOCATION`)**: Planned future WBS breakdown (`WP-D01..12 = 55`, `WP-H01..10 = 45`, totaling exact `100.0` points).
  2. **Actual completed task weights**: Recorded only as packages finish verification (`accepted_weight / 100`).
  3. **Historical contribution evidence (`2026-03-19` → `ee6b7f7`)**: All `246` historical commits carry `lekimhanu8@gmail.com` (`Dũng`); historical weekly reports (`W1–7`) remain `BLOCKED_SOURCE_ACCESS`. **Historical commits/contributions must never be fabricated or re-attributed (`G4`).**
  4. **Final student contribution evaluation (`2026-12-30`, `M02`)**: Submitted before `12-30` (`DEL-14`) computed strictly from actual completed verified tasks and advisor sign-off — never forced artificially.

---

## 2. Work Package Plan — All 10 Mandatory Fields (`WP-D01`–`D12`, `WP-H01`–`H10`)

Schema fields: `wp_id`, `student_name`, `student_id`, `phase`, `deliverable_or_task`, `wbs_weight`, `due_date`, `reviewer_or_approver`, `verification_evidence`, `status`.

### 2.1 Ngô Đình Dũng (`24810080`) — 12 Work Packages (`55` WBS Points)

| `wp_id` | `student_name` | `student_id` | `phase` | `deliverable_or_task` | `wbs_weight` | `due_date` | `reviewer_or_approver` | `verification_evidence` | `status` |
|---|---|---|---|---|---:|---|---|---|---|
| `WP-D01` | Ngô Đình Dũng | `24810080` | `FIN-03` | Reconcile primary `.docx`/`.drawio`, finalize `M01`–`M14`, lock commitment draft (`12-12`) | `4` | `2026-12-08` | Owner / `TS. PHAN THỊ THỂ` | Signed `12-12` forms + `.local` SHA manifest | `IN_PROGRESS` |
| `WP-D02` | Ngô Đình Dũng | `24810080` | `FIN-04` | DB Bootstrap `Option A` (`P0-02`), `seed.py` fix (`P0-01`), `requirements.txt` (`P0-09`), `/health` & hygiene (`FIN4-09`) | `5` | `2026-12-07` | CI + Self-Audit / Supervisor | Fresh PG `alembic upgrade head && seed.py` + `test_seed.py` | `PENDING_FIN04` |
| `WP-D03` | Ngô Đình Dũng | `24810080` | `FIN-04` | API 404 FK integrity checks (`P0-08` on ratings/favorites/history) + `test_ratings.py`, `test_admin_users.py` | `4` | `2026-12-08` | CI / `TS. PHAN THỊ THỂ` | `pytest` coverage `>= 80%` overall, `>= 75%` core | `PENDING_FIN04` |
| `WP-D04` | Ngô Đình Dũng | `24810080` | `FIN-04` | Auth & security hardening (`P0-04`..`P0-07`: `suspect`, JWT `purpose`, atomic confirm, rate limit) | `6` | `2026-12-09` | CI Security Suite / Supervisor | Concurrency replay + lockout + `429` tests green | `PENDING_FIN04` |
| `WP-D05` | Ngô Đình Dũng | `24810080` | `FIN-04` | Grounded explanations (`P0-11` EN/VI user & admin) + `HlsPlayer.test.tsx` (`P0-10` FE) + locale merge (`P0-03` review) | `5` | `2026-12-11` | CI + `Hoàng` UI verify | `P0-11` scenario assertions + `HlsPlayer.test.tsx` pass | `PENDING_FIN04` |
| `WP-D06` | Ngô Đình Dũng | `24810080` | `FIN-04` | Local `F09A` + **Live Cloudflare R2 `F09B` E2E (`P0-12`)** + `tmp_sources` cleanup + `P0-10` server runs | `5` | `2026-12-12` | `Hoàng` playback check + Supervisor | Redacted R2 logs, `HeadObject`, `2/2 F09A` + `2/2 F09B` HLS | `PENDING_FIN04` |
| `WP-D07` | Ngô Đình Dũng | `24810080` | `FIN-05` | Popularity offline baseline (`ml-latest-small`) + 5 personas + Round 1->Round 2 UX/RecSys fix PRs (`>=1` cycle) | `5` | `2026-12-19` | `TS. PHAN THỊ THỂ` | Offline Pop comparison + improvement PR + matched before/after | `PENDING_FIN05` |
| `WP-D08` | Ngô Đình Dũng | `24810080` | `FIN-04 / FIN-06` | Early GitHub Actions 7-stage CI/CD + CD to `https://tltn.laetus.io.vn` + secrets/CVE scans + rollback drill | `6` | `2026-12-15` | CI Logs / Live VPS Check | `>= 3` green CD deploys, `/health` 200, `<= 15m` rollback | `PENDING_FIN04` |
| `WP-D09` | Ngô Đình Dũng | `24810080` | `FIN-06` | Live VPS HTTP load & performance benchmark (`M10.01`–`M10.03`, warm/cold) + static quality gates (`ruff`, `jscpd`) | `4` | `2026-12-23` | CI / Performance Report | JSON/CSV `k6`/`locust` logs + `M10` report | `PENDING_FIN06` |
| `WP-D10` | Ngô Đình Dũng | `24810080` | `FIN-07` | Technical SDD, Architecture/UML `.drawio` sync, API specs, AI Usage technical entries (`M13`), Thesis tech chapters | `4` | `2026-12-29` | `TS. PHAN THỊ THỂ` | Synced diagrams + Thesis Chapters 2–4 + `14`-col AI logs | `PENDING_FIN07` |
| `WP-D11` | Ngô Đình Dũng | `24810080` | `FIN-08` | Reviewer Presentation technical architecture/live demo + reviewer-defect triage (`2026-12-21`) | `3` | `2026-12-21` | Reviewer / `TS. PHAN THỊ THỂ` | Live demo + deck + defect closure list | `PENDING_FIN08` |
| `WP-D12` | Ngô Đình Dũng | `24810080` | `FIN-09 / FIN-10` | Final submission archive (`12-31`), committee demo creds setup, mock Q&A walkthrough & Final Defense (`01-21`) | `4` | `2027-01-21` | `TS. PHAN THỊ THỂ` & Committee | Final tag + SHA manifest + `M13.02` walkthrough pass | `PENDING_FIN09` |

*(Check sum for Dũng: `4+5+4+6+5+5+5+6+4+4+3+4 = 55`)*

### 2.2 Nguyễn Thanh Hoàng (`24810082`) — 10 Work Packages (`45` WBS Points)

| `wp_id` | `student_name` | `student_id` | `phase` | `deliverable_or_task` | `wbs_weight` | `due_date` | `reviewer_or_approver` | `verification_evidence` | `status` |
|---|---|---|---|---|---:|---|---|---|---|
| `WP-H01` | Nguyễn Thanh Hoàng | `24810082` | `FIN-03` | Prepare `KPI-01`..`07` review, formal business UC descriptions & alignment review for `12-12` academic drafts | `4` | `2026-12-09` | `Dũng` + `TS. PHAN THỊ THỂ` | Reviewed business UC notes + `12-12` signed docs | `IN_PROGRESS` |
| `WP-H02` | Nguyễn Thanh Hoàng | `24810082` | `FIN-04` | Prepare `>= 4` licensed MP4 test videos (`2 F09A`, `2 F09B`) w/ `ffprobe` + rights log; fix/verify EN/VI localization parity (`P0-03` + UI sweep) | `5` | `2026-12-10` | `Dũng` (code merge) + Supervisor | Rights matrix CSV + sample metadata + PR merged cleanly | `PENDING_FIN04` |
| `WP-H03` | Nguyễn Thanh Hoàng | `24810082` | `FIN-04 / FIN-06` | Author formal manual business Test Cases (`TC-MAN-01`..`25+`) & execute browser QA across desktop/mobile (`375px`/`1280px`) & `F09A`/`F09B`/`F10` playback | `5` | `2026-12-16` | `Dũng` + Supervisor | Executed manual TC log (`%` pass) + browser screenshots | `PENDING_FIN04` |
| `WP-H04` | Nguyễn Thanh Hoàng | `24810082` | `FIN-05` | Conduct & document `>= 3` real stakeholder consultations (`STK-01`..`03`) & `>= 3` competitor benchmark matrix (`TC1`) | `4` | `2026-12-15` | `Dũng` + `TS. PHAN THỊ THỂ` | Dated anonymized interview notes + competitor comparison | `PENDING_FIN05` |
| `WP-H05` | Nguyễn Thanh Hoàng | `24810082` | `FIN-05` | Recruit **`15` non-classmate real target users (`P01..P15`)**, consents, coordinate **Round 1 Baseline** 5-task sessions + `SUS` | `6` | `2026-12-16` | `Dũng` + `TS. PHAN THỊ THỂ` | Anonymized consent register + raw Round 1 CSV/JSON (`0` fake users) | `PENDING_FIN05` |
| `WP-H06` | Nguyễn Thanh Hoàng | `24810082` | `FIN-05` | Coordinate **Round 2 Post-Improvement** re-evaluation with **same `15` users**, attrition/learning log & matched before/after dataset | `6` | `2026-12-26` | `Dũng` + `TS. PHAN THỊ THỂ` | Matched `15`-user Round 1 vs Round 2 dataset + improvement register | `PENDING_FIN05` |
| `WP-H07` | Nguyễn Thanh Hoàng | `24810082` | `FIN-04 / FIN-07` | Coordinate & draft mandatory weekly progress reports (`W10 12-14`, `W12 12-28`, `W14 01-11`) & track milestone checklist (`M14.01`) | `4` | `2027-01-11` | `Dũng` + `TS. PHAN THỊ THỂ` | Submitted W10, W12, W14 DOCX/PDFs on/before deadlines | `PENDING_FIN04` |
| `WP-H08` | Nguyễn Thanh Hoàng | `24810082` | `FIN-07` | Author Guest/User/Admin Bilingual User Manuals, Problem Analysis (Ch. 1) & Empirical User Evaluation (Ch. 5) sections in thesis (`Bao cao KLTN`) | `5` | `2026-12-29` | `Dũng` + `TS. PHAN THỊ THỂ` | Thesis Chapters 1 & 5 + illustrated Admin/User guides | `PENDING_FIN07` |
| `WP-H09` | Nguyễn Thanh Hoàng | `24810082` | `FIN-07 / FIN-08` | Maintain own authentic `AI_USAGE_LOG` entries (`M13.01`), prepare functional demo script & co-present Reviewer Presentation (`12-21`) | `3` | `2026-12-21` | `Dũng` + Reviewer | Valid AI log rows + `12-21` functional demo walkthrough | `PENDING_FIN07` |
| `WP-H10` | Nguyễn Thanh Hoàng | `24810082` | `FIN-09 / FIN-10` | Reconcile final contribution table (`12-30`), verify formatting/citations for `12-31` upload, pass code/product walkthrough (`M13.02`) & Final Defense (`01-21`) | `3` | `2027-01-21` | `TS. PHAN THỊ THỂ` & Committee | Passed `M13.02` defense prep + final `01-21` presentation | `PENDING_FIN09` |

*(Check sum for Hoàng: `4+5+5+4+6+6+4+5+3+3 = 45`. Total `55 + 45 = 100` exact!)*
