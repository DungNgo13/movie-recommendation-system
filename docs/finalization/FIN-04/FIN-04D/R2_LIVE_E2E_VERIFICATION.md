# FIN-04D2 — Live Cloudflare R2 End-to-End Verification Report

| Field | Value |
|---|---|
| **Authorization ID** | `AUTH-FIN04D2-R2-LIVE-20261205` |
| **Execution Date** | `2026-12-06` (UTC+7) |
| **Run ID** | `fin04d2-20261206-123729-77d865` |
| **Git Branch / HEAD** | `feat/fin-04d1-local-hls-e2e` @ `0c997efe0ff60cf8e1db67d4fc87bd442f292fd9` |
| **Authorized Bucket** | `movsug-media-test` |
| **FIN-04D2 Verdict** | **`BLOCKED` (`BLOCKED_R2_CORS_CONFIGURATION`)** |
| **FIN-04D Overall Verdict** | **`PARTIAL`** (`FIN-04D1 = PASS` / `P0-10 = PASS`; `FIN-04D2 = BLOCKED` / `P0-12 = BLOCKED`) |
| **S3 Request Budget** | **`4 / 25` attempts used (`21` remaining; `0` leftovers)** |

---

## 1. Gate 0 — FIN-04D1 Prerequisite Acceptance & Git Provenance

Before any live Cloudflare R2 operation (`0` S3 attempts), all 5 FIN-04D1 artifacts were inspected and cross-checked:

- [FIN04D1_EXECUTIVE_SUMMARY.md](./FIN04D1_EXECUTIVE_SUMMARY.md), [LOCAL_VIDEO_E2E_VERIFICATION.md](./LOCAL_VIDEO_E2E_VERIFICATION.md), [HLS_BROWSER_VERIFICATION.md](./HLS_BROWSER_VERIFICATION.md), [R2_LIVE_VERIFICATION_PLAN.md](./R2_LIVE_VERIFICATION_PLAN.md), and [fin04d1_summary.json](./fin04d1_summary.json).
- TEC report `tec-20261205-080856-a2bb288` confirms `654 passed, 0 failed, 16 skipped` backend pytest, `447/447` frontend Vitest, and `51/51` TEC self-tests (`1,152` passed offline), with both local MP4 -> FFmpeg -> Chrome `158` E2E streams (ABR `2200 -> 550 kbps` downshift and resume `Δ = 0.380s / 0.379s <= 5.0s`) verified.
- Result: **`FIN04D1_ACCEPTANCE = PASS`**, **`P0-10 = PASS`**.

### Commit Provenance Check (`a2bb288` & `0c997ef`)

| Commit | Full SHA | Parent SHA | Author / Committer (Git metadata) | Ancestry & Provenance Notes |
|---|---|---|---|---|
| `a2bb288` | `a2bb288c2fa01597644de6109862abbd19869632` | `a57cb8cd4e9ad14d536bc84a69869a2d0942b502` | `DungNgo13 <lekimhanu8@gmail.com>` (`2026-12-05 14:47:08 +0700`) | Contains HLS streaming, local storage, and player changes built directly on top of CI-verified `a57cb8cd` (GitHub Actions run `47477365249`, `47c4ebe5f383`). Committed locally under the owner Git identity; Git metadata alone cannot independently prove a separate offline approval record. |
| `0c997ef` | `0c997efe0ff60cf8e1db67d4fc87bd442f292fd9` | `a2bb288c2fa01597644de6109862abbd19869632` | `DungNgo13 <lekimhanu8@gmail.com>` (`2026-12-05 15:29:41 +0700`) | Branch HEAD of `feat/fin-04d1-local-hls-e2e` tracking `origin/feat/fin-04d1-local-hls-e2e`; preserves all FIN-06A, FIN-04B-R1, FIN-04C, and FIN-04D1 work untouched. (`gh` CLI was not installed locally to inspect remote PR UI state.) |

---

## 2. Gate 1 — Strict R2 Environment Isolation & Media Inventory

