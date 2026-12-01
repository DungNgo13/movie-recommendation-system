# Test & Evaluation Center (TEC) Baseline Report — MovSug Finalization (FIN-01)

| Field | Value |
|---|---|
| **Audit Date** | 2026-12-01 (UTC+7) |
| **TEC Run ID** | `tec-20261201-130128-ee6b7f7` |
| **Git SHA** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` (`git_dirty: false`) |
| **Artifacts Location** | `test_center/reports/tec-20261201-130128-ee6b7f7/` (gitignored local artifact) |

---

## 1. TEC Safety Configuration Inspection

Inspected [test_center/config/settings.py](file:///d:/TLTN/movie-recommendation-system/test_center/config/settings.py) and [test_center/cli.py](file:///d:/TLTN/movie-recommendation-system/test_center/cli.py) prior to execution:

- `allow_live_r2 = False` (requires `TEC_ALLOW_R2=1`)
- `allow_load_test = False` (requires `TEC_ALLOW_LOAD_TEST=1`)
- `allow_zap_scan = False` (requires `TEC_ALLOW_ZAP=1`)
- In `--suite all-safe`:
  - `PytestCollector` executes `backend/.venv/Scripts/python.exe -m pytest --junitxml=...` in `backend/` (uses isolated SQLite in-memory / temp DBs, mocked SMTP/R2/TMDB).
  - `VitestCollector` executes `npx.cmd vitest run --reporter=junit --outputFile=...` in `frontend/` (`jsdom`).
  - Research collectors (`RecommendationCollector`, `MetadataEnrichmentCollector`, `SemanticRecommendationCollector`, `Phase8CCollector`, `Phase8DCollector`) read existing JSON artifacts (`collect_existing()` / `collect_or_run()`) without making live TMDB or R2 requests.

---

## 2. Executed Commands & Observed Results

### 2.1 `python -m test_center doctor`
- **Status**: `PASS` (10/10 environment checks passed)
- **Environment**:
  - Python: `3.14.3` (TEC runner via PATH; backend tests executed via `backend\.venv\Scripts\python.exe`, `pytest 9.1.1`)
  - Node.js: `v24.14.0`, npm: `11.9.0`, Vitest: `4.1.1`
  - Platform: `Windows-11-10.0.26200-SP0` (`nt`)
  - Experiment reports: `4 directories`; Audit docs: `64 files`

### 2.2 `python -m pytest test_center/tests/ -v`
- **Status**: `PASS` — **51 passed, 0 failed, 0 skipped** in **0.61s**
- **Test files (7)**: `test_comparisons.py`, `test_metadata_enrichment_collector.py`, `test_parsers.py`, `test_phase8c_collector.py`, `test_phase8d_collector.py`, `test_semantic_recommendation_collector.py` (+ `conftest.py`).

### 2.3 `python -m test_center run --suite all-safe`
- **Run ID**: `tec-20261201-130128-ee6b7f7`
- **Timestamp (UTC)**: `2026-12-01T13:01:28.851124+00:00`
- **Total Duration**: `56.02s`
- **Overall Status**: `PASS`

| Suite | Total | Passed | Failed | Skipped | Errors | Duration | JUnit Artifact |
|---|---:|---:|---:|---:|---:|---:|---|
| **Backend (`pytest`)** | 583 | 583 | 0 | 0 | 0 | 42.84s (44.56s wall) | `test_center/artifacts/pytest-results.xml` |
| **Frontend (`vitest`)** | 418 | 418 | 0 | 0 | 0 | 10.01s (11.33s wall) | `test_center/artifacts/vitest-results.xml` |
| **Functional Combined** | **1,001** | **1,001** | **0** | **0** | **0** | **52.85s** | `summary.json` |
| **TEC Self-Tests** *(separate cmd)* | **51** | **51** | **0** | **0** | **0** | **0.61s** | Console output |
| **Grand Total (App + TEC)** | **1,052** | **1,052** | **0** | **0** | **0** | — | — |

---

## 3. Comparison Against Prior Reported Baseline (583 / 418)

| Metric | Prior Baseline (`d7af693`, 2026-11-28) | FIN-01 Baseline (`ee6b7f7`, 2026-12-01) | Delta | Explanation |
|---|---:|---:|---:|---|
| Backend `pytest` | 583 passed | 583 passed | `0` | Exact match; zero regressions, zero tests dropped |
| Frontend `vitest` | 418 passed | 418 passed | `0` | Exact match across 23 test files |
| TEC self-tests | 51 passed *(historic)* | 51 passed | `0` | Exact match |

**Observed Discrepancy / Collector Bug in TEC Output**:
1. **Phase 8D Collector Stale Path (`phase8d_pilot` vs `phase8d_pilot_run_002`)**:
   TEC `all-safe` reported `Phase 8D Pilot: mode=FAILED, requests=74/74` (`summary.json` → `phase8d_pilot`). Inspection of [phase8d_collector.py](file:///d:/TLTN/movie-recommendation-system/test_center/collectors/phase8d_collector.py#L51-L67) confirms it hardcodes `backend/reports/phase8d_pilot/` (`run_001`, which failed due to WinError 10054) and ignores `backend/reports/phase8d_pilot_run_002/` (which achieved `36/40 LIVE_VERIFIED`, `74/100` attempts via 4G WAN).
2. **Backend `ResourceWarning`s**: Standalone `pytest --cov=app` emitted 4 `ResourceWarning: unclosed database in <sqlite3.Connection>` warnings from `tests/test_watch_progress.py::test_save_watch_progress_success`.
3. **PowerShell stderr exit wrapper**: `python -m test_center run --suite all-safe` writes `INFO` logs to `stderr`; under PowerShell `2>&1`, `NativeCommandError` sets shell wrapper code 1 even though pytest/vitest exited 0 and `summary.json` recorded `overall_status: "PASS"`.
4. **Collected Experiment Summary Values (`IMPORTED` from existing JSONs)**:
   - `recommendation`: 18 records (TF-IDF v1.0, diagnostic v1.0, 5 v1.1 ablation variants, 11 MMR variants) + 7 Phase 8B Condition A variants = 25 reported in `summary.json`.
   - `metadata_enrichment` (Phase 8A): `mocked_controlled_verification`, 16 movies, completeness `26.6% → 84.9%`, approval rate `86.7%`, 13 cache refreshes.
   - `phase8c_research`: 6/6 artifacts collected (200 simulated enrichments out of 9,742; `INSUFFICIENT EVIDENCE`).
