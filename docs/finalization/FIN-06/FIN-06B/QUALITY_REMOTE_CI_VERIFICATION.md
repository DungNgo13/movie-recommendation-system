# FIN-06B Remote GitHub Actions CI Verification Report (`FIN-06B-R1` -> `FIN-06B-R2`)

| Field | Value |
|---|---|
| **Repository** | `DungNgo13/movie-recommendation-system` |
| **Branch Pushed** | `quality/fin-06b-quality-security-gates` |
| **Latest Passing Implementation Run (`FIN-06B-R2`)** | [`48022331843`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/48022331843) (Trigger `push`, **`6/6` jobs `success`**) |
| **FIN-06B-R2 Remotely Tested Implementation SHA** | `1adb825f42822a86373255b074ab204f06f5f4d3` |
| **Overall Workflow Conclusion (`48022331843`)** | **`success`** *(Step 12 `pip-audit -r backend/requirements.txt --desc on` passed cleanly with `0` vulnerabilities after migrating `python-jose` -> `PyJWT==2.15.1`)* |
| **Archived Prior Baseline Runs (`FIN-06B-R1`)** | [`47764993985`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47764993985) & [`47764984833`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47764984833) on `bb69d3cc` (`5/6` `success`; failed Step 12 `pip-audit`), [`47764289938`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47764289938) on `83007192` (`5/6` `success`; failed Step 12 `pip-audit`), [`47763887772`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47763887772) on `87a4b33e` (multi-dir `gitleaks dir` CLI bug fixed in `8300719`) |

---

## 1. Passing `FIN-06B-R2` Run `48022331843` (`1adb825f42822a86373255b074ab204f06f5f4d3`)

| Job Name | Job ID | Conclusion | Remote Verified Output & Metrics |
|---|---|---|---|
| **Backend Linux (3.12)** | `147326252728` | **`success`** | `669 passed, 16 skipped, 2 warnings in 79.23s`; coverage `79%` (`9,810` stmts, `2,068` miss); `requirements-research.txt` installed cleanly + `pip check` (`No broken requirements found.`) |
| **Backend Linux (3.14)** | `147326252690` | **`success`** | `669 passed, 16 skipped, 7 warnings in 69.48s`; coverage `79%` (`9,677` stmts, `2,070` miss); `pip check` pass |
| **PostgreSQL Integration (PG 16)** | `147326252626` | **`success`** | Ephemeral `postgres:16-alpine` (`REQUIRE_POSTGRES_TESTS=1`), `init_db.py` + `validate_migration_pg.py` (`RESULT: PASS`), `21 passed, 23 deselected, 1 warning in 22.93s`, **`PostgreSQL JUnit Gate: tests=21, failures=0, errors=0, skipped=0`** |
| **Frontend Verification (Node 24)** | `147326252610` | **`success`** | `npm ci` (`0` audit vulns), ESLint `0`, `tsc --noEmit` `0`, `34` test files / **`467 passed`**, Lines **`70.06%`** (`1,926/2,749`), Stmts `67.21%` (`2,048/3,047`), Funcs `62.92%` (`387/615`), Branches `54.13%` (`1,217/2,248`), Vite build **`381ms`** |
| **TEC Safe Verification & Self-Tests** | `147326252149` | **`success`** | `test_center doctor` + `all-safe` (`669/685` BE in `93.19s`, `467/467` FE in `11.97s`) + **`51 passed in 0.21s`** TEC self-tests |
| **Quality & Security Gates (FIN-06B)** | `147326252601` | **`success`** | Ruff crit `0`, Ruff debt **`869`** (`<=871`), Bandit `0 HIGH` (`3` FP `B608` / `34 LOW`), `npm audit` **`0`**, `jscpd <=3%`, `gitleaks` git raw `2` `non_fp=0` / dir hits `0`, **`pip-audit -r backend/requirements.txt --desc on`**: **`No known vulnerabilities found`** |

Uploaded artifact bundles on Run `48022331843`: `backend-linux-py3.12` (`37,862` B), `backend-linux-py3.14` (`36,804` B), `postgres-integration-artifacts` (`3,420` B), `frontend-verification-artifacts` (`19,500` B), `tec-verification-artifacts` (`59,012` B), `quality-security-gate-artifacts` (`70,615` B).

---

## 2. Preserved Prior `FIN-06B-R1` Run `47764289938` Job-Level Outcomes (`83007192`)

