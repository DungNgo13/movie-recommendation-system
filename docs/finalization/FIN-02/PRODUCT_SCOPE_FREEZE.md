# Product Scope Freeze — MovSug Finalization (FIN-02 v1.1)

| Field | Value |
|---|---|
| **Document Status** | **`OWNER_APPROVED`** *(v1.1 closure `2026-12-02`)* |
| **Supervisor Approval** | **`PENDING`** (`approved_by_supervisor = false`) |
| **Official Source Verification** | **`BLOCKED_SOURCE_ACCESS`** (DOCX files missing locally; using verified extracts + owner decisions) |
| **Product Readiness** | **`PARTIAL`** *(preserved from FIN-01)* |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` (`HEAD` at closure start: `6bba7d0`) |
| **Target University Commitment** | `2026-12-12` |

---

## 1. Product Identity & Purpose

**MovSug (Laetus)** — Topic: *"Xây dựng website gợi ý phim"* — is a two-student university graduation software engineering project (`Ngô Đình Dũng — 24810080`, `Nguyễn Thanh Hoàng — 24810082`, Supervisor `TS. PHAN THỊ THỂ`) combining:
1. A full-stack movie streaming web application (React 19 + FastAPI + PostgreSQL/SQLite).
2. An explainable **content-based recommendation engine** (`TF-IDF v1.1 + Cosine Similarity` production default).
3. **Dual-source multi-quality HLS adaptive video streaming** (`F09A` local MP4 upload + `F09B` Cloudflare R2 direct upload → local FFmpeg HLS transcoding → `hls.js` + `Plyr` browser playback).
4. **Automated CI/CD & public evaluation deployment** on Linux VPS `https://tltn.laetus.io.vn` with a reproducible local fallback environment.

---

## 2. MoSCoW Scope Summary (Owner-Approved v1.1)

### 2.1 MUST HAVE — Mandatory Product Scope (`F01`–`F10`, Dual `F09A`/`F09B`, VPS + CD)
- **F01**: Authentication, role-based access (`user` / `admin`), enforced `suspect` lockout/recovery (`DEC-05`), JWT `purpose` separation, atomic single-use password-change confirmation, rate limiting, and user profile/avatar.
- **F02**: Movie discovery, pagination, search, genre/year/director/cast/keyword filtering, bilingual UI (`EN`/`VI`), and clean database seed/bootstrap (`Option A`, `DEC-04`).
- **F03**: Movie administration (CRUD, license/source tracking, dashboard metrics, audit logs).
- **F04**: Movie star ratings (`1–5`), upsert, retrieval, user history, and `404` movie existence validation.
- **F05**: Favorites management (authenticated CRUD + guest `localStorage` merge + deduplicated i18n keys).
- **F06**: Watch history and Continue Watching resume tracking (`>= 95%` completion threshold).
- **F07**: Personalized recommendations (`TF-IDF v1.1 + Cosine Similarity`, weighted user profile, R1 seen-item exclusion, R2 negative-feedback precedence, candidate filtering, sparse/empty handling).
- **F08**: Deterministic cold-start fallback (R3) and **grounded user-facing explanations** (`MUST`).
- **F09A**: Local MP4 upload, serialized FFmpeg/FFprobe processing, multi-quality HLS generation, error handling & restart recovery (`>= 2` real end-to-end samples verified).
- **F09B**: Cloudflare R2 direct upload (`upload_sessions`, presigned PUT, `HeadObject` completion verification, secure source download to temp, cleanup) and FFmpeg HLS processing (`>= 2` real live R2 end-to-end samples verified; mandatory release gate `P0-12`).
- **F10**: Multi-quality HLS browser playback (`hls.js` + `Plyr`, Auto ABR, manual quality switch, progress persistence) verified across both `F09A` and `F09B` streams.
- **VPS & Automated CI/CD (`DEC-03`)**: Public Linux VPS evaluation deployment at `https://tltn.laetus.io.vn` (Nginx, HTTPS, PostgreSQL, FastAPI/Uvicorn, React SPA), automated CI/CD pipeline, health checks, rollback procedure, and reproducible local fallback.

### 2.2 SHOULD HAVE — Supporting Capabilities (Preserved)
- **Admin Recsys Explainer** (`GET /api/v1/admin/recommendations/explain/{user_id}` — with `P0-11` overlap grounding fix).
- **Existing Human-in-the-Loop TMDB Metadata Enrichment & Provenance** (already live-verified at `d7af693`; preserved as admin tool).
- **Bilingual Display Metadata (`title_vi`, `overview_vi`, `keyword_labels_vi`)** with vector invariance.
- **Test & Evaluation Center (`test_center/`)** (update `Phase8DCollector` to point to recovery `run_002`).

### 2.3 COULD HAVE — Optional Extensions (Preserved in Codebase, Non-Blocking)
- **MMR Diversity Re-ranking (`MMR_ENABLED`)**: Optional research extension; no statistically significant ranking gain claimed.
- **Semantic Embeddings (`semantic_en`, `semantic_multi`)**: Optional research extension with safe fallback to `TF-IDF v1.1`.
- **Docker Packaging (`DEC-09`)**: Optional for product acceptance; note explicit rubric caveat that `TC2.6 Level 5` specifies Docker packaging unless supervisor confirms non-Docker equivalence.
- **Additional small-scale TMDB experiments**: Optional only with separate explicit authorization (`DEC-07`: no additional live TMDB experiments initiated).

### 2.4 WON'T HAVE — Explicit Out-of-Scope Exclusions
1. New hybrid collaborative-filtering or deep-learning recommendation engine.
2. Large-scale live TMDB enrichment across the entire 9,742-movie MovieLens catalog.
3. Commercial-scale distributed transcoding/CDN infrastructure.
4. Native iOS/Android mobile applications.
5. Payment gateways, subscriptions, billing, or ad-tech.
6. Commercial DRM (Widevine / FairPlay).

---

## 3. Revision & Approval Note

Supersedes v1.0 (`6bba7d0`, `2026-12-01`) per [FIN02_REVISION_CHANGELOG.md](FIN02_REVISION_CHANGELOG.md). Owner approval is recorded in [FIN02_OWNER_APPROVAL.md](FIN02_OWNER_APPROVAL.md); supervisor sign-off and raw `.docx` source reconciliation remain open gates.
