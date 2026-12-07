# FIN-06B Static Analysis, Security, Dependency & Duplication Report

| Field | Value |
|---|---|
| **Branch** | `quality/fin-06b-quality-security-gates` (`f4c1314d` FIN-06B base -> `87a4b33e` FIN-06B-R1 checkpoint) |
| **Tools Pinned** | `ruff==0.17.6`, `bandit==1.9.4`, `pip-audit==2.10.1` (`backend/requirements-dev.txt`), `@vitest/coverage-v8@^4.1.1` (`4.1.12` in `frontend/package-lock.json`), `gitleaks 8.30.1`, `jscpd 4.0.8` |
| **Git Clone Check** | `git rev-parse --is-shallow-repository` = `false`; `5` local branches (`262` commits across all refs, `259` commits scanned on `HEAD` branch history, `0` tags) |

---

## 1. Python Lint (`ruff 0.17.6`)

- Configuration defined cleanly in [backend/pyproject.toml](../../../../backend/pyproject.toml) targeting Python `3.12+` with `select = ["E", "F", "W", "B", "I", "UP"]` and documented ignores `E501` (line length) and `B008` (FastAPI `Depends()`/`Query()`/`File()` parameters).
- Measured across `44,511` Python LOC (`backend/app`, `backend/scripts`, `backend/tests`):

| Stage | Total Findings | Findings / KLOC | Family Breakdown | Critical Blocking Rules (`E9,F63,F7,F82`) |
|---|---:|---:|---|---:|
| **Raw default pre-config scan** | `951` | `21.37` | Default rule set prior to `B008`/`E501` config | `0` |
| **Configured BEFORE (`pyproject.toml`)** | `889` | `19.97` | `UP`: `428`, `I`: `137`, `F`: `149` (`F401:98`, `F841:33`, `F541:18`), `W`: `95`, `E`: `55`, `B`: `25` | `0` |
| **Configured AFTER dead-import cleanup** | **`871`** | **`19.57`** | `UP`: `427`, `I`: `132`, `F`: `137` (`F401:86`, `F841:33`, `F541:18`), `W`: `95`, `E`: `55`, `B`: `25` | **`0` (`All checks passed!`)** |

- Safe dead-import & import-order cleanups applied without noisy mass reformatting:
  - `backend/app/services/recommendation/embeddings.py`: removed unused `Literal`, sorted imports (`collections.abc.Sequence`).
  - `backend/app/recommendation_evaluation/dataset.py`: removed unused `Literal`, `json`, `os`, sorted imports.
  - `backend/app/routers/movies.py:196`: removed unused `process_hls_conversion`, `queue_size` imports.
  - `backend/app/schemas/{favorite.py,movie.py,watch_progress.py}`, `backend/app/services/recommendation/text_builder.py`, `backend/scripts/migrate_sqlite_to_pg.py`: removed unused `datetime`, `model_validator`, `UUID`, `field`, `inspect`.
  - `backend/tests/test_admin_users.py` & `backend/tests/test_core_services_coverage.py`: **`0` Ruff findings**.
- Remaining `871` findings represent deliberate legacy/style & type-modernization debt (`UP045 Optional->|None`: `263`, `I001`: `132`, `W293`: `93`, research module `F401`/`F841`: mostly offline evaluation scripts) tracked as non-blocking CI baseline artifact while `E9,F63,F7,F82` runs as a strict blocking CI gate.

---

## 2. Frontend ESLint & TypeScript (`tsc`)

| Tool | BEFORE | AFTER | Notes |
|---|---|---|---|
| **ESLint (`npm run lint`)** | `0` errors (`3` warnings when stale `frontend/coverage` existed) | **`0` errors, `0` warnings** | Verified cleanly with coverage output redirected outside tracked source tree |
| **TypeScript (`npx tsc --noEmit`)** | `0` errors | **`0` errors** | Caught and fixed `AuthUser.status` & `AdminAuditLog` test mock strictness before final run |
| **Production Build (`npm run build`)** | Pass | **`✓ built in 277ms`** (`tsc -b && vite build`) | Clean production JS bundle (`1,098.18 kB` / `330.09 kB` gzip) |