- **Bucket & Endpoint**: `R2_BUCKET_NAME=movsug-media-test` only; Cloudflare R2 S3-compatible HTTPS endpoint (`https://<account-id>.r2.cloudflarestorage.com`) validated locally (`R2_ACCESS_KEY_ID` length 32, `R2_SECRET_ACCESS_KEY` length 64; exact values redacted). IAM token bucket-restriction cannot be audited offline from local `.env` alone, so all execution paths enforced `Bucket == "movsug-media-test"` and an explicit-object allowlist proxy blocking `ListObjects`, bucket scans, multipart, or unallowlisted operations.
- **Database & Media Isolation**: Disposable SQLite database (`fin04d2.db`), isolated local media directory (`media/videos/tmp_sources/` + `media/videos/hls/`), isolated test admin (`fin04d2_admin@movsug.example.com`) and user (`fin04d2_user@movsug.example.com`), isolated test movies (`bfc08a30-59b3-42e9-9122-cfd215df6c55`, `c83e9027-0925-4127-89e0-7983f6ee712f`, `45ddcfe1-e109-4eb1-9c2c-d773f2f05cc1`) stored outside the repository under the agent scratch runtime directory.
- **External Service Guards**: `TMDB_ENABLE_LIVE_REQUESTS=false`, `SMTP_PASSWORD=""`, `R2_MAX_UPLOAD_BYTES=30000000`.
- **SDK Retry Bounds** ([r2_storage_service.py](../../../../backend/app/services/r2_storage_service.py)): Botocore internal retries disabled (`total_max_attempts: 1`, `request_checksum_calculation: "when_required"`); transient-only explicit wrapper retries (`DEFAULT_MAX_ATTEMPTS = 3`), never retrying `403`/`404`/`422`.

### Pre-Verified Test Media Inventory (`0` S3 Calls)

| Sample ID | Filename | Rights / Provenance | Size (Bytes) | SHA-256 | Media Streams | Expected Outcome |
|---|---|---|---|---|---|---|
| `R2-SAMPLE-01` | `r2_sample1_480p_36s.mp4` | CC0 synthetic FFmpeg `lavfi` (reused FIN-04D1 fixture) | `5,604,635` | `d5650a4464ad9d50f5577d1862fb18c9478c12d080edc3b9362c3ea1ad3a31cb` | `854x480`, `30 fps`, `36.0s`, `h264` + `aac` | Browser direct PUT -> `HeadObject` -> `GetObject` SHA-256 match -> 360p/480p HLS -> playback & resume |
| `R2-SAMPLE-02` | `r2_sample2_1080p_40s.mp4` | CC0 synthetic FFmpeg `lavfi` (reused FIN-04D1 fixture) | `23,326,087` | `7d29e008a75679ea06e755962c1fa0847bde7191f76500445e709941a02c6cfc` | `1920x1080`, `30 fps`, `40.0s`, `h264` + `aac` | Browser direct PUT -> `HeadObject` -> `GetObject` SHA-256 match -> 360p/480p/720p/1080p HLS -> playback, ABR & resume |
| `R2-NEGATIVE-01` | `r2_negative_mismatch.mp4` | Locally generated CC0 64 KiB binary probe | `65,536` actual (`131,072` declared) | `07b172b513e09e30f8c1b76a18ac27b590fd0b98b4a7a2250dabab09b6737bb8` | Raw negative byte fixture | Reject `422 upload_verification_failed` at `POST /complete` `HeadObject` check |

- **Combined valid payload size**: `28,930,722` bytes (`<= 30,000,000` limit).
- **Negative payload size**: `65,536` bytes (`<= 1,000,000` limit).
- **Total unique payload size**: `28,996,258` bytes (`<= 31,000,000` limit).

---

## 3. Gate 2 Execution — Chrome Browser Direct Upload & CORS Blocker

