# Architecture Scope Baseline — MovSug Finalization (FIN-02 v1.1)

| Field | Value |
|---|---|
| **Document Status** | **`OWNER_APPROVED`** (`DEC-03`, `DEC-04`, `DEC-06`, `DEC-09` reconciled `2026-12-02`; `supervisor_approval: PENDING`) |
| **Actual Runtime Verification** | VPS (`https://tltn.laetus.io.vn`) & live R2 runtime remain **`NOT_VERIFIED`** until FIN-04/FIN-06 |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |

---

## 1. Approved Target Production & Fallback Architecture

```mermaid
flowchart LR
  subgraph Client["Browser Client (SPA)"]
    SPA["React 19 + TypeScript + Vite 8"]
    Player["HlsPlayer (hls.js 1.6.15 + Plyr 3.8.4)"]
    SPA -->|Direct PUT via Presigned URL| R2
  end

  subgraph VPS["Mandatory Evaluation VPS: https://tltn.laetus.io.vn (NOT_VERIFIED)\n[Local Reproducible Fallback Supported]"]
    Nginx["Nginx Reverse Proxy + HTTPS (Certbot)"]
    UV["Uvicorn / FastAPI (16 Routers, /api/v1/*)"]
    Rec["TF-IDF v1.1 + Cosine Engine (Default)\n[Optional: MMR / Semantic]"]
    Queue["asyncio.Queue + Singleton encoding_worker"]
    Static["StaticFiles / Nginx Media Delivery (/media, /uploads)"]
    DB[("PostgreSQL (VPS Prod) / SQLite (Dev)\n12 Tables, 8 Alembic Migrations")]
    FF["FFmpeg / FFprobe Subprocess"]
    Disk[("Local Disk media/videos/hls/ & source/")]
  end

  subgraph Cloud["External Services"]
    R2[("Cloudflare R2 (Mandatory F09B Source Storage)\nsources/movie_<id>/<session_id>/<rand>.mp4")]
    TMDB["TMDB API v3 (Admin HITL, Feature-Flagged)"]
    SMTP["Gmail SMTP (Console Fallback)"]
    CI["GitHub Actions CI/CD (Mandatory)"]
  end

  SPA -->|"HTTPS + Bearer JWT"| Nginx --> UV --> DB
  UV --> Rec --> DB
  UV -->|"F09A Local MP4"| Disk
  UV -->|"F09B UploadSession + HeadObject"| R2
  UV -->|"POST /process-hls"| Queue --> FF
  FF -->|"F09B Temp Download & Cleanup\n(video_source_resolver.py)"| R2
  FF -->|"F09A/F09B Transcoded HLS (.m3u8/.ts)"| Disk
  Player -->|"GET /media/videos/hls/*.m3u8, *.ts"| Nginx --> Static --> Disk
  UV --> TMDB
  UV --> SMTP
  CI -.->|"Build, Lint, Test, Scan, Auto-Deploy"| VPS
```

---

## 2. Source Storage vs. Transcoded HLS Delivery Architecture (`DEC-06`)

Inspected directly in [upload_session_service.py](../../../backend/app/services/upload_session_service.py), [movie_source_service.py](../../../backend/app/services/movie_source_service.py), [video_source_resolver.py](../../../backend/app/services/video_source_resolver.py), and [hls_service.py](../../../backend/app/services/hls_service.py):

1. **Dual Mandatory Upload/Source Storage (`F09A` + `F09B`)**:
   - **`F09A` (Local)**: `POST /api/v1/movies/{id}/video` saves validated MP4 under `media/videos/source/`, sets `source_storage="local"`.
   - **`F09B` (Cloudflare R2)**: `POST /api/v1/admin/movies/{id}/uploads` creates `UploadSession` (`pending`), generates unguessable server key `sources/movie_<id>/<session_id>/<random>.<ext>`, issues short-lived presigned PUT URL (never stored in DB). Browser uploads directly to R2. `POST .../complete` calls `HeadObject` to verify object existence, expected byte size, and content type, then sets `source_storage="r2"` and `source_object_key`. Cleanup of failed/expired sessions is handled via `upload_cleanup_service.py`.
2. **Unified Transcoding & Local HLS Delivery**:
   - On `POST /api/v1/movies/{id}/process-hls`, `video_source_resolver.resolve_video_source()` either reads local disk (`F09A`) or downloads the private R2 object into an isolated temp directory `media/videos/tmp_sources/movsug_r2_<id>_*` (`F09B`), executes FFmpeg, writes multi-quality `.m3u8` + `.ts` segments to `media/videos/hls/movie_{id}/` on the server disk, and guarantees temp cleanup in `finally`.
   - **Rule (`DEC-06`)**: Transcoded HLS output remains served locally from `/media/videos/hls/` (via FastAPI/Nginx) unless verified requirements dictate R2 HLS output; source storage and transcoded delivery are explicitly distinct.

---

## 3. Database Schema (12 Tables) & Routers (16)

Unchanged from v1.0 code inventory (`users`, `movies`, `ratings`, `user_favorites`, `watch_history`, `admin_audit_logs`, `movie_assets`, `upload_sessions`, `metadata_enrichment_jobs`, `metadata_candidates`, `metadata_review_events`, `metadata_field_provenances`; 8 Alembic migrations `1780d0eefc59` → `b8a4e2c1d905`; 16 FastAPI routers).
- **Mandatory Addition Planned for FIN-04/FIN-06**: `GET /api/v1/health` (DB readiness check) + Option A blank-DB migration bootstrap (`P0-02`) + live VPS Nginx/HTTPS/CD pipeline (`DEC-03`).
- **Docker Packaging (`DEC-09`)**: Optional for product acceptance; official rubric `TC2.6 Level 5` explicitly includes Docker packaging, so omitting Docker must be flagged as a potential Level 5 alignment limitation unless supervisor confirms non-Docker equivalence.