---

## 3. Python SAST (`bandit 1.9.4`)

Scanned targets: `backend/app` and `backend/scripts`.

| Scan | Total | `HIGH` | `MEDIUM` | `LOW` | Parser Warnings |
|---|---:|---:|---:|---:|---:|
| **BEFORE (`bandit_before.json`)** | `39` | `1` (`B324`) | `4` (`1x B310`, `3x B608`) | `34` | `0` |
| **AFTER (`bandit_after.json`)** | **`37`** | **`0`** | **`3`** (`3x B608` verified FP) | `34` | **`0`** |

Detailed Finding Disposition:
1. **`B324 [HIGH] — FIXED`** (`backend/app/services/recommendation/embeddings.py:278`): Non-cryptographic deterministic text vector hashing called `hashlib.md5(...)` without `usedforsecurity=False` (would raise `ValueError` on FIPS-enabled Python builds). Added `usedforsecurity=False` (vector output unchanged bit-for-bit).
2. **`B310 [MEDIUM] — FIXED & HARDENED`** (`backend/app/recommendation_evaluation/dataset.py:76-107`): Enforced strict `url.startswith("https://")` pre-check, added `_HttpsOnlyRedirectHandler` to reject any non-`https://` HTTP redirect downgrade (`ValueError`), configured explicit `certifi.where()` TLS context via `urllib.request.build_opener(...)`, and verified with mocked HTTPS/redirect tests (`test_dataset_https_and_redirect_restrictions_mocked`). Uses scoped `# nosec B310` with zero parser warnings.
3. **`B608 [MEDIUM] — VERIFIED FALSE POSITIVE (3 occurrences)`** (`backend/scripts/migrate_sqlite_to_pg.py` lines `165`, `171`, `245`, Bandit reports lines `166`, `172`, `246`): `text(f"SELECT COUNT(*) FROM {table_name}")` iterates strictly over hardcoded module-level constant `TABLE_ORDER` containing **`6` fixed schema identifiers** (`users`, `movies`, `ratings`, `user_favorites`, `watch_history`, `admin_audit_logs` at lines `56-63`); zero external or user-controlled input can reach this string.
4. **`LOW [34 occurrences]`**: `try/except/pass`, standard `assert` / `subprocess` / binding patterns in offline tools & FFmpeg runner (reviewed, non-critical).

---

## 4. Dependency Vulnerability Audits (`pip-audit` & `npm audit`)

### 4.1 Python (`pip-audit 2.10.1`)

Checked both `backend/requirements.txt` (`runtime`) and `backend/requirements-dev.txt` (`dev`) via fresh `pip-audit 2.10.1 --desc on`: **`2` unique vulnerabilities** (`3` audit records due to duplicate `ecdsa 0.19.2` record; `pip check`: `No broken requirements found.`). Both proposed time-bounded security exceptions (`EXP-FIN06B-01`, `EXP-FIN06B-02`) remain **`PENDING_OWNER_APPROVAL`** (`SECURITY_ACCEPTANCE = BLOCKED_OWNER_DECISION`); see [SECURITY_EXCEPTION_REVIEW.md](SECURITY_EXCEPTION_REVIEW.md):

