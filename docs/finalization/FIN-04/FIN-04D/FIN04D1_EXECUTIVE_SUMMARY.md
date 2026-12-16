# FIN-04D1 Executive Summary — Local Upload, Real FFmpeg Processing & Browser HLS Verification

| Field | Value |
|---|---|
| **Phase / Work Package** | **FIN-04D1** (`P0-10` — `F09A` Local Video Upload + FFmpeg HLS + `F10` Browser Playback) |
| **Execution Branch** | `feat/fin-04d1-local-hls-e2e` (branched cleanly from `ci/fin-06a-linux-postgres-gates` @ `a57cb8cd4e9ad14d536bc84a69869a2d0942b502`) |
| **Branch HEAD & Working Tree** | Commit `a2bb288c2fa01597644de6109869a2d0942b502` + verified working-tree fixes in `HlsPlayer.tsx` & `HlsPlayer.test.tsx` (uncommitted pending owner review) |
| **Previous Verified CI Checkpoint** | [FIN-06A](../../FIN-06/FIN-06A/FIN06A_EXECUTIVE_SUMMARY.md) & FIN-04B-R1: `47c4ebe5f383adc76dca20a2f6266cb32fb02ae5` / `a57cb8cd4e9ad14d536bc84a69869a2d0942b502` (GitHub Actions Runs `47476838078` & `47477365249`, `5/5` jobs `success`) — **historical baseline only; FIN-04D1 local changes have not yet been pushed or run on remote CI** |
| **TEC Run ID (`all-safe`)** | `tec-20261205-080856-a2bb288` |
| **P0-10 Verdict (`F09A` + `F10`)** | **`PASS`** |
| **P0-12 Status (`F09B` Cloudflare R2)** | **`READY_FOR_AUTHORIZED_R2_EXECUTION`** (no live R2 requests performed; [R2_LIVE_VERIFICATION_PLAN.md](R2_LIVE_VERIFICATION_PLAN.md) prepared) |
| **FIN-04D Overall Status** | **`PARTIAL`** (local acceptance passed; live R2 verification FIN-04D2 awaits separate owner authorization) |
| **Product Readiness** | **`PARTIAL`** |

---

## 1. Objective & Scope Executed

FIN-04D1 closes **P0-10** (`F09A` local multipart video upload, real `ffmpeg`/`ffprobe` HLS transcoding, and `F10` real browser HLS playback, manual/adaptive quality control, watch-progress persistence, resume accuracy `<= 5.0s`, negative failure states, and security preservation) using an **isolated local SQLite runtime and isolated media directory** completely outside the Git repository, without touching live Cloudflare R2, TMDB, SMTP, production databases, or historical migrations.

---

## 2. Preflight & Runtime Environment

| Component | Observed Value |
|---|---|
| **Python (`backend/.venv`)** | `3.14.3` |
| **Node.js / npm** | `v24.14.0` / `11.9.0` |
| **FFmpeg / FFprobe** | `2026-04-01-git-eedf8f0165-essentials_build-www.gyan.dev` (`C:\ffmpeg\bin\ffmpeg.exe`, `libx264`, `aac`, GCC `15.2.0`) |
| **Host Hardware** | `20` logical processors, `31.6 GB` physical RAM (`Windows 11`) |
| **Browser Runtime** | Google Chrome `158.0.8127.108` (`C:\Program Files\Google\Chrome\Application\chrome.exe`) driven by isolated scratch `playwright-core@1.65.2` (outside repo) |
| **Isolated Runtime DB & Media Root** | Isolated temp runtime `fin04d1.db` (bootstrapped via `init_db.py`, Alembic head `c9f1d4e8a723`, `13` tables) & isolated `media/` CWD outside repository |
| **External Cloud Services** | R2 (`R2_*=""`, `TEC_ALLOW_R2=false`), TMDB (`TMDB_ENABLE_LIVE_REQUESTS=false`), SMTP (`SMTP_PASSWORD=""`) all disabled |
| **Historical Migrations (`9/9`)** | Unchanged SHA-256 checksums (`0` git diff under `backend/alembic/versions/`) |

---

## 3. Confirmed Streaming Defects Found & Fixed

