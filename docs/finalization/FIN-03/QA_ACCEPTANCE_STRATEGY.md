# QA Acceptance Strategy & Test Pyramid (`M07`, `M09`, `M11`, `G5`) — FIN-03

- **Document ID**: `FIN03-DOC-15`
- **Baseline Anchor**: `tec-20261201-130128-ee6b7f7` (`1,052/1,052` pass: `583` BE, `418` FE, `51` TEC self-tests; `75%` overall BE statement coverage)
- **Canonical Metrics Governed**: `M07.01`–`M07.04`, `M09`, `M11.01`–`M11.05`

---

## 1. Four-Layer Quality Assurance Pyramid

| Layer | Scope & Responsibility | Target Tools & Suites | Execution Owner | Cadence / Gate |
|---|---|---|---|---|
| **L1 — Static Quality & Security Hygiene** | Lint, strict TypeScript compile, duplication `<= 5%`, secret scanning, dependency CVE scanning | `ESLint`, `tsc --noEmit`, `ruff`, `jscpd` (or equivalent), `gitleaks`, `pip-audit`, `npm audit` | `Dũng` | Every PR & push to `main` (CI Stage 1–2) |
| **L2 — Backend & ML Unit / Service / Security Tests** | FastAPI services, auth hardening (`P0-04`..`P0-07`), 404 guards (`P0-08`), grounded explainer (`P0-11`), clean Option-A DB (`P0-02`), R2/HLS service mocks | `pytest` + `pytest-cov` (`backend/tests/`, incl. new `test_ratings.py`, `test_admin_users.py`, `test_seed.py`, security concurrency tests, `0` SQLite `ResourceWarning`s) | `Dũng` | Every PR + TEC baseline (`M07.01`, `M11.05`) |
| **L3 — Frontend Component, i18n & Player Unit Tests** | React pages, components, `HlsPlayer.tsx` (`P0-10`), EN/VI locale uniqueness & key parity (`P0-03`), Vitest line coverage | `Vitest` + `@testing-library/react` + `@vitest/coverage-v8` | `Dũng` (setup/player) & `Hoàng` (i18n/UI checks) | Every PR (`M07.02`, `M06.03`) |
| **L4 — Live Integration, E2E & Formal Manual Business QA** | Live `F09A` (`>=2` local videos) + Live `F09B` (`>=2` R2 uploads + `HeadObject` + cleanup `P0-12`), live HTTPS VPS `/health` smoke, Playwright/automated E2E + `Hoàng`'s formal manual business test suite | Live curl/Playwright smoke + structured manual TC execution log (`TC-MAN-01`..`TC-MAN-20+`) | `Hoàng` (manual lead) & `Dũng` (live R2/VPS infra) | `FIN-04`, `FIN-06`, Pre-`12-21`, Pre-`12-31` |

---

## 2. Explicit Coverage & Automation Formula Definitions

### 2.1 Backend Core-Module Statement Coverage (`M07.01`)
- **Explicit Core Denominator**: Total measurable statements across **critical product packages**:
  `backend/app/core/`, `backend/app/routers/`, and `backend/app/services/` (excluding one-off offline research/CLI experiment scripts that inflate or distort live product risk).
- **Acceptance Criteria**:
  1. Overall `backend/app` statement coverage **`>= 80%`** (up from `75%` baseline `~6,752/8,949`).
  2. Individual core module floor **`>= 75%`** across `auth_service.py`, `rating_service.py` *(was `38%`)*, `admin_users.py` *(was `39%`)*, `hls_service.py` *(was `67%`)*, `upload_session_service.py`, `explainer.py`, and `explainer_admin.py`.

### 2.2 Frontend Line/Statement Coverage (`M07.02`)
- **Tool**: `@vitest/coverage-v8` installed cleanly in `frontend/package.json`.
- **Acceptance Criteria**: `>= 65%` overall statement/line coverage across `frontend/src/{components,pages,services,utils}` AND `HlsPlayer.tsx >= 60%` (`P0-10`).

### 2.3 Approved Test-Case Automation Rate (`M07.04`)
$$\text{Automation Rate (\%)} = \frac{\text{Formal Automated TC IDs (BE Pytest + FE Vitest + Automated E2E)}}{\text{Total Approved Formal TC Inventory (Automated TCs + Manual Business TCs)}} \times 100$$
- **Minimum Threshold**: **`>= 70%`** (`FIN03_ACCEPTANCE`), computed strictly over the formal `FIN-04`/`FIN-06` TC Register (with zero phantom TCs and 100% pass rate `M07.03`).

---

## 3. Defect Severity Classification & Release Blocking Rules (`M09`, `G5`)

| Severity | Definition | Release Gate Impact |
|---|---|---|
| **P0 / Critical / Blocker** | Auth bypass, secret leak, DB corruption/migration crash, data-loss FK 500, broken `F09A`/`F09B`/`F10` playback, fabricated explanation, broken VPS deploy | **`0` permitted (`M09 = 0`)**. Blocks `12-21` demo readiness and blocks `12-31` submission (`G5`). |
| **P1 / High** | Major workflow error with workaround, missing permission check on secondary endpoint, broken localized label on primary view | **`0` permitted at `12-31` final submission**; any remaining at `12-21` must have approved mitigation note. |
| **P2 / Medium** | Minor layout overlap at unusual widths, non-critical console warning, minor admin sort annoyance | Documented in defect log; fixed in UX improvement cycle where time allows. |
| **P3 / Low** | Cosmetic spacing, stretch polish (`SHOULD`/`COULD` minor tweaks) | Logged cleanly; non-blocking (`G9` prevents risky last-minute changes). |