| Package | Installed Version | Vulnerability IDs | Upstream `fix_versions` | Exploitability & Runtime Mitigation |
|---|---|---|---|---|
| `python-jose` | `3.5.0` | `PYSEC-2026-4298` (`CVE-2026-85394`, `GHSA-3qf3-8w2g-rqmx`) | `[]` (no upstream fix) | Mitigated in `backend/app/core/security.py:59`: `jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])` hardcodes strict `algorithms=["HS256"]` allowlist (rejects `none` and asymmetric key-confusion vectors). Future migration to `PyJWT` planned post-thesis. |
| `ecdsa` | `0.19.2` (transitive via `python-jose`) | `PYSEC-2026-1325` (`CVE-2024-23342`, `GHSA-wj6h-64fc-37mp`; reported twice across NVD/OSV aliases) | `[]` (upstream marked out-of-scope / won't fix) | **Not exercised at runtime**: MovSug exclusively uses symmetric `HS256` (`HMAC-SHA256`), never ECDSA signing/verification. |

### 4.2 Frontend (`npm audit`)

| Metric | BEFORE Audit | AFTER `npm audit fix` (NO `--force`) | Disposition |
|---|---:|---:|---|
| **Critical** | `1` (`cross-spawn`, dev/tooling) | **`0`** | **FIXED** (`7.0.6 -> 7.1.2`) |
| **High** | `11` (`react-router-dom` & `react-router` runtime; `vite`, `postcss`, `undici`, `zod`, `js-yaml`, `nanoid`, `browserslist`, `brace-expansion`, `source-map-js` dev) | **`0`** | **FIXED** (`react-router-dom`/`react-router` `7.18.1 -> 7.18.7`; `vite` `8.1.4 -> 8.4.1`, etc.) |
| **Moderate** | `12` (`@vitest/coverage-v8`, `vitest`, `@vitest/mocker`, `typescript-eslint`, `minimatch`, etc., dev) | **`0`** | **FIXED** (`@vitest/coverage-v8` constraint `"4.1.1" -> "^4.1.1"`, updated `vitest`/`coverage-v8` `4.1.12`) |
| **Total Advisories** | `24` | **`0`** | Verified with full FE regression (`lint`, `tsc`, `vite build`, `467/467` Vitest passed) |

---

## 5. Secret Scan (`gitleaks 8.30.1`)

- **Clone Integrity**: `git rev-parse --is-shallow-repository` = `false`; `git show-ref` confirms all `5` branch heads present locally (`ci/fin-06a-linux-postgres-gates`, `feat/fin-04d1-local-hls-e2e`, `fix/tmdb-vi-fallback-provenance-20261126`, `main`, `quality/fin-06b-quality-security-gates`, `0` tags), `259` commits scanned (`22.71 MB` in `1.69 s`).
- **Git History (`gitleaks git .`)**: `2` raw rule hits -> **BOTH verified FALSE POSITIVES**:
  - `docs/finalization/FIN-02/scope_matrix.csv` lines `2` and `5` (`commit 6bba7d0687`, rule `generic-api-key`) triggered on the 40-character commit SHA `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` paired with table text (`SECRET_KEY` documentation). Zero credentials present.
- **Working Tree & Untracked Project Files (`gitleaks dir`)**: Scanned `backend/app`, `backend/scripts`, `backend/tests`, `frontend/src`, `docs`, `.github`, `test_center` -> **`0` findings**.
- **Ignored Environment & Private Academic Files**: Verified `git ls-files .env` returns empty and `git check-ignore -v .local/...` excludes private `.local/` inputs (`.env` and `.local/` never tracked or printed).

---

## 6. Code Duplication (`jscpd 4.0.8`)

Scanned `backend/app` and `frontend/src` (Python/TS/TSX/JS/CSS, excluding `node_modules/`, `dist/`, `coverage/`, `*.test.*`, `*.spec.*`, default `jscpd` min-tokens/min-lines):

| Metric | FIN-06B Baseline (`f4c1314d`) | FIN-06B-R1 (`87a4b33e`) | Target (`M11.03`) | Status |
|---|---:|---:|---|---|
| **Exact Clones** | `58` | **`58`** | — | Stable |
| **Duplicated Lines / Total** | `749 / 40,119` (`1.8669%`) | **`749 / 40,132`** (**`1.8663%`**) | `<= 5%` min / `<= 3%` target | **PASS** (`190` files across `7` formats) |
| **Duplicated Tokens %** | `2.1120%` (`4,861 / 230,156`) | **`2.1112%`** | `<= 3%` | **PASS** |