| Defect ID | Severity | Symptom / Root Cause | Verified Fix & File(s) |
|---|---|---|---|
| `DEF-HLS-DEVPROXY-01` | High | `resolveMediaUrl` emits root-relative `/media/...` URLs; Vite dev/preview servers lacked `/media` and `/uploads` proxies, returning `index.html` (`text/html`) to `hls.js` (`MANIFEST_PARSING_ERROR`). | Added `server.proxy` and `preview.proxy` forwarding `/media` & `/uploads` to `VITE_BACKEND_ORIGIN \|\| 'http://127.0.0.1:8000'` ([vite.config.ts](../../../../frontend/vite.config.ts)). |
| `DEF-HLS-MIME-01` | Medium | Windows `mimetypes` maps `.ts` to `text/vnd.trolltech.linguist` rather than `video/mp2t`. | Registered `application/vnd.apple.mpegurl` (`.m3u8`) and `video/mp2t` (`.ts`) before `StaticFiles` mounts ([main.py](../../../../backend/app/main.py)). |
| `DEF-HLS-EXT-01` & `DEF-HLS-EMPTY-01` | High | Unlisted `video/*` MIME fell back to unsanitized `filename.split('.')[-1]` (extension traversal risk), and `0`-byte video uploads returned `200 OK`. | Sanitized extension via `[^a-z0-9]` regex (fallback `bin`) and rejected `0`-byte videos in `store_file` (`400`) while keeping `_validate_file_size` backward-compatible ([file_storage_service.py](../../../../backend/app/services/file_storage_service.py)). |
| `DEF-HLS-VERIFY-01` & `DEF-HLS-UPSCALE-FB-01` | High | `_verify_hls_output` accepted `0`-byte `.ts` segments or truncated variant playlists lacking `#EXT-X-ENDLIST`; single-quality fallback hardcoded `scale=-2:480` even if `source_height < 480`. | Added `_verify_media_playlist_file` (`#EXTM3U`, `#EXT-X-ENDLIST`, segment existence & `>0` byte check) and clamped fallback target height to `min(480, source_height)` ([hls_service.py](../../../../backend/app/services/hls_service.py)). |
| `DEF-HLS-PLAYER-UI-01` | Medium | Exhausted fatal errors silently destroyed `Hls` with infinite `NETWORK_ERROR` retry loops and no user-facing error UI. | Bounded retries (`MAX_NETWORK_RETRIES=2`, `MAX_MEDIA_RETRIES=1`), exposed localized `role="alert"` overlay + Retry button + `data-hls-height`/`data-hls-auto` ([HlsPlayer.tsx](../../../../frontend/src/components/HlsPlayer.tsx), [en/movies.json](../../../../frontend/src/i18n/locales/en/movies.json), [vi/movies.json](../../../../frontend/src/i18n/locales/vi/movies.json), [App.css](../../../../frontend/src/App.css)). |
| `DEF-HLS-ABR-STORAGE-01` *(Caught in Live Chrome ABR)* | High | Plyr wrote `activeHeight` (e.g., `480`) to `localStorage.plyr.quality`, causing subsequent `new Plyr(..., { quality: { default: 0 } })` mounts to invoke `onChange(480)` and permanently disable `hls.js` Auto ABR (`autoLevelEnabled=false`). | Disabled Plyr quality persistence (`storage: { enabled: false }`) so new stream loads stay cleanly on `Auto` (`0`) ABR ([HlsPlayer.tsx](../../../../frontend/src/components/HlsPlayer.tsx)). |
| `DEF-HLS-MANIFEST-RETRY-01` *(Caught in Live Chrome Negative Test)* | Medium | On fatal `manifestLoadError` (`404` on `master.m3u8`), calling `hls.startLoad()` could not re-fetch the manifest, leaving the player stranded with no `playbackError` alert. | Treated `MANIFEST_LOAD_ERROR`, `MANIFEST_LOAD_TIMEOUT`, and `MANIFEST_PARSING_ERROR` as immediately unrecoverable -> destroys `hls` cleanly and displays the localized Retry overlay ([HlsPlayer.tsx](../../../../frontend/src/components/HlsPlayer.tsx)). |

---

## 4. Acceptance Highlights

1. **Real Local Uploads (`F09A`) & Real FFmpeg/FFprobe Validation** ([LOCAL_VIDEO_E2E_VERIFICATION.md](LOCAL_VIDEO_E2E_VERIFICATION.md)):
   - **Sample 1 (`1920x1080`, `40.0s`, `23,326,087` bytes, `H.264` + `AAC`)**: uploaded in `0.086s`, processed in `9.379s` -> `4` variants (`360p,480p,720p,1080p`), `16` segments, `53,327,494` bytes HLS output, `ffmpeg -v error` HTTP full decode `rc=0`.
   - **Sample 2 (`854x480`, `36.0s`, `5,604,635` bytes, `H.264` + `AAC`)**: uploaded in `0.052s`, processed in `3.258s` -> `2` variants (`360p,480p`, **no upscaling** confirmed), `8` segments, `10,717,691` bytes HLS output, `ffmpeg -v error` HTTP full decode `rc=0`.
   - **Sample 3 (Corrupt MP4)**: transitioned cleanly to `processing_status="failed"` in `0.436s` (`"Could not read video stream or dimensions via FFprobe."`).

