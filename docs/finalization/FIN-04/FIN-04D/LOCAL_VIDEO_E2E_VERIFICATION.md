# Local Video E2E Verification (`F09A` Upload, FFmpeg/FFprobe & Failure Recovery) — FIN-04D1

| Field | Value |
|---|---|
| **Verification Date** | `2026-12-05` (`+07:00`) |
| **Branch & Base** | `feat/fin-04d1-local-hls-e2e` @ `a2bb288c2fa0` (branched from `ci/fin-06a-linux-postgres-gates` @ `a57cb8cd4e9a`) |
| **Media Toolkit** | `ffmpeg` & `ffprobe` `2026-04-01-git-eedf8f0165-essentials_build-www.gyan.dev` (`C:\ffmpeg\bin\`) |
| **Encoders Verified** | `libx264`, `libx265`, `libvpx`, `libvpx-vp9`, `aac` |
| **Runtime Isolation** | Explicit isolated SQLite DB `fin04d1.db` (Alembic head `c9f1d4e8a723`, `13` tables) & isolated `media/` directory outside the Git repository; backend bound to `http://127.0.0.1:8000` (`R2=""`, `TMDB_ENABLE_LIVE_REQUESTS=false`, `SMTP_PASSWORD=""`). |

---

## 1. Test Media Inventory (Legitimate Self-Generated Synthetic CC0 Sources)

No copyrighted material was downloaded or placed in the repository. Two H.264/AAC MP4 fixtures (with `1s` GOP keyframes via `-g 30` for sub-second seeking accuracy) and one invalid-header negative fixture were generated locally via `ffmpeg -f lavfi` inside the isolated scratch directory:

| Sample ID | Filename & Usage Rights | SHA-256 | Size (bytes) | Dimensions & Duration | Codecs |
|---|---|---|---|---|---|
| `sample1` | `sample1_1080p_40s.mp4` (`testsrc2` + `440Hz sine`; self-generated Public Domain / CC0) | `7d29e008a75679ea06e755962c1fa0847bde7191f76500445e709941a02c6cfc` | `23,326,087` | `1920x1080`, `40.000s` (`30fps`, `4665 kbps`) | `h264` (`avc1.640028`) + `aac` (`mp4a.40.2`, `48kHz`) |
| `sample2` | `sample2_480p_36s.mp4` (`testsrc2` hue-shifted + `660Hz sine`; self-generated Public Domain / CC0) | `d5650a4464ad9d50f5577d1862fb18c9478c12d080edc3b9362c3ea1ad3a31cb` | `5,604,635` | `854x480`, `36.000s` (`30fps`, `1245 kbps`) | `h264` (`avc1.64001f`) + `aac` (`mp4a.40.2`, `48kHz`) |
| `sample3_corrupt` | `sample3_corrupt.mp4` (invalid binary header bytes; negative fixture) | recorded in scratch inventory (`592` bytes invalid header) | `592` | `N/A` (unparseable) | Invalid |

---

## 2. Live F09A Upload & Real FFmpeg Execution Results

Executed against the running FastAPI backend (`127.0.0.1:8000`) authenticated as disposable test admin (`fin04d1_admin@movsug.example.com`):

| Metric | Sample 1 (`1080p` Multi-Tier) | Sample 2 (`480p` No-Upscaling) | Sample 3 (`Corrupt MP4`) |
|---|---|---|---|
| **Movie UUID** | `6b79a51a-0142-47d2-bfa4-e41b9d77088d` | `b800bf01-4851-4853-aa9b-a614d6053b03` | `2ba88a08-12fe-4eca-b734-c9cbc1ca37a6` |
| **POST `/video` Status & Upload Time** | `200 OK` (`0.086s`) | `200 OK` (`0.052s`) | `200 OK` (`0.014s`) |
| **Source Size (bytes)** | `23,326,087` | `5,604,635` | `592` |
| **POST `/process-hls` Status** | `202 Accepted` | `202 Accepted` | `202 Accepted` |
| **Duplicate `/process-hls` Mid-Job** | **`409 Conflict`** *(rejected)* | `N/A` (not re-probed on S2) | `N/A` |
| **Processing Duration** | `9.379s` | `3.258s` | `0.436s` |
| **Observed Status Progress** | `Analyzing video` -> `Converting (360p..1080p)` `6%..97%` -> `ready (100%)` | `Converting (360p, 480p)` `21%..93%` -> `ready (100%)` | `processing` -> **`failed`** (`step="Failed"`) |
| **Final `available_qualities`** | `360p,480p,720p,1080p` (`4` variants) | `360p,480p` (`2` variants — zero upscaling!) | `null` |
| **HLS Output Size / Segments** | `53,327,494` bytes / `16` segments (`4` per tier) | `10,717,691` bytes / `8` segments (`4` per tier) | Cleaned (none published) |
| **Processing Error** | `null` | `null` | `"Could not read video stream or dimensions via FFprobe."` |

---

## 3. Deep FFprobe, Playlist Syntax & HTTP Serving Verification

### Sample 1 (`master.m3u8` HTTP `200`, `Content-Type: application/vnd.apple.mpegurl`):

| Variant Playlist | `#EXT-X-STREAM-INF` Resolution & Bandwidth | Segments | Duration Sum | FFprobe Video / Audio | `.ts` HTTP Status & `Content-Type` |
|---|---|---|---|---|---|
| `v0_playlist.m3u8` | `640x360`, `BANDWIDTH=998595`, `avc1.64001e,mp4a.40.2` | `4` (`#EXT-X-ENDLIST` present) | `40.0s` | `640x360` `h264` + `aac` | `200`, `video/mp2t` |
| `v1_playlist.m3u8` | `854x480`, `BANDWIDTH=1398539`, `avc1.64001f,mp4a.40.2` | `4` (`#EXT-X-ENDLIST` present) | `40.0s` | `854x480` `h264` + `aac` | `200`, `video/mp2t` |
| `v2_playlist.m3u8` | `1280x720`, `BANDWIDTH=3050653`, `avc1.64001f,mp4a.40.2` | `4` (`#EXT-X-ENDLIST` present) | `40.0s` | `1280x720` `h264` + `aac` | `200`, `video/mp2t` |
| `v3_playlist.m3u8` | `1920x1080`, `BANDWIDTH=5360256`, `avc1.640028,mp4a.40.2` | `4` (`#EXT-X-ENDLIST` present) | `40.0s` | `1920x1080` `h264` + `aac` | `200`, `video/mp2t` |

- **Full HTTP Decode Check**: `ffmpeg -v error -i http://127.0.0.1:8000/media/videos/hls/movie_6b79a51a-0142-47d2-bfa4-e41b9d77088d/master.m3u8 -f null -` -> **`returncode=0`**, `stderr=""`.

### Sample 2 (`master.m3u8` HTTP `200`, `Content-Type: application/vnd.apple.mpegurl`):

| Variant Playlist | `#EXT-X-STREAM-INF` Resolution & Bandwidth | Segments | Duration Sum | FFprobe Video / Audio | `.ts` HTTP Status & `Content-Type` |
|---|---|---|---|---|---|
| `v0_playlist.m3u8` | `640x360`, `BANDWIDTH=997151`, `avc1.64001e,mp4a.40.2` | `4` (`#EXT-X-ENDLIST` present) | `36.0s` | `640x360` `h264` + `aac` | `200`, `video/mp2t` |
| `v1_playlist.m3u8` | `854x480`, `BANDWIDTH=1418572`, `avc1.64001f,mp4a.40.2` | `4` (`#EXT-X-ENDLIST` present) | `36.0s` | `854x480` `h264` + `aac` | `200`, `video/mp2t` |

- **No-Upscaling Policy**: Verified strictly zero `720p` or `1080p` outputs for `854x480` input.
- **Full HTTP Decode Check**: `ffmpeg -v error -i http://127.0.0.1:8000/media/videos/hls/movie_b800bf01-4851-4853-aa9b-a614d6053b03/master.m3u8 -f null -` -> **`returncode=0`**, `stderr=""`.

---

## 4. Negative, Recovery & Security Test Matrix

Verified both via automated tests ([test_local_video_streaming.py](../../../../backend/tests/test_local_video_streaming.py), `11/11` passed) and against the live isolated server (`127.0.0.1:8000`):

| Case | Verification Method | Expected & Observed Outcome |
|---|---|---|
| Unauthenticated upload | Live API + pytest | `401 Unauthorized` |
| Non-admin user upload | Live API + pytest | `403 Forbidden` |
| Suspect-locked admin upload | pytest (`status="suspect"`) | `403 Forbidden` |
| Wrong-purpose JWT (`change_password` as `access`) | pytest | `401 Unauthorized` |
| Stale `token_version` JWT | pytest | `401 Unauthorized` |
| Missing `movie_id` (`/video` & `/process-hls`) | pytest | `404 Not Found` |
| Filename extension path traversal (`../../evil/movie.mp4/../../escape.sh`) | pytest | Sanitized into `media/videos/source/movie_<id>/source_<ts>.sh`; zero escape |
| Invalid MIME (`text/plain`) | Live API + pytest | `400 Bad Request` |
| Empty `0`-byte MP4 | Live API + pytest | `400 Bad Request` (`"Video file cannot be empty."`) |
| Corrupted / truncated MP4 via real FFprobe | Live API (`sample3_corrupt`) + pytest | Transitions cleanly to `processing_status="failed"`, `hls_playlist_path=None` (never stuck) |
| Missing source file on disk | pytest | Transitions cleanly to `processing_status="failed"` |
| Incomplete HLS variant (`#EXT-X-ENDLIST` missing) / `0`-byte `.ts` / missing `.ts` | pytest (`_verify_hls_output`) | Rejected (`False`); prevents invalid `"ready"` state |
| Duplicate `/process-hls` submission while active | Live API (`409` on Sample 1) + pytest | `409 Conflict` |
| Interrupted encode (`cancel_encode_task` & server restart `recover_stuck_encodes`) | pytest | Transitions to `processing_status="failed"` (`step="Cancelled"` / `"Interrupted"`) with partial HLS cleaned |
| Static serving Content-Type | Live HTTP + pytest | `.m3u8` -> `application/vnd.apple.mpegurl`; `.ts` -> `video/mp2t` |

---

## 5. Known Architectural Limitations (Documented — Not Quietly Swallowed)

1. **In-Memory Encoding Queue (`hls_service.py::encode_queue`)**: Queued jobs reside in a process-local `asyncio.Queue` rather than a persistent broker (e.g., Redis/Celery/RQ). On process restart, `main.py` lifespan invokes `recover_stuck_encodes()` cleanly marking stranded `"processing"` rows as `"failed"` (`step="Interrupted"`) so admins can re-trigger without permanent deadlocks; multi-worker horizontal scaling would still require moving the queue out of process memory in a later phase (`P0-07`).
2. **Nginx / VPS Production Serving**: Local validation verified FastAPI `StaticFiles` behind Vite dev/preview proxies; live Nginx caching and multi-worker deployment on the VPS remain outside FIN-04D1 scope.