- **Browser & Origin**: Google Chrome via `playwright-core`, Frontend Vite dev origin `http://127.0.0.1:5173/admin/movies`, Isolated FastAPI backend `http://127.0.0.1:8000`.
- **Observed `R2-SAMPLE-01` Execution**:
  1. Admin logged in (`POST /api/v1/auth/login` -> `200 OK`) and opened Edit Movie modal for `FIN-04D2 R2 Direct Calibration 480p` (`bfc08a30-59b3-42e9-9122-cfd215df6c55`).
  2. File selection on `#r2-video-input` created R2 session `84d67efb-0f4d-4066-be92-507a431b21d0` (`POST /api/v1/admin/movies/.../uploads` -> `201 Created`).
  3. Browser XHR executed `PUT` to `https://<account-id>.r2.cloudflarestorage.com/movsug-media-test/sources/movie_bfc08a30-59b3-42e9-9122-cfd215df6c55/84d67efb-0f4d-4066-be92-507a431b21d0/9V0uRXo95lxBvd3fkUrOTiux.mp4` *(signed query params redacted)*.
  4. **Actual Failure Observed**: Chrome console logged:
     - `Access to XMLHttpRequest at 'https://<account-id>.r2.cloudflarestorage.com/movsug-media-test/sources/...'` *(CORS policy failure)*
     - `Failed to load resource: net::ERR_FAILED`
     - UI widget (`[data-testid="r2-direct-upload"]`) displayed: `"Tải lên thất bại. Mất kết nối mạng trong khi tải lên."`
  5. **Important Transfer Evidence**: Subsequent cleanup verification (`seq 2` `HeadObject`) confirmed `ContentLength: 5,604,635` HTTP `200 EXISTS` in `movsug-media-test` — proving the presigned `PUT` payload reached Cloudflare R2 cleanly (`V4` signature valid), while Chrome rejected reading the HTTP response on `http://127.0.0.1:5173` because R2's CORS policy for `movsug-media-test` did not return the required `Access-Control-Allow-Origin` header for `http://127.0.0.1:5173`. *(Note: runtime preflight hook recorded `0` at initial admission due to schema nesting prior to `HeadObject` confirming `5,604,635` bytes transferred.)*
- **Stop Rule Applied**: Stopped immediately per `AUTH-FIN04D2-R2-LIVE-20261205`; zero retries executed; zero remote CORS modifications attempted; cleaned up `9V0uRXo95lxBvd3fkUrOTiux.mp4` (`DeleteObject` `204` -> `HeadObject` `404`).

### Minimal Owner-Side Bucket CORS Configuration Required for `movsug-media-test`

