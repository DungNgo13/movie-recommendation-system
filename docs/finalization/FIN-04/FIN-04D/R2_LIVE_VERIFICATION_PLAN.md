# FIN-04D2 Live Verification Plan — Cloudflare R2 Direct Upload & HLS Pipeline (`P0-12`)

| Field | Value |
|---|---|
| **Target Work Package** | **FIN-04D2** (`P0-12` — `F09B` Cloudflare R2 Direct Upload -> Verification -> Resolver -> FFmpeg HLS -> Playback) |
| **Current Status** | **`READY_FOR_AUTHORIZED_R2_EXECUTION`** (this document contains source-code inspection & plan only; **zero** live R2 network calls were executed during FIN-04D1) |
| **Prerequisite** | **FIN-04D1 (`P0-10`) PASSED** |

---

## 1. Inspected Repository R2 Architecture (Static Source Analysis)

1. **Required Configuration (`R2Settings.from_env` in [r2_storage_service.py](../../../../backend/app/services/r2_storage_service.py))**:
   - Required env vars (`REQUIRED_ENV_VARS`): `R2_ENDPOINT`, `R2_ACCESS_KEY_ID`, `R2_SECRET_ACCESS_KEY`, `R2_BUCKET_NAME`.
   - Optional bounded env vars: `R2_PRESIGN_EXPIRES_SECONDS` (`60..3600`, default `900s`), `R2_MAX_UPLOAD_BYTES` (`1..5,000,000,000`, default `5 GB`).
   - Built on `boto3` S3 client (`region_name="auto"`, `signature_version="s3v4"`, `request_checksum_calculation="when_required"` so browser presigned PUT works without extra checksum headers, `total_max_attempts=1` with bounded `_call` retries on `5xx`/`429`/timeouts). Credentials are `repr=False` and never logged.
2. **Upload Session Initiation (`POST /api/v1/admin/movies/{movie_id}/uploads` in [admin_uploads.py](../../../../backend/app/routers/admin_uploads.py) & [upload_session_service.py](../../../../backend/app/services/upload_session_service.py))**:
   - Admin-only JWT + size gate -> generates server-controlled key `sources/movie_<movie_id>/<session_id>/<random_144bit>.<ext>` (client filename never enters object key) and returns a single-use presigned `PUT` URL bound strictly to `Content-Type` (`ALLOWED_VIDEO_CONTENT_TYPES`).
3. **Browser Direct PUT & Completion (`POST /api/v1/admin/movies/{movie_id}/uploads/{session_id}/complete`)**:
   - Browser sends `PUT upload_url` directly to R2 with exact `Content-Type` header.
   - Backend calls `HeadObject` to verify object existence, exact `expected_size`, and normalized `content_type`; uses atomic conditional `UPDATE ... WHERE status = 'pending'` so concurrent completion calls remain race-safe and idempotent.
   - Updates `movies.source_storage = "r2"` and `movies.source_object_key = object_key`.
4. **Temporary Source Download & FFmpeg Integration ([video_source_resolver.py](../../../../backend/app/services/video_source_resolver.py) & [hls_service.py](../../../../backend/app/services/hls_service.py))**:
   - `resolve_video_source(db_movie)` allocates an isolated temp dir (`media/videos/tmp_sources/movsug_r2_<movie_id>_*`), streams the private R2 object via `download_to_path` (`<dest>.part` -> atomic `os.replace`, `8 MB` chunks), validates non-zero size, yields local path to `ffprobe`/`ffmpeg` HLS conversion, and **unconditionally removes the temp directory in `finally`** without deleting the R2 object.
5. **Cleanup Utilities ([upload_cleanup_service.py](../../../../backend/app/services/upload_cleanup_service.py) & [cleanup_r2_uploads.py](../../../../backend/scripts/cleanup_r2_uploads.py))**:
   - `cleanup_r2_uploads.py` defaults to `DRY-RUN` and requires explicit `--execute`.
   - Deletes ONLY objects tied to `failed`/`expired` sessions (or `pending` expired past grace period) inside that session's exact `sources/movie_<movie_id>/<session_id>/` namespace, skipping any active `movies.source_object_key` (`ACTION_SKIPPED_REFERENCED`). Zero bucket-wide list/delete operations exist.

---

## 2. Minimal Owner Authorization Request for FIN-04D2 Execution

To transition `P0-12` (`F09B`) and `FIN-04D` from `PARTIAL` to verified, request explicit single-session owner authorization with these strict safety bounds:

| Guardrail Parameter | Authorized Bound |
|---|---|
| **Target Bucket / Environment** | Dedicated **non-production test R2 bucket** (or isolated test environment only; **never production DB or production movie rows**). *(Note: server code fixes prefix to `sources/movie_<disposable_movie_id>/<session_id>/<token>.mp4`, uniquely isolated per disposable test movie UUID.)* |
| **Credential Scope** | Scoped API token restricted exclusively to the test bucket with `Object Read & Write` (`PutObject`, `HeadObject`, `GetObject`, `DeleteObject`) — **no** Admin/Account/R2-bucket-delete permissions. |
| **Test Media Budget** | Exactly **`2` valid MP4s** (`<= 30 MB` combined total, e.g., `~22.2 MB` `1080p` sample + `~5.3 MB` `480p` sample) + optional `<= 1 MB` negative abort/mismatch probe. |
| **Maximum R2 Request Budget** | **`<= 25` total S3 HTTP requests** across the entire FIN-04D2 run (`<= 3` `PutObject`, `<= 5` `HeadObject`, `<= 3` `GetObject`, `<= 5` explicit key `DeleteObject` cleanup + retries). |
| **Required Verification Flow** | `2` end-to-end runs: Admin `POST /uploads` -> direct `PUT` to R2 -> `POST /complete` (`HeadObject` verification) -> `POST /process-hls` (`resolve_video_source` temp download + cleanup + real FFmpeg HLS) -> Chrome playback -> negative size/type mismatch & unuploaded session abort -> verified temporary file cleanup + explicit single-key R2 test object deletion. |
| **Deletion Safety** | Only the specific `object_key` UUIDs created during FIN-04D2 may be deleted (first test abandoned cleanup via `cleanup_r2_uploads.py --dry-run` -> `--execute`, then remove the `2` disposable completed test objects via explicit `delete_object(key)` after evidence capture). **No bucket-wide deletion, no `ListObjects` wildcard sweep, no touching any existing objects.** |
| **CORS Precondition** | Verify the test bucket's CORS policy permits `PUT` with header `Content-Type` from `http://127.0.0.1:5173` / `http://localhost:5173` before browser upload step. |