| Job Name | Job ID | Conclusion | Remote Verified Output & Metrics |
|---|---|---|---|
| **Backend Linux (3.12)** | `146445760060` | **`success`** | `664 passed, 16 skipped, 1 warning in 95.83s`; coverage `79%` (`9,802` stmts, `2,075` miss = `78.83%`); `requirements-research.txt` installed cleanly + `pip check` pass |
| **Backend Linux (3.14)** | `146445759770` | **`success`** | `664 passed, 16 skipped, 5 warnings in 79.95s`; coverage `79%` (`9,669` stmts, `2,077` miss = `78.52%`); `pip check` pass |
| **PostgreSQL Integration (PG 16)** | `146445760058` | **`success`** | Ephemeral `postgres:16-alpine` (`REQUIRE_POSTGRES_TESTS=1`), Option A `init_db.py` + `validate_migration_pg.py` pass, **`PostgreSQL JUnit Gate: tests=21, failures=0, errors=0, skipped=0`** |
| **Frontend Verification (Node 24)** | `146445760008` | **`success`** | `npm ci` (`0` audit vulns), ESLint `0`, `tsc --noEmit` `0`, `34` test files / **`467 passed`**, coverage Lines **`70.06%`** (`1,926/2,749`), Stmts `67.21%`, Funcs `62.92%`, Branches `54.13%`, Vite build **`380ms`** |
| **TEC Safe Verification & Self-Tests** | `146445760150` | **`success`** | `test_center doctor` + `run --suite all-safe` (`664/680` BE, `467/467` FE) + **`51 passed in 0.17s`** TEC self-tests |
| **Quality & Security Gates (FIN-06B)** | `146445760053` | **`failure`** | Steps 6–11 **`success`**, Step 12 (`pip-audit`) **`failure`** (`Found 3 known vulnerabilities in 2 packages`), Step 13 artifacts uploaded (`if: always()`) |

---

## 2. Step-by-Step Breakdown of `Quality & Security Gates (FIN-06B)` (`146445760053`)

| Step # | Gate Name | Conclusion | Exact Verified Outcome |
|---:|---|---|---|
| `6` | `[Blocking] Ruff critical logic & syntax gate` | **`success`** | `All checks passed!` (`E9,F63,F7,F82 = 0`) |
| `7` | `[Baseline & Regression Ceiling] Ruff configured quality & style debt audit` | **`success`** | `871 (ceiling=871)` (`UP045:263, I001:132, W293:93, F401:86, UP017:61, UP006:55, E402:44, F841:33, UP035:28, F541:18`) |
| `8` | `[Blocking] Bandit SAST gate (fail on HIGH or unapproved MEDIUM)` | **`success`** | `{'LOW': 34, 'MEDIUM': 3}` (`0 HIGH`; all `3 MEDIUM` are verified `B608` on `migrate_sqlite_to_pg.py` fixed `TABLE_ORDER`) |
| `9` | `[Blocking] Frontend npm runtime & critical dependency audit` | **`success`** | `found 0 vulnerabilities` (`--omit=dev --audit-level=high` & `--audit-level=critical`) |
| `10` | `[Blocking] Code duplication gate (jscpd <= 3%)` | **`success`** | Exact duplication well below `3%` threshold (`1.8663%` local verified) |
| `11` | `[Blocking] Git history & working-tree secret scan (gitleaks)` | **`success`** | `gitleaks Git history raw=2 non_fp=0; dir hits=0` (`fetch-depth: 0`, full `261` remote commits scanned) |
| `12` | `[Blocking Pending Owner Decision] Python dependency audit (pip-audit)` | **`failure`** | `Found 3 known vulnerabilities in 2 packages` (`EXP-FIN06B-01` `python-jose 3.5.0`, `EXP-FIN06B-02` `ecdsa 0.19.2`, both `fix_versions=[]`, **`PENDING_OWNER_APPROVAL`**) |
| `13` | `Upload FIN-06B quality & security artifacts` | **`success`** | Uploaded `quality-security-gate-artifacts` (`71,363` bytes) |

All 6 workflow artifact bundles exist on GitHub Actions Run `47764289938`: `backend-linux-py3.12` (`37,912` B), `backend-linux-py3.14` (`36,851` B), `postgres-integration-artifacts` (`3,455` B), `frontend-verification-artifacts` (`19,416` B), `tec-verification-artifacts` (`58,574` B), `quality-security-gate-artifacts` (`71,363` B).

---

## 3. Preserved Archived Run Evidence (`47763887772` on `87a4b33e`)

In archived Run [`47763887772`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/47763887772), `Backend Linux (3.12)` (`146444490531`), `Backend Linux (3.14)` (`146444490402`), `PostgreSQL Integration (PG 16)` (`146444490651`), `Frontend Verification (Node 24)` (`146444490460`), and `TEC Safe Verification & Self-Tests` (`146444490514`) all concluded **`success`**. Job `146444490178` (`Quality & Security Gates`) failed at Step 11 because `/tmp/gitleaks dir` was invoked with multiple directory arguments in one invocation (causing `gitleaks` to scan `.` including `.git/`), which was cleanly fixed in commit `8300719`.
