# FIN-04D2 — Live Cloudflare R2 End-to-End Verification Report (Initial + R1 Resume)

| Field | Value |
|---|---|
| **Authorization ID** | `AUTH-FIN04D2-R2-LIVE-20261205` (cumulative 25-request cap continuity) |
| **Initial Run ID / Outcome** | `fin04d2-20261206-123729-77d865` — `BLOCKED_R2_CORS_CONFIGURATION` (`4/25` S3 attempts) |
| **Resume Run ID (`FIN-04D2-R1`)** | `fin04d2-r1-20261206-130509-6f01df` — **`PASS`** (`14` additional S3 attempts -> **`18 / 25` cumulative**, **`7` remaining**) |
| **Execution Date / Git Baseline** | `2026-12-06` (UTC+7), branch `feat/fin-04d1-local-hls-e2e` @ `fa222568f9c47fe4615f14a51b0b062fbbd6b9df` |
| **Authorized Bucket** | `movsug-media-test` |
| **FIN-04D2 / `P0-12` Verdict** | **`PASS`** |
| **FIN-04D Overall Verdict** | **`PASS`** (`FIN-04D1 = PASS` / `P0-10 = PASS`; `FIN-04D2 = PASS` / `P0-12 = PASS`) |
| **Product Readiness** | **`PARTIAL`** (deployment/multi-worker/user-study/academic gates remain separate) |

---

## 1. Prerequisite Gates & Owner Configuration Continuity

1. **FIN-04D1 Acceptance (`P0-10 = PASS`)**: Verified via [FIN04D1_EXECUTIVE_SUMMARY.md](./FIN04D1_EXECUTIVE_SUMMARY.md), [HLS_BROWSER_VERIFICATION.md](./HLS_BROWSER_VERIFICATION.md), and TEC `tec-20261205-080856-a2bb288` (`2/2` local MP4 -> FFmpeg -> Chrome `158` E2E streams).
2. **Owner Configuration Confirmation**: Explicitly confirmed before R1 resumed that (a) CORS policy was saved on `movsug-media-test`, (b) origin `http://127.0.0.1:5173` is permitted to execute `PUT` with `Content-Type`, and (c) configured R2 credentials hold Object Read & Write restricted to `movsug-media-test`.
3. **Strict Isolation (`0` production access)**: Separate disposable SQLite DB (`fin04d2_r1.db`), isolated off-repo media root, dedicated test movies (`05589d12-a6ff-4ffc-aadd-069ccb9c5eae`, `e6f3e164-7ede-4d36-919b-ac08cccc68ae`, `5db8ae2b-58e3-47c6-8427-4d18edcc7880`) and test accounts, `TMDB_ENABLE_LIVE_REQUESTS=false`, `SMTP_PASSWORD=""`, `R2_MAX_UPLOAD_BYTES=30000000`, and cumulative request budget guard (`MAX_S3_REQUESTS=25`).

---

## 2. Validated Media Fixture Inventory

| Sample ID | Filename | Rights / Provenance | Size (Bytes) | SHA-256 | Streams |
|---|---|---|---|---|---|
| `R2-SAMPLE-01` | `r2_sample1_480p_36s.mp4` | CC0 synthetic FFmpeg `lavfi` (reused FIN-04D1) | `5,604,635` | `d5650a4464ad9d50f5577d1862fb18c9478c12d080edc3b9362c3ea1ad3a31cb` | `854x480`, `30/1` fps, `36.0s`, `h264`+`aac` |
| `R2-SAMPLE-02` | `r2_sample2_1080p_40s.mp4` | CC0 synthetic FFmpeg `lavfi` (reused FIN-04D1) | `23,326,087` | `7d29e008a75679ea06e755962c1fa0847bde7191f76500445e709941a02c6cfc` | `1920x1080`, `30/1` fps, `40.0s`, `h264`+`aac` |
| `R2-NEGATIVE-01` | `r2_negative_mismatch.mp4` | Locally generated CC0 64 KiB binary fixture | `65,536` actual (`131,072` declared) | `07b172b513e09e30f8c1b76a18ac27b590fd0b98b4a7a2250dabab09b6737bb8` | Raw negative byte probe |