2. **Real Google Chrome `158.0.8127.108` Playback, ABR & Resume** ([HLS_BROWSER_VERIFICATION.md](HLS_BROWSER_VERIFICATION.md)):
   - **Sample 1 (`1080p`)**: playback time advanced (`0.717s -> 3.727s`), pause/resume verified, manual quality switching (`360p` -> `1080p` -> `Auto`) verified on DOM & `.ts` requests, seek `18s` saved at `20.38s` (`POST /api/v1/watch-progress` `200 OK`), reload `.resume-prompt` resumed at `20.0s` (**delta `0.380s <= 5.0s`**).
   - **Sample 2 (`480p`)**: menu showed strictly `["0", "480", "360"]`, playback (`0.846s -> 3.863s`), pause/resume & manual switch verified, seek `15s` saved at `17.379s`, reload resumed at `17.0s` (**delta `0.379s <= 5.0s`**).
   - **Controlled ABR Adaptation (`Sample 1`)**: Unthrottled `Auto` (`0 kbps`) settled at `1080p` (`v3_segment_000..003.ts`); step-down throttling (`2200 kbps -> 550 kbps` on `/media/*.ts` in uncached Chrome context) started `v0_segment_000.ts`, upshifted to `480p` (`v1_segment_000..002.ts`), and **automatically downshifted live to `360p`** (`v0_segment_002..003.ts`, `data-hls-auto="true"`, `data-hls-height="360"`).
   - **Broken Stream Error UI (`Sample 4`)**: `404` manifest surfaced `[data-testid="hls-playback-error"]` (`role="alert"`) and functional Retry button.

3. **Full Regression & Safety Suite**:
   - **Backend (`pytest backend/tests/ -v`)**: **`654 passed, 16 skipped`** (`16` skipped are PostgreSQL-only tests requiring `postgresql://`; `test_local_video_streaming.py` `11/11` passed, `0` failures).
   - **Frontend (`vitest run`)**: **`447 passed`** across `29` test files (`HlsPlayer.test.tsx` `12/12` passed, `locales.integrity.test.ts` `4/4` passed).
   - **Frontend Static / Build Gates**: `npm run lint` (`0` errors/warnings), `npx tsc --noEmit` (`0` errors), `npm run build` (`vite build` exit `0`).
   - **TEC (`tec-20261205-080856-a2bb288`)**: `doctor` passed, `all-safe` reported `654/670 passed (0 failed, 0 errors, 16 skipped)` + `447/447` Vitest *(note: prior run `tec-20261205-080714-a2bb288` hit 1 transient SQLite/UUID fixture setup error in `test_admin_uploads`, which passed `33/33` in isolation and `654/654` on immediate `all-safe` rerun)*, and `pytest test_center/tests/ -v` **`51 passed`**.
   - **Combined Local Regression Counts**: **`1,152 passed, 0 failed, 16 skipped`**.

---

## 5. AI Usage Log — Authentic Defect Catches

1. **Plyr `localStorage` overriding `default: 0` (`DEF-HLS-ABR-STORAGE-01`)**: Initial live Chrome ABR check stayed stuck at `data-hls-auto="false"` and `480p` because earlier manual/auto switches in the session wrote `{ quality: 480 }` to `localStorage.plyr`, which `new Plyr()` applied during construction and routed through `quality.onChange(480)` before `LEVEL_SWITCHED` guards ran. Fixed via `storage: { enabled: false }` in `HlsPlayer.tsx`.
2. **Dead-end `startLoad()` on `manifestLoadError` (`DEF-HLS-MANIFEST-RETRY-01`)**: Real Chrome test against a 404 manifest stalled silently because `hls.startLoad()` does nothing before a manifest has parsed, so `networkRetries` stuck at `1` forever. Fixed by classifying `MANIFEST_LOAD_ERROR`, `MANIFEST_LOAD_TIMEOUT`, and `MANIFEST_PARSING_ERROR` as immediately unrecoverable so the error alert renders immediately.
3. **`test_upload_limits.py` compatibility trap (`DEF-HLS-EMPTY-01`)**: Rejecting `0`-byte files inside `_validate_file_size` would break the pre-existing unit test `TestValidateFileSize.test_empty_file_passes`; resolved by keeping `_validate_file_size` intact and enforcing the non-empty check in `store_file` for video uploads only.
4. **Mocked vs real `_verify_hls_output` boundary (`DEF-HLS-VERIFY-01`)**: `test_hls_r2_integration.py` creates `master.m3u8` + `v0_segment_000.ts` without creating `v0_playlist.m3u8` on disk; `_verify_hls_output` enforces strict variant/endlist/segment verification whenever media/variant `.m3u8` files are on disk, preserving full backward compatibility.
5. **E2E harness catches**: Pydantic `EmailStr` rejected `.local` (`example.com` used for disposable accounts); React route in `App.tsx` is `/movie/:id` rather than `/movies/:id`; CDP global cache caused Phase B ABR to start on cached `10.95 MB` `1080p` segments until isolated via `BrowserContext` + `Network.setCacheDisabled`.

---

## 6. Evidence Package & Backlog Alignment

- [LOCAL_VIDEO_E2E_VERIFICATION.md](LOCAL_VIDEO_E2E_VERIFICATION.md)
- [HLS_BROWSER_VERIFICATION.md](HLS_BROWSER_VERIFICATION.md)
- [R2_LIVE_VERIFICATION_PLAN.md](R2_LIVE_VERIFICATION_PLAN.md)
- [fin04d1_summary.json](fin04d1_summary.json)
- [FINALIZATION_MASTER_BACKLOG.md](../../FIN-02/FINALIZATION_MASTER_BACKLOG.md) (`FIN4-07` updated to `[DONE — FIN-04D1]`; `FIN4-08` kept open as `[READY_FOR_AUTHORIZED_R2_EXECUTION]`).