Confirmed against [r2UploadService.ts](../../../../frontend/src/services/r2UploadService.ts#L276-L326): `putFileToR2` issues a single-request browser `XMLHttpRequest` `PUT` with only the signed `Content-Type` header (`upload_headers: { "Content-Type": ... }`) and does not read `ETag` (`ExposeHeaders` is optional; keeping `AllowedHeaders` minimal avoids unnecessary wildcards).

```json
[
  {
    "AllowedOrigins": [
      "http://127.0.0.1:5173",
      "http://localhost:5173"
    ],
    "AllowedMethods": [
      "PUT"
    ],
    "AllowedHeaders": [
      "Content-Type"
    ],
    "MaxAgeSeconds": 3600
  }
]
```

---

## 4. Gate Status Matrix (Stages Not Executed Due to CORS Stop)

| Gate / Scope | Status | Actual Observations |
|---|---|---|
| Gate 0 (`FIN-04D1` Prerequisite) | **`PASS`** | Accepted (`tec-20261205-080856-a2bb288`); `P0-10 = PASS` |
| Gate 1 (Environment & Budget Isolation) | **`PASS`** | Isolated DB/media/ledger (`max=25`), `movsug-media-test` only, TMDB/SMTP disabled |
| Gate 2 (`R2-SAMPLE-01` Browser PUT) | **`BLOCKED`** | Presigned `PUT` rejected in Chrome by CORS (`net::ERR_FAILED`), though `5,604,635` B landed on R2 before cleanup |
| Gate 2 (`R2-SAMPLE-02` Browser PUT) | **`NOT_RUN`** | Halted per stop rule after `R2-SAMPLE-01` CORS block (`0` S3 attempts) |
| Gate 3 (`GetObject` / SHA-256 / FFmpeg / HLS) | **`NOT_RUN`** | Halted per Gate 2 stop rule (`0` `GetObject` calls) |
| Browser Playback / Quality / ABR / Resume | **`NOT_RUN`** | Halted per Gate 2 stop rule (`0` playback runs on R2 assets) |
| Gate 4 (`R2-NEGATIVE-01` Mismatch) | **`NOT_RUN`** | Halted per Gate 2 stop rule (offline negative coverage already verified in `test_admin_uploads.py`) |
| Exact-Object Cleanup & Absent Check | **`PASS`** | `seq 2 HeadObject (200)` -> `seq 3 DeleteObject (204)` -> `seq 4 HeadObject (404)`; `0` leftovers |

---

## 5. Request & Data-Transfer Accounting

| Metric | Actual Observed Count / Value | Authorized Limit |
|---|---|---|
| `PutObject` attempts | `1` (browser `R2-SAMPLE-01`; `net::ERR_FAILED` client-side after writing `5,604,635` B) | Included in `25` |
| `HeadObject` attempts | `2` (`seq 2` `200 EXISTS`, `seq 4` `404 NOT_FOUND`) | Included in `25` |
| `GetObject` attempts | `0` | Included in `25` |
| `DeleteObject` attempts | `1` (`seq 3` `204 DELETED`) | Included in `25` |
| Retry attempts | `0` | Bounded `<= 25` |
| Failed S3 API attempts | `1` (client-reported CORS response failure on `seq 1`) | — |
| Total actual S3 API attempts | **`4`** (`21` remaining) | **`<= 25`** |
| Unique valid source payload prepared | `28,930,722` B (`2` valid fixtures) | `<= 30,000,000` B |
| Negative mismatch payload prepared | `65,536` B actual (`131,072` B declared) | `<= 1,000,000` B |
| Observed uploaded bytes to R2 | `5,604,635` B (confirmed by `seq 2` `HeadObject`) | `<= 31,000,000` B |
| Observed downloaded bytes from R2 | `0` B | — |
| Total transferred S3 payload bytes | `5,604,635` B | — |

---

## 6. Offline Regression Verification (Post-Cleanup, Live R2/TMDB/SMTP Disabled)

All live daemons were stopped (`task-2601`, `task-2602`) and all checks ran offline with `TEC_ALLOW_R2=false`, `R2_*` unset/empty, `TMDB_ENABLE_LIVE_REQUESTS=false`, `SMTP_PASSWORD=""`.

| Check | Exact Command | Outcome | Counts & Duration | Exit Code |
|---|---|---|---|---|
| Targeted Backend R2 / Video / Auth | `backend\.venv\Scripts\python.exe -m pytest tests/test_hls_r2_integration.py tests/test_r2_storage_service.py tests/test_admin_uploads.py tests/test_upload_cleanup.py tests/test_upload_limits.py tests/test_upload_source_consistency.py tests/test_local_video_streaming.py tests/test_hls_cache_invalidation.py tests/test_auth.py tests/test_auth_rate_limit.py tests/test_auth_security.py -v` | **`PASS`** | `152 passed, 1 skipped` (`40.16s`) | `0` |
| Full Offline Backend Suite | `backend\.venv\Scripts\python.exe -m pytest` | **`PASS`** | `654 passed, 16 skipped` (`76.15s`) | `0` |
| Frontend ESLint | `cd frontend && npm run lint` | **`PASS`** | `0` errors | `0` |
| Frontend TypeScript + Vite Build | `cd frontend && npm run build` (`tsc -b && vite build`) | **`PASS`** | `134` modules built (`498ms`) | `0` |
| Frontend Vitest Suite | `cd frontend && npm run test:run` | **`PASS`** | `29` files, `447 passed` (`10.33s`) | `0` |
| TEC Environment Doctor | `backend\.venv\Scripts\python.exe -m test_center doctor` | **`PASS`** | All environment checks green | `0` |
| TEC Safe Suite | `backend\.venv\Scripts\python.exe -m test_center run --suite all-safe` | **`PASS`** | Run ID `tec-20261206-124610-0c997ef`: BE `654/670` (`16` skipped, `72.7s`) + FE `447/447` (`16.2s`), total `85.7s` | `0` |
| TEC Self-Tests | `backend\.venv\Scripts\python.exe -m pytest test_center/tests/ -v` | **`PASS`** | `51 passed` (`0.57s`) | `0` |

- **Baseline comparison vs FIN-04D1 (`tec-20261205-080856-a2bb288`)**: Identical offline regression totals (`654` BE + `447` FE + `51` TEC = `1,152` passed, `0` failed, `16` skipped — `0` regressions). Note that live remote CI only covered commit `47c4ebe5f383` (FIN-06A Run `47477365249`), not uncommitted FIN-04D2 evidence docs.
- **Unreproduced Suspected Defect (`DEF-R2-ENCODE-BTN-01`)**: Visual code inspection previously flagged [MovieForm.tsx](../../../../frontend/src/components/admin/MovieForm.tsx#L734) (`videoStatus === 'uploaded' || 'failed' || 'ready'`) as potentially hiding "Start Encoding" when R2 upload leaves `processing_status='no_video'`. Because Gate 2 halted prior to `POST /complete`, `DEF-R2-ENCODE-BTN-01` was **not reproduced** at runtime and **no speculative product code edit was made**.

---

## 7. Security, Migrations & AI Activity Record

- **Security Controls**: Admin JWT RBAC, upload session UUID binding, `object_key` server-side generation, isolated media paths, secret redaction, and `TMDB`/`SMTP` disabled flags preserved intact.
- **Alembic Migration Integrity (`9/9` SHA-256 unchanged)**:
  - `1780d0eefc59_initial_baseline.py`: `5b940cc6830b1ab979de5917b170257cf722fe691c76904750b5dc823664648f`
  - `87079e588ea0_add_cascade_deletes_and_indexes.py`: `0afb626ba48239a9fffa6a1ac70511c3d4374180aefc22e29b7b177de28d55d3`
  - `a1e5c7b9d3f2_add_upload_session_cleanup_tracking.py`: `275fe57cba3d91407c7a1e335677237c90a872a88a9065d83371fb3747c1bf03`
  - `b8a4e2c1d905_add_metadata_enrichment_staging.py`: `fa4fd3d02accc2ded2bdea16bdd1be79b4bfcb6c9d65b371c56aeb90dd94175c`
  - `c3a1f7e9d042_add_source_license_fields.py`: `21f17bd79c8d2d134c088e9263320c6c225ff0bafa2a673f4153e01a89c97e69`
  - `c9f1d4e8a723_add_auth_security_controls.py`: `8fbf50b849b516dfbc44789e4502b792db7b9d520155d55c20dc9c08f79338ef`
  - `d4b2e8f1a053_create_movie_assets_table.py`: `daa404c8f8e0da67ddebad32d27b8e0285ccbd958ae15a39f6fd99fa4294fb1d`
  - `e5f3a1b2c7d8_add_vietnamese_display_metadata.py`: `385976505838a6cae775e053657cb8d8d64d6fbcee873f54d39cf36c7403019c`
  - `f7c3d9a1b2e4_add_r2_upload_sessions.py`: `242dda482011e1e34d0e518f62256676b762cbf60fb5cb0918c9a3be147282b`
- **Authentic AI-Assisted Engineering Record (TC2.3 Evidence)**: Agent-assisted execution verified FIN-04D1 prerequisites, provisioned off-repo isolated runtime & budget ledger proxy, caught a critical Playwright row-locator mismatch (`sampleId` vs movie title) cleanly at `0` S3 cost, caught that Chrome's CORS-rejected `PUT` nevertheless transmitted `5,604,635` bytes to `movsug-media-test` and immediately removed + `404`-verified the object (`seq 2-4`), and diagnosed `cleanup_r2_uploads.py` CLI flag mismatch before clean dry-run verification.

---

## 8. Rollback Procedure & Remaining Blockers

- **Rollback**: All FIN-04D2 runtime artifacts live strictly outside Git tracking in the agent scratch directory; inside the repository only these new FIN-04D2 evidence files (`docs/finalization/FIN-04/FIN-04D/FIN04D2_EXECUTIVE_SUMMARY.md`, `R2_LIVE_E2E_VERIFICATION.md`, `R2_REQUEST_LEDGER.csv`, `R2_CLEANUP_VERIFICATION.md`, `fin04d2_summary.json`) and 1 row update in [FINALIZATION_MASTER_BACKLOG.md](../../FIN-02/FINALIZATION_MASTER_BACKLOG.md) were touched. Reverting FIN-04D2 cleanly requires only deleting the 5 FIN-04D2 files and restoring row `FIN4-08` in `FINALIZATION_MASTER_BACKLOG.md` without touching `0c997ef` (`feat/fin-04d1-local-hls-e2e`), `a2bb288`, or migrations (`git reset --hard` never used).
- **Remaining Blockers**:
  1. Owner must apply the CORS rule above to `movsug-media-test` before retrying `FIN-04D2` (`P0-12`).
  2. `P0-07` multi-worker/Nginx runtime verification, `FIN-06B` CI/CD deployment gates, VPS verification, `N >= 15` user study (`FIN-05`), academic source reconciliation (`.local/graduation-inputs/`), and supervisor approval remain separate open phases.