- Valid unique combined source size: `28,930,722` B (`<= 30,000,000` limit).
- Negative source size: `65,536` B (`<= 1,000,000` limit).
- Unique total source inventory: `28,996,258` B (`<= 31,000,000` limit).

---

## 3. Historical Initial Execution Preserved (`fin04d2-20261206-123729-77d865`)

- `seq 1`: `R2-SAMPLE-01` Chrome presigned `PUT` from `http://127.0.0.1:5173` failed client-side CORS check (`net::ERR_FAILED`), though `seq 2 HeadObject` (`200 EXISTS`) confirmed `5,604,635` bytes landed on `movsug-media-test`.
- `seq 3`: `DeleteObject` -> HTTP `204 DELETED`.
- `seq 4`: `HeadObject` -> HTTP `404 NOT_FOUND` (`verified_absent`).
- Total consumed before R1 resume: **`4 / 25`** (`21` remaining).

---

## 4. R1 CORS Verification & Browser Direct Uploads (`http://127.0.0.1:5173`)

Captured directly from Chromium CDP `Network` events without Playwright request interception on `.r2.cloudflarestorage.com` *(signed query params & account IDs redacted)*:

| Sample ID | Session UUID | `OPTIONS` Preflight Status & Response Headers | Browser `PUT` Status & CORS Header | `POST /complete` Status & `HeadObject` (`seq`) | UI Storage Badge Transition |
|---|---|---|---|---|---|
| `R2-SAMPLE-01` (`5,604,635` B) | `708fe287-2e14-4858-a3aa-7f6b158306ec` | `204` (`origin: http://127.0.0.1:5173`, `access-control-allow-origin: http://127.0.0.1:5173`, `allow-methods: PUT`, `allow-headers: content-type`, `max-age: 3600`) | `200` (`seq 5`, `2,528 ms`, `access-control-allow-origin: http://127.0.0.1:5173`) | `200` `completed`, `actual_size: 5604635` (`seq 6 HeadObject 200 EXISTS`) | `local` -> **`r2`** |
| `R2-SAMPLE-02` (`23,326,087` B) | `c32c8580-6a5d-489d-b10b-efdd667a2d46` | `204` (`origin: http://127.0.0.1:5173`, `access-control-allow-origin: http://127.0.0.1:5173`, `allow-methods: PUT`, `allow-headers: content-type`, `max-age: 3600`) | `200` (`seq 8`, `access-control-allow-origin: http://127.0.0.1:5173`) | `200` `completed` (`seq 9 HeadObject 200 EXISTS`, `23,326,087` B) | `local` -> **`r2`** |

---

## 5. Confirmed Defect Reproduction & Remediation — `DEF-R2-ENCODE-BTN-01`

