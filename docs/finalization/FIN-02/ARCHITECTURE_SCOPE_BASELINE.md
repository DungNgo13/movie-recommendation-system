# Architecture Scope Baseline — MovSug Finalization (FIN-02)

| Field | Value |
|---|---|
| **Document Status** | `READY_FOR_OWNER_REVIEW` |
| **Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Supersedes Outdated Docs** | Snapshot facts in `README.md` and `docs/REPORT_FACTS_SNAPSHOT.md` (`2661486`, 2026-07-19) until updated in FIN-07 |

---

## 1. Verified Runtime Topology (Baseline at `ee6b7f7`)

```mermaid
flowchart LR
  subgraph Client["Browser Client"]
    SPA["React 19 + TypeScript + Vite 8 SPA"]
    Player["HlsPlayer (hls.js 1.6.15 + Plyr 3.8.4)"]
  end

  subgraph Backend["FastAPI Application (Python 3.14.3 / Uvicorn)"]
    Routers["16 REST Routers (/api/v1/*)"]
    Services["Business Services Layer"]
    Rec["TF-IDF v1.1 + Cosine Engine (Default)\n[Optional: MMR / Semantic]"]
    Queue["asyncio.Queue + Singleton encoding_worker"]
    Static["StaticFiles (/media, /uploads)"]
  end

  subgraph Infra["Local / External Systems"]
    DB[("SQLite dev / PostgreSQL prod\n12 Tables, 8 Alembic Migrations")]
    FF["FFmpeg / FFprobe Subprocess"]
    Disk[("Local Disk media/")]
    TMDB["TMDB API v3 (Admin On-Demand, Feature-Flagged)"]
    SMTP["Gmail SMTP (Optional, Console Fallback)"]
    R2["Cloudflare R2 (Optional Extension, Unit-Tested Mocked)"]
  end

  SPA -->|"Bearer JWT + JSON"| Routers --> Services --> DB
  Services --> Rec --> DB
  Services --> TMDB
  Services --> SMTP
  Routers -->|"POST /process-hls"| Queue --> FF --> Disk
  Player -->|"GET /media/videos/hls/*.m3u8, *.ts"| Static --> Disk
  Services -.->|"Optional R2 mode"| R2
```

---

## 2. Database Schema Inventory (12 Verified Tables)

Inspected directly from `Base.metadata.tables` on `ee6b7f7`:

| # | Table Name | Feature Group | Migration Origin / Notes |
|---:|---|---|---|
| 1 | `users` | F01 | Pre-Alembic baseline; `status` column (`active`/`suspect`), login tracking, reset token |
| 2 | `movies` | F02, F03, F09, F10 | Pre-Alembic baseline + migrations `c3a1f7e9d042`, `e5f3a1b2c7d8`, `f7c3d9a1b2e4`, `b8a4e2c1d905` |
| 3 | `ratings` | F04, F07 | `UNIQUE(user_id, movie_id)`, `CHECK(rating >= 1 AND rating <= 5)` |
| 4 | `user_favorites` | F05, F07 | `UNIQUE(user_id, movie_id)` |
| 5 | `watch_history` | F06, F07 | `UNIQUE(user_id, movie_id)`, last-state progress & `is_completed` (`>= 95%`) |
| 6 | `admin_audit_logs` | F03 | Admin audit log entries (linked by `admin_user_email` string) |
| 7 | `movie_assets` | F03 | Added in `d4b2e8f1a053` — asset license & rights metadata |
| 8 | `upload_sessions` | F09 *(R2 opt)* | Added in `f7c3d9a1b2e4` + `a1e5c7b9d3f2` — R2 upload session lifecycle |
| 9 | `metadata_enrichment_jobs` | F03 *(TMDB)* | Added in `b8a4e2c1d905` — HITL staging job state & active lock |
| 10 | `metadata_candidates` | F03 *(TMDB)* | Added in `b8a4e2c1d905` — candidate matches & proposed/existing/conflict JSONs |
| 11 | `metadata_review_events` | F03 *(TMDB)* | Added in `b8a4e2c1d905` — admin select/approve/reject audit events |
| 12 | `metadata_field_provenances` | F03 *(TMDB)* | Added in `b8a4e2c1d905` — per-field provenance history |

**Schema Bootstrap Gap (`P0-02`)**: Alembic chain has 8 revisions (`1780d0eefc59` → `b8a4e2c1d905`), where `1780d0eefc59` runs `batch_alter_table` on tables 1–6 without `op.create_table()`. Blank databases fail `alembic upgrade head` until remediated in FIN-04.

---

## 3. FastAPI Router Inventory (16 Routers)

1. `movies.py` (`/api/v1/movies/*` — catalog CRUD, local media uploads, HLS process/status/cancel)
2. `auth.py` (`/api/v1/auth/*` — register, login, refresh, me, forgot/reset/change password)
3. `users.py` (`/api/v1/users/me/avatar`)
4. `favorites.py` (`/api/v1/favorites/*`)
5. `ratings.py` (`/api/v1/ratings/*`)
6. `history.py` (`/api/v1/history/*` — legacy watch history surface)
7. `watch_progress.py` (`/api/v1/watch-progress/*` — active Continue Watching surface)
8. `recommendations.py` (`/api/v1/recommendations/me`)
9. `movie_assets.py` (`/api/v1/movies/{movie_id}/assets`)
10. `admin_dashboard.py` (`/api/v1/admin/dashboard`)
11. `admin_users.py` (`/api/v1/admin/users/*`)
12. `admin_logs.py` (`/api/v1/admin/logs`)
13. `admin_recommendations.py` (`/api/v1/admin/recommendations/explain/{user_id}`)
14. `admin_metadata_enrichment.py` (`/api/v1/admin/movies/{id}/enrichment/*`, `/api/v1/admin/enrichment/jobs/*`)
15. `admin_uploads.py` (`/api/v1/admin/movies/{id}/uploads*` — R2 optional)
16. `admin_movie_source.py` (`/api/v1/admin/movies/{id}/source` — R2/local status)

**Operations Gap**: Only `GET /` exists in [backend/app/main.py](../../../backend/app/main.py); a `/api/v1/health` readiness endpoint (checking DB connectivity) is slated for FIN-04/FIN-06.

---

## 4. Architectural Scope Freeze Rules (FIN-02 → FIN-09)

1. **No new feature subsystems**: Focus exclusively on stabilization (`P0-01`..`P0-11`), QA/CI (`FIN-06`), user experiment (`FIN-05`), and documentation/defense (`FIN-07`..`FIN-10`).
2. **Preserve optional extensions untouched unless fixing a bug**: Do not delete `upload_sessions`, `r2_storage_service.py`, `semantic_engine.py`, or `mmr.py`.
3. **Maintain migration backward compatibility**: Never destructively rewrite already-applied production Alembic revisions without compatibility checks and owner sign-off.
