# Video Upload, Transcoding & HLS Acceptance Protocol (`F09A`, `F09B`, `F10`) — FIN-03

- **Document ID**: `FIN03-DOC-12`
- **Owner Decision Reference**: `DEC-06` (Both `F09A` Local & `F09B` Cloudflare R2 Direct Upload → Local HLS are **`MUST HAVE`**; added `P0-12` R2 live verification gate)
- **Canonical Metrics Governed**: `M06.01`, `M06.02`, `M06.03`, `P0-10`, `P0-12`

---

## 1. Source Asset Specifications & Copyright Governance (`Hoàng` Prep)

Before running `F09A`/`F09B` live acceptance in FIN-04, `Nguyễn Thanh Hoàng` prepares **at least `4` distinct licensed sample MP4 videos** (`>= 2` assigned to `F09A`, `>= 2` assigned to `F09B`):

| Requirement | Specification | Verification Artifact |
|---|---|---|
| **Container & Codec** | MP4 (`H.264 / AVC` video + `AAC` audio, `yuv420p`) | `ffprobe -v quiet -show_streams -show_format` JSON snapshot |
| **Resolution Variety** | `>= 1` HD (`1080p`) sample + `>= 1` lower-res (`720p` or `480p`) sample per path (`F09A` & `F09B`) to verify no-upscaling rule | Variant playlists (`master.m3u8`) contain **no** rungs taller than native source height |
| **Duration & File Size** | `30s`–`120s` per sample (`5 MB`–`60 MB`) so segmenting, ABR switching, and resume seeking work realistically within demo time budgets | Upload session byte count matches `HeadObject` |
| **Licensing & Rights (`RSK-12`)** | Strictly CC0, Public Domain, Creative Commons Attribution (documented), or original student-shot video (e.g., Blender Open Movies / verified CC0 clips) | Rights log recording source URL, license type, author, & acquisition date |

---

## 2. Environment & FFmpeg Reproducibility Baseline

Every `F09A` and `F09B` acceptance log must record:
- Host OS/kernel, CPU cores, available RAM, disk free space before/after transcode
- `ffmpeg -version` & `ffprobe -version` exact strings and enabled encoders (`libx264`, `aac`)
- Transcode wall-clock duration, peak temp directory usage, and final HLS artifact directory size.

---

## 3. Pipeline A: `F09A` Local Upload → FFmpeg → HLS (`M06.01`, `P0-10`)

1. Submit `>= 2` valid MP4s via local admin upload UI/API (`F09A`).
2. Confirm `hls_service.py` enforces resolution cap (no upscaling above input height).
3. Verify `master.m3u8`, resolution sub-playlists (`e.g. 720p/index.m3u8`, `480p/index.m3u8`), and `.ts`/`.m4s` segments exist cleanly on disk and DB stream metadata sets `ready`.
4. Submit `1` negative test (corrupt/text file renamed `.mp4`) -> verify clean error state without orphan broken playback streams.

---

## 4. Pipeline B: `F09B` Cloudflare R2 Direct Upload → Resolver → HLS (`M06.02`, `P0-12`)

1. **Positive E2E Flow (`>= 2/2` Real Videos)**:
   - Admin calls `POST /api/v1/admin/movies/{movie_id}/uploads` -> creates `pending` session (`sources/movie_<id>/<session_id>/<rand>.<ext>`) and returns presigned PUT URL with zero server R2 secrets leaked to browser.
   - Browser (`R2DirectUpload.tsx`) uploads directly via HTTPS PUT to Cloudflare R2 (verifying live bucket CORS preflight/PUT rules).
   - Browser calls `POST /api/v1/admin/movies/{movie_id}/uploads/{session_id}/complete`.
   - `upload_session_service.py` executes `HeadObject` against R2, validates byte size / object existence, marks session `completed`.
   - `video_source_resolver.py` downloads from R2 into isolated temp path `media/videos/tmp_sources/movsug_r2_<id>_*`, passes file to FFmpeg HLS transcoding, and **deletes temporary file in `finally`** (verified `tmp_sources/` directory empty post-job!).
2. **Mandatory Negative & Security Checks (`P0-12`)**:
   - Calling `/complete` when object does NOT exist in R2 rejects cleanly (`400`/`404`) without launching FFmpeg.
   - Re-calling `/complete` on already completed/expired session is rejected or idempotent cleanly without duplicate FFmpeg jobs.
   - Non-admin user calling `/uploads` or `/complete` receives `403 Forbidden`.
   - Run `python scripts/cleanup_r2_uploads.py` in `--dry-run` mode confirming protected/completed objects are never touched.
   - Archive redacted logs (all presigned URL query signatures, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, bucket account IDs masked `[REDACTED]`).

---

## 5. Browser Playback & Resume Acceptance (`F10`, `M06.03`, `P0-10`)

- **Unit Level**: Complete `frontend/src/components/__tests__/HlsPlayer.test.tsx` covering `hls.js` initialization, manual level selection, `Auto` ABR reset, error recovery UI, and unmount cleanup.
- **Browser Runtime (`>= 4` streams: `2 F09A` + `2 F09B`)**:
  - Verify playback start, manual quality selection change observed in browser network requests, `Auto` ABR switching, seek past `30%`, `F06` progress callback save, full page reload, and timestamp resume within `<= 5s` tolerance on both desktop (`1280px`) and mobile (`375px`) viewports with zero uncaught console errors.