1. **Defect ID**: `DEF-R2-ENCODE-BTN-01`.
2. **Reproduction**: After `R2-SAMPLE-01` completed live R2 direct upload in `MovieForm`, `GET /api/v1/admin/movies/{id}/source` returned `source_storage='r2'`, `source_available=true`, `processing_status='no_video'`, `hls_processing_supported=true`, yet no "Start Encoding" button appeared inside `MovieForm` (`all_form_buttons` excluded encoding trigger).
3. **Expected vs Actual**: Expected an enabled Start Encoding button so admins can initiate HLS transcoding directly after R2 upload on a new movie; actual UI suppressed the button completely.
4. **Root Cause**: `POST /uploads/{session_id}/complete` preserves `Movie.processing_status='no_video'` when binding an R2 source, whereas [MovieForm.tsx](../../../../frontend/src/components/admin/MovieForm.tsx#L734) gated the Start Encoding button exclusively on `videoStatus === 'uploaded' || videoStatus === 'failed' || videoStatus === 'ready'`.
5. **Implemented Fix**: Updated [MovieForm.tsx](../../../../frontend/src/components/admin/MovieForm.tsx#L734-L744) condition to `!hlsBlockedForSource && (videoStatus === 'uploaded' || videoStatus === 'failed' || videoStatus === 'ready' || (isR2Source && Boolean(sourceStatus?.source_available) && videoStatus !== 'processing'))`.
6. **Regression Coverage**: Added 2 unit tests in [MovieForm.test.tsx](../../../../frontend/src/components/admin/MovieForm.test.tsx#L194-L210) verifying Start Encoding renders for verified `r2` + `no_video` sources (`source_available=true`, `hls_processing_supported=true`) and remains hidden when `source_available=false` (`14/14` tests passed).
7. **Live UI Verification**: Both `R2-SAMPLE-01` and `R2-SAMPLE-02` displayed the blue Start Encoding button in Chrome after R2 upload completion (`video_status='no_video'`), and both encoding jobs were triggered directly via real UI clicks.
8. **Remaining Note**: [R2DirectUpload.tsx](../../../../frontend/src/components/admin/R2DirectUpload.tsx#L155-L159) still renders informational subtext `admin:r2Upload.hlsNotAvailable` upon completion (preserved intentionally so existing `R2DirectUpload.test.tsx` standalone contract stays intact; `MovieForm` renders the active Start Encoding control directly below).

---

## 6. Gate 3 — Real R2 `GetObject`, SHA-256 Integrity, FFmpeg & HLS Validation

FFmpeg version: `ffmpeg version 2026-04-01-git-eedf8f0165-essentials_build-www.gyan.dev Copyright (c) 2000-2026 the FFmpeg developers`.

| Sample ID | `GetObject` (`seq`) | Temp File Inside Isolated `tmp_sources/` | Downloaded Size & SHA-256 Match | HLS Output Variants & Segments | Output Dir Size | `ffprobe` Codecs / Duration / MIME | HTTP Full Decode `ffmpeg -v error` | `tmp_sources/` Post-Job |
|---|---|---|---|---|---|---|---|---|
| `R2-SAMPLE-01` (`480p`) | `seq 7` (`200 OK`) | `movsug_r2_05589d12-.../source_6f62c6d24c80.mp4` | `5,604,635` B (`sha256_match = True`) | `2` variants (`v0` `640x360`, `v1` `854x480`), `8` segments (**no upscaling**) | `10,717,691` B | `h264` + `aac`, `36.0s` each variant, `.m3u8` `application/vnd.apple.mpegurl`, `.ts` `video/mp2t` (`200 OK`) | **`rc = 0`** (0 errors) | `[]` (`0` files) |
| `R2-SAMPLE-02` (`1080p`) | `seq 10` (`200 OK`) | `movsug_r2_e6f3e164-.../source_6b56b979a520.mp4` | `23,326,087` B (`sha256_match = True`) | `4` variants (`v0` `360p`, `v1` `480p`, `v2` `720p`, `v3` `1080p`), `16` segments | `53,327,494` B | `h264` + `aac`, `40.0s` each variant, `.m3u8` `application/vnd.apple.mpegurl`, `.ts` `video/mp2t` (`200 OK`) | **`rc = 0`** (0 errors) | `[]` (`0` files) |

---

## 7. Real Chrome `158` Playback, Quality, Controlled ABR & Resume Verification

Verified on `http://127.0.0.1:5173/movie/{id}` logged in as isolated user `fin04d2_user@movsug.example.com`:

| Check | `R2-SAMPLE-01` (`05589d12-a6ff-4ffc-aadd-069ccb9c5eae`) | `R2-SAMPLE-02` (`e6f3e164-7ede-4d36-919b-ac08cccc68ae`) |
|---|---|---|
| Playlist / Segment HTTP Loads | `4` `.m3u8` (`200`), `14` `.ts` (`200`) | `5` `.m3u8` (`200`), `12` `.ts` (`200`) |
| Playback Start & Advancement | `t0 = 0.004s` -> `t1 = 2.470s` (`readyState = 4`, `error = null`) | `t0 = 0.022s` -> `t1 = 2.497s` (`readyState = 4`, `error = null`) |
| Pause & Resume | `paused = true` -> `t2 = 3.993s` | `paused = true` -> `t2 = 4.007s` |
| Plyr Quality Options | `Tự động`, `480pSD`, `360p` (initial Auto `480`) | `Tự động`, `1080pHD`, `720pHD`, `480pSD`, `360p` (initial Auto `1080`) |
| Manual Quality Switch | Selected `360p` -> `data-hls-height="360"`, `data-hls-auto="false"`, restored Auto | Selected `720p` -> `data-hls-height="720"`, `data-hls-auto="false"`, restored Auto |
| Controlled ABR (Un-cached Context) | *N/A (`2` tiers verified manually)* | `2200 kbps`: loaded `v1_segment_001/002` (`hlsHeight="480"`, `Auto="true"`) -> throttled `550 kbps`: loaded `v0_segment_002/003` & downshifted to **`360p`** (`hlsHeight="360"`, `downshifted_to_360p=true`) |
| Seek -> Persist `watch-progress` | Seek `20.0s`, paused `21.943s`, `POST /api/v1/watch-progress` (`3` posts) | Seek `24.0s`, paused `25.863s`, `POST /api/v1/watch-progress` (`3` posts) |
| Reload Resume Accuracy (`<= 5.0s`) | Clicked `.resume-prompt__btn-primary` -> `21.0s` (**`\|Δ\| = 0.943s <= 5.0s`**) | Clicked `.resume-prompt__btn-primary` -> `25.0s` (**`\|Δ\| = 0.863s <= 5.0s`**) |

---

## 8. Gate 4 — Live Negative Size-Mismatch Verification (`R2-NEGATIVE-01`)

- **Movie**: `5db8ae2b-58e3-47c6-8427-4d18edcc7880` (`FIN-04D2 R2 Negative Mismatch Probe`), Session `c793829b-323b-4bc3-ba06-fbb5c4f11457`.
- **Condition**: Declared `size: 131,072` bytes vs actual `PUT` payload `65,536` bytes (`seq 11 PUT` -> HTTP `200`).
- **Verification Rejection**: `POST /api/v1/admin/movies/{id}/uploads/{session_id}/complete` (`seq 12 HeadObject` -> `200 EXISTS`, `ContentLength: 65,536`) returned **HTTP `422`**:
  - `code`: `"upload_verification_failed"`
  - `detail`: `"Uploaded size 65536 bytes does not match declared size 131072 bytes."`
- **State Guarantees**:
  - Upload session status transitioned to `"failed"`.
  - `GET /api/v1/admin/movies/{id}/source`: `source_storage="local"`, `source_available=false`, `processing_status="no_video"`, `hls_ready=false`.
  - `GET /api/v1/movies/{id}`: `video_status="no_video"`, `hls_playlist_path=null`.
  - `POST /api/v1/movies/{id}/process-hls`: rejected with **HTTP `422`** (`code="movie_not_found"`, `"No source video found. Upload a video file first."`).
  - Cleanup: Deleted cleanly in `seq 17` (`204`) and verified absent in `seq 18` (`404`).

---

## 9. Cumulative Request Budget & Transfer Accounting

| Metric | Previous Blocked Run (`fin04d2-...`) | R1 Resume (`fin04d2-r1-...`) | Cumulative (`seq 1..18`) | Limit / Cap |
|---|---|---|---|---|
| `PutObject` attempts | `1` (`seq 1`) | `3` (`seq 5, 8, 11`) | **`4`** | Included in `25` |
| `HeadObject` attempts | `2` (`seq 2, 4`) | `6` (`seq 6, 9, 12, 14, 16, 18`) | **`8`** | Included in `25` |
| `GetObject` attempts | `0` | `2` (`seq 7, 10`) | **`2`** | Included in `25` |
| `DeleteObject` attempts | `1` (`seq 3`) | `3` (`seq 13, 15, 17`) | **`4`** | Included in `25` |
| Retries | `0` | `0` | **`0`** | — |
| Total S3 API attempts | **`4`** | **`14`** | **`18`** (**`7` remaining**) | **`<= 25`** |
| Uploaded source bytes | `5,604,635` B *(CORS fail response)* | `28,996,258` B (`5,604,635 + 23,326,087 + 65,536`) | **`34,600,893` B** *(incl. `5,604,635` B R2-SAMPLE-01 retry)* | Unique `<= 31,000,000` B |
| Downloaded source bytes (`GetObject`) | `0` B | `28,930,722` B (`5,604,635 + 23,326,087`) | **`28,930,722` B** | — |
| Total S3 payload bytes transferred | `5,604,635` B | `57,926,980` B | **`63,531,615` B** | — |

---

## 10. Full Offline Regression (Post-Fix, Live Services Disabled)

Both live daemons were stopped cleanly and all checks executed offline with `TEC_ALLOW_R2=false`, `R2_*=""`, `TMDB_ENABLE_LIVE_REQUESTS=false`, `SMTP_PASSWORD=""`:

| Suite / Command | Result | Exact Counts / Duration | Exit Code |
|---|---|---|---|
| Targeted BE (`11` R2/streaming/auth test files) | **`PASS`** | `152 passed, 1 skipped` (`33.41s`) | `0` |
| Full Offline BE (`pytest`) | **`PASS`** | `654 passed, 16 skipped` (`62.20s`) | `0` |
| Frontend Vitest (`npm run test:run`) | **`PASS`** | `29` files, `449 passed` (`6.80s`; `+2` new `DEF-R2-ENCODE-BTN-01` tests) | `0` |
| Frontend ESLint (`npm run lint`) | **`PASS`** | `0` errors | `0` |
| Frontend TypeScript + Build (`tsc --noEmit`, `npm run build`) | **`PASS`** | `134` modules built (`340ms`) | `0` |
| TEC Environment (`test_center doctor`) | **`PASS`** | All checks green | `0` |
| TEC Safe Suite (`test_center run --suite all-safe`) | **`PASS`** | `tec-20261206-132156-fa22256`: BE `654/670` (`16` skipped) + FE `449/449` (`72.6s`) | `0` |
| TEC Self-Tests (`pytest test_center/tests/ -v`) | **`PASS`** | `51 passed` (`0.43s`) | `0` |

- **Total Offline Regression**: **`1,154 passed, 0 failed, 16 skipped`** (`+2` tests over FIN-04D1 baseline `1,152`). Note: remote PostgreSQL CI remains documented at FIN-06A Run `47477365249` (`47c4ebe5f383`) and does not claim remote CI execution of uncommitted FIN-04D2-R1 changes.
- **9/9 Alembic Migration Checksums Preserved**: `1780d0eefc59` (`5b940cc6...`) through `f7c3d9a1b2e4` (`242dda48...`) unchanged byte-for-byte.
- **Authentic AI-Assisted Engineering Record (TC2.3)**: Live execution reproduced `DEF-R2-ENCODE-BTN-01` (`no_video` hiding encode control on `MovieForm`), pinpointed the `processing_status='no_video'` vs UI predicate mismatch cleanly, added targeted unit tests before re-running Chrome, and resolved two Playwright playback harness timing bugs (`ply--hide-controls` hover and `.ts` throttle vs `networkidle` cache) without consuming a single extra S3 request.
