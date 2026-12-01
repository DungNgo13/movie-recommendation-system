# Product Scope Freeze Proposal — MovSug Finalization (FIN-02)

| Field | Value |
|---|---|
| **Document Status** | `READY_FOR_OWNER_REVIEW` *(NOT APPROVED / NOT FROZEN until owner & supervisor sign-off)* |
| **Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Target Commitment Date** | `2026-12-12` |

---

## 1. Product Identity & Purpose

**MovSug (Laetus)** is an academic full-stack web platform combining:
1. A movie streaming web application (user discovery, playback, ratings, favorites, watch progress, admin management).
2. An explainable **content-based recommendation engine** (`TF-IDF v1.1 + Cosine Similarity` production baseline).
3. **Multi-quality HLS adaptive video streaming** processed locally via FFmpeg and played in-browser via `hls.js` + `Plyr`.

It is a non-commercial graduation project built for academic demonstration, empirical evaluation, and defense — not a commercial streaming service.

---

## 2. MoSCoW Scope Summary

### 2.1 MUST HAVE — Mandatory Product Scope (F01–F10)
All ten core feature groups are mandatory to preserve project completeness and end-to-end demonstrability:
- **F01**: Authentication, role-based access (`user` / `admin`), password reset/change security fixes, and user profile/avatar.
- **F02**: Movie discovery, pagination, search, genre/year/person/keyword filtering, and bilingual UI display (`EN`/`VI`).
- **F03**: Movie administration (CRUD, license/source tracking, dashboard metrics, audit logs, existing Human-in-the-Loop TMDB enrichment workflow).
- **F04**: Movie star ratings (`1–5`), upsert, retrieval, and user rating history.
- **F05**: Favorites management (authenticated CRUD + guest localStorage merge on login + fixed `movies.json` i18n keys).
- **F06**: Watch history and Continue Watching resume progress tracking (`>= 95%` completion threshold).
- **F07**: Personalized recommendations (`TF-IDF v1.1 + Cosine Similarity`, weighted user profile, R1 seen-item exclusion, R2 negative rating suppression, candidate filtering).
- **F08**: Deterministic cold-start fallback (R3) and **grounded** user + admin explanations.
- **F09**: Local video upload (`mp4`) and serialized FFmpeg multi-quality HLS encoding queue + restart recovery (H1/H2).
- **F10**: Multi-quality HLS browser playback (`hls.js` + `Plyr`) with quality switching, Auto ABR, and progress persistence.

*See [FEATURE_SCOPE_MATRIX.md](FEATURE_SCOPE_MATRIX.md) for per-feature boundaries, defects, dependencies, and acceptance criteria.*

### 2.2 SHOULD HAVE — Supporting Features Already Implemented
- **Admin Recsys Explainer** (`GET /api/v1/admin/recommendations/explain/{user_id}`) — key defense demonstration tool (requires grounded genre/cast overlap fix `P0-11`).
- **Human-in-the-Loop TMDB Metadata Enrichment & Field Provenance** — already implemented and live-verified in `d7af693`; retained as admin productivity tool without requiring bulk MovieLens live runs.
- **Test & Evaluation Center (TEC)** (`test_center/`) — regression orchestrator; fix `Phase8DCollector` path (`run_002`).
- **Bilingual Display Metadata (`title_vi`, `overview_vi`, `keyword_labels_vi`)** with recommendation vector invariance (`test_recommendation_invariance.py`).

### 2.3 COULD HAVE — Optional Extensions (Preserved in Codebase, Non-Blocking)
- **MMR Diversity Re-ranking** (`MMR_ENABLED=true`): kept as optional environment-flagged research feature with documented relevance-diversity trade-off.
- **Semantic Embeddings** (`RECOMMENDATION_STRATEGY=semantic_en|semantic_multi`): kept as optional research artifact & fallback-safe engine path; not production default.
- **Cloudflare R2 Direct Upload & R2 Source Resolver**: existing code (`upload_sessions`, `r2_storage_service.py`, `R2DirectUpload.tsx`) preserved and unit-tested with mocks; live R2 bucket validation is **optional** and **non-blocking** for graduation if local upload + local FFmpeg HLS works end-to-end.
- **Docker / docker-compose reproducibility packaging**: optional unless required by official rubric.
- **Additional small-scale TMDB enrichment experiments** (subject to explicit authorization).

### 2.4 WON'T HAVE — Explicit Out-of-Scope Exclusions
The following items are **explicitly excluded** from the FIN-02..FIN-10 finalization period:
1. New hybrid collaborative-filtering or deep-learning recommendation engine.
2. Large-scale live TMDB enrichment across the entire 9,742-movie MovieLens catalog (~19.5k requests / ~81 min at 4 RPS).
3. Commercial-scale cloud CDN / distributed transcoding workers (Celery/Kafka/Kubernetes).
4. Native iOS/Android mobile applications.
5. Payment gateways, subscriptions, billing, or ad-tech.
6. Commercial Widevine / FairPlay DRM encryption.
7. Multi-tenancy or public user-generated video hosting.

---

## 3. Approval & Freeze Gate

This scope remains **`PROPOSED` / `READY_FOR_OWNER_REVIEW`** until:
1. Official school documents (`Rubric_Do_An_Mon_Hoc_CNPM_v2.docx`, draft commitment `.docx`, topic objective `.docx`) are supplied and reconciled.
2. Project owner and supervisor approve the mandatory vs. optional boundaries prior to `2026-12-12`.
3. Open decisions in [SCOPE_DECISION_REGISTER.md](SCOPE_DECISION_REGISTER.md) are resolved.
