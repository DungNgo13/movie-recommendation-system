# Feature Scope Matrix (F01–F10, F09A & F09B) — MovSug Finalization (FIN-02 v1.1)

| Field | Value |
|---|---|
| **Document Status** | `OWNER_APPROVED` (`supervisor_approval: PENDING`, `official_source_verification: BLOCKED_SOURCE_ACCESS`) |
| **Date** | `2026-12-02` (UTC+7) |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **MoSCoW Scope** | `F01`–`F10` (splitting `F09` into mandatory `F09A` + `F09B`) are all **MUST HAVE** |

---

## F01 — Authentication & Authorization (`MUST`)
- **Business Objective**: Secure registration, JWT authentication, role-based access (`user`/`admin`), password recovery/change, and profile/avatar management.
- **User Roles**: Anonymous guest, Authenticated `user`, `admin`.
- **In-Scope Behavior**: Register with password complexity; bcrypt hashing; `HS256` JWT + sliding refresh; forgot/reset password; email-confirmed change password; admin security audit & role update; **DEC-05 mandatory controls**: `suspect` lockout after 5 failures blocking login/refresh/protected routes; recovery via reset/admin; JWT `purpose` separation across all paths; **atomic** single-use password-change confirmation; rate limiting with trusted-proxy consideration; account-enumeration protection & audit logging.
- **Out-of-Scope Behavior**: OAuth2/SSO, MFA/2FA, enterprise distributed session store.
- **Existing Implementation**: [backend/app/routers/auth.py](../../../backend/app/routers/auth.py), [backend/app/routers/admin_users.py](../../../backend/app/routers/admin_users.py), [backend/app/routers/users.py](../../../backend/app/routers/users.py), [backend/app/services/auth_service.py](../../../backend/app/services/auth_service.py), [backend/app/core/security.py](../../../backend/app/core/security.py), [frontend/src/pages/LoginPage.tsx](../../../frontend/src/pages/LoginPage.tsx), [frontend/src/pages/AdminUsersPage.tsx](../../../frontend/src/pages/AdminUsersPage.tsx).
- **Known Defects**: `SEC-01` (`suspect` status unenforced), `SEC-02` (no rate limiting), `SEC-03` (`change_password` JWT reusable non-atomically & accepted by `get_current_user`), `admin_users.py` 39% cov, `mail_service.py` pathless `load_dotenv()`.
- **Functional Acceptance Criteria**: See `AC-F01-001`..`AC-F01-006` in [FIN-03 PRODUCT_ACCEPTANCE_CRITERIA.md](../FIN-03/PRODUCT_ACCEPTANCE_CRITERIA.md).
- **Dependencies**: `users` table, `SECRET_KEY`, SMTP/console fallback, Nginx `X-Forwarded-For` trust config.
- **Required Verification**: Unit, API, concurrency, and security regression tests (`P0-04`..`P0-07`) + manual/E2E auth check on VPS/local.
- **Required Graduation Evidence**: Passing pytest/security logs, audit log records, auth workflow evidence.

---

## F02 — Movie Discovery, Search & Filtering (`MUST`)
- **Business Objective**: Browse paginated catalog, search titles, filter (`genre`, `year`, `director`, `cast`, `keyword`), sort, and view bilingual movie details & license attributions.
- **User Roles**: Anonymous guest, Authenticated `user`, `admin`.
- **In-Scope Behavior**: `GET /api/v1/movies`, `GET /api/v1/movies/{id}`, metadata discovery links, EN/VI localization, clean working `seed.py` (`P0-01`) and Option A Alembic bootstrap (`P0-02`).
- **Out-of-Scope Behavior**: Full-text search engine (Elasticsearch), user comments/reviews.
- **Existing Implementation**: [backend/app/routers/movies.py](../../../backend/app/routers/movies.py), [backend/app/services/movie_service.py](../../../backend/app/services/movie_service.py), [backend/app/seed.py](../../../backend/app/seed.py), [frontend/src/pages/HomePage.tsx](../../../frontend/src/pages/HomePage.tsx), [frontend/src/pages/MovieDetailPage.tsx](../../../frontend/src/pages/MovieDetailPage.tsx).
- **Known Defects**: `DEF-01` (`seed.py` `poster_url` `TypeError`), `DEF-02` (Alembic empty-DB bootstrap `1780d0eefc59`).
- **Functional Acceptance Criteria**: See `AC-F02-001`..`AC-F02-004` in FIN-03.
- **Dependencies**: `movies` & `movie_assets` tables, fixed `seed.py` & Option A migration baseline.
- **Required Verification**: `test_movies.py`, `test_seed.py`, Option A fresh-DB test, Vitest page/filter tests, responsive UI verification (`Hoàng`).
- **Required Graduation Evidence**: Automated test logs + UI/responsive/bilingual verification report.

---

## F03 — Movie Administration (`MUST`)
- **Business Objective**: Admin CRUD, license/source attribution, dashboard stats, audit logs, and preserved Human-in-the-Loop TMDB enrichment (`SHOULD` supporting workflow).
- **User Roles**: `admin`.
- **In-Scope Behavior**: `POST/PUT/DELETE /api/v1/movies`, poster/backdrop uploads, `movie_assets`, `admin_dashboard`, `admin_logs`, cache invalidation on mutation, preserved HITL TMDB enrichment + provenance (`d7af693`).
- **Out-of-Scope Behavior**: Automated unreviewed bulk TMDB imports.
- **Existing Implementation**: [backend/app/routers/movies.py](../../../backend/app/routers/movies.py), [backend/app/routers/admin_dashboard.py](../../../backend/app/routers/admin_dashboard.py), [backend/app/routers/admin_logs.py](../../../backend/app/routers/admin_logs.py), [backend/app/routers/movie_assets.py](../../../backend/app/routers/movie_assets.py), [backend/app/routers/admin_metadata_enrichment.py](../../../backend/app/routers/admin_metadata_enrichment.py), [frontend/src/pages/AdminMoviesPage.tsx](../../../frontend/src/pages/AdminMoviesPage.tsx).
- **Known Defects**: 0 FE tests for 5 `Admin*Page.tsx` pages; missing dedicated router tests for `admin_dashboard`/`admin_logs`; duplicate `verify_live_*.py` in `backend/tests/`.
- **Functional Acceptance Criteria**: See `AC-F03-001`..`AC-F03-004` in FIN-03.
- **Dependencies**: F01 admin auth, F07 cache invalidation, `backend/.env` for optional live TMDB.
- **Required Verification**: Backend & frontend admin tests, manual CRUD/audit QA, preserved `TMDB_ENRICHMENT_FIX_VERIFICATION.md`.
- **Required Graduation Evidence**: Passing test suite + admin audit trail screenshots.

---

## F04 — Movie Ratings (`MUST`)
- **Business Objective**: Authenticated 1–5 star rating upsert and history retrieval feeding recommendation signals.
- **User Roles**: Authenticated `user`, `admin`.
- **In-Scope Behavior**: `POST /api/v1/ratings`, `GET /api/v1/ratings/me`, `GET /api/v1/ratings/{movie_id}/me`, `404` check for missing `movie_id` (`P0-08`), `StarRating` UI.
- **Out-of-Scope Behavior**: Half-star ratings, text reviews.
- **Existing Implementation**: [backend/app/routers/ratings.py](../../../backend/app/routers/ratings.py), [backend/app/services/rating_service.py](../../../backend/app/services/rating_service.py), [frontend/src/components/StarRating.tsx](../../../frontend/src/components/StarRating.tsx).
- **Known Defects**: `DEF-07` (`rating_service.py` 38% cov, 0 dedicated backend tests, missing `404` movie existence check).
- **Functional Acceptance Criteria**: See `AC-F04-001`..`AC-F04-003` in FIN-03.
- **Dependencies**: F01 auth, `movies` table.
- **Required Verification**: New `test_ratings.py` + `StarRating.test.tsx`.
- **Required Graduation Evidence**: Passing rating API/UI tests + manual test execution log.

---

## F05 — Favorites (`MUST`)
- **Business Objective**: User favorite toggling, dedicated Favorites view, and guest `localStorage` merge at login.
- **User Roles**: Anonymous guest (`localStorage`), Authenticated `user`, `admin`.
- **In-Scope Behavior**: `GET /favorites/me`, `GET /favorites/me/ids`, `POST /favorites/me/merge`, `POST/DELETE /favorites/{movie_id}`, `404` check (`P0-08`), fixed `movies.json` keys (`P0-03`).
- **Out-of-Scope Behavior**: Custom playlists, public sharing.
- **Existing Implementation**: [backend/app/routers/favorites.py](../../../backend/app/routers/favorites.py), [backend/app/services/favorite_service.py](../../../backend/app/services/favorite_service.py), [frontend/src/pages/FavoritesPage.tsx](../../../frontend/src/pages/FavoritesPage.tsx), [frontend/src/hooks/useFavorites.ts](../../../frontend/src/hooks/useFavorites.ts), [frontend/src/components/FavoriteHeart.test.tsx](../../../frontend/src/components/FavoriteHeart.test.tsx).
- **Known Defects**: `DEF-03` (duplicate `"favorites"` JSON keys in `en/movies.json` & `vi/movies.json`), missing `404` check, missing `FavoritesPage.test.tsx`.
- **Functional Acceptance Criteria**: See `AC-F05-001` in FIN-03.
- **Dependencies**: F01 auth, `movies` table, deduplicated i18n files.
- **Required Verification**: Expanded `test_favorites.py`, i18n parity test, `FavoritesPage.test.tsx`.
- **Required Graduation Evidence**: Passing tests + EN/VI Favorites UI verification.

---

## F06 — Watch History & Continue Watching (`MUST`)
- **Business Objective**: Save/resume playback positions, detect `>= 95%` completion, and feed implicit watch signals.
- **User Roles**: Anonymous guest (merged at login), Authenticated `user`, `admin`.
- **In-Scope Behavior**: `POST/GET /api/v1/watch-progress*`, `GET/POST /api/v1/history*`, `404` validation (`P0-08`), `ContinueWatchingCard` resume UI.
- **Out-of-Scope Behavior**: Multi-event watch telemetry log.
- **Existing Implementation**: [backend/app/routers/watch_progress.py](../../../backend/app/routers/watch_progress.py), [backend/app/routers/history.py](../../../backend/app/routers/history.py), [backend/app/services/history_service.py](../../../backend/app/services/history_service.py), [frontend/src/components/ContinueWatchingCard.tsx](../../../frontend/src/components/ContinueWatchingCard.tsx).
- **Known Defects**: Dual routers; missing `404` movie check; 4 SQLite `ResourceWarning`s in `test_watch_progress.py`.
- **Functional Acceptance Criteria**: See `AC-F06-001`..`AC-F06-003` in FIN-03.
- **Dependencies**: F01 auth, F10 player callbacks.
- **Required Verification**: `test_watch_progress.py` (0 warnings), `continueWatchingService.test.ts`, `ContinueWatchingCard.test.tsx`.
- **Required Graduation Evidence**: Passing tests + real playback resume check.

---

## F07 — TF-IDF & Cosine Personalized Recommendations (`MUST`)
- **Business Objective**: Generate fast, reproducible content-based recommendations (`TF-IDF v1.1 + Cosine Similarity` production default).
- **User Roles**: Authenticated `user`, `admin`.
- **In-Scope Behavior**: Weighted user profile (`5★=5, 4★=3, 3★=1`, favorite `3.0`, watch `1.0–3.0` with time decay); R1 seen-item exclusion; R2 negative-feedback precedence; playable candidate pool filter; vector invariance to `*_vi` fields; sparse/empty history safety. *(MMR & Semantic remain `COULD` research extensions.)*
- **Out-of-Scope Behavior**: New hybrid CF/DL recommender.
- **Existing Implementation**: [backend/app/services/recommendation/engine.py](../../../backend/app/services/recommendation/engine.py), [backend/app/services/recommendation/vectorizer.py](../../../backend/app/services/recommendation/vectorizer.py), [backend/app/services/recommendation/user_profile.py](../../../backend/app/services/recommendation/user_profile.py).
- **Known Defects**: Count-only cache check relies on caller invalidation; 0 real-user evaluation yet.
- **Functional Acceptance Criteria**: See `AC-F07-001`..`AC-F07-005` in FIN-03.
- **Dependencies**: F02, F04, F05, F06.
- **Required Verification**: `test_recommendation_*.py`, offline MovieLens evaluation, FIN-05 15-user study.
- **Required Graduation Evidence**: Passing algorithm tests, MovieLens reports, FIN-05 user-study dataset.

---

## F08 — Cold-Start & Grounded Recommendation Explanations (`MUST`)
- **Business Objective**: Provide deterministic cold-start recommendations (R3) and **grounded user-facing explanations** (`MUST`), supported by Admin Recsys Explainer (`SHOULD`).
- **User Roles**: Authenticated `user`, `admin`.
- **In-Scope Behavior**: R3 deterministic fallback (`release_date DESC NULLS LAST, id ASC`); grounded user-facing explanation showing verified reasons/attribute intersections (`P0-11`, `MUST`); Admin Recsys Explainer fixed to compute true positive-profile overlap (`SHOULD`).
- **Out-of-Scope Behavior**: Inference-time LLM generated text.
- **Existing Implementation**: [backend/app/services/recommendation/explainer.py](../../../backend/app/services/recommendation/explainer.py), [backend/app/services/recommendation/explainer_admin.py](../../../backend/app/services/recommendation/explainer_admin.py), [backend/app/routers/admin_recommendations.py](../../../backend/app/routers/admin_recommendations.py), [frontend/src/utils/recommendationReason.ts](../../../frontend/src/utils/recommendationReason.ts), [frontend/src/pages/RecsysMonitorPage.tsx](../../../frontend/src/pages/RecsysMonitorPage.tsx).
- **Known Defects**: `DEF-11` (`explainer.py` generic profile summary; `explainer_admin.py` L112–123 claims all genres/cast as `"Matched"` without checking user overlap); 0 FE tests for `RecommendationCard` & `RecsysMonitorPage`.
- **Functional Acceptance Criteria**: See `AC-F08-001`..`AC-F08-004` in FIN-03.
- **Dependencies**: F07 engine & user profile.
- **Required Verification**: Grounded explanation unit tests (`P0-11`) + UI/localization verification.
- **Required Graduation Evidence**: Passing grounded explanation tests + 5 controlled user-profile scenarios + demo screenshots.

---

## F09A — Local Video Upload & FFmpeg HLS Processing (`MUST`)
- **Business Objective**: Enable local MP4 source upload and serialized multi-quality FFmpeg HLS transcoding.
- **User Roles**: `admin`.
- **In-Scope Behavior**: `POST /api/v1/movies/{id}/video` validation & local disk persistence (`media/videos/source/`); `POST /process-hls` singleton `asyncio.Queue` + `encoding_worker`; FFprobe inspection; FFmpeg multi-quality HLS output (`media/videos/hls/movie_{id}/master.m3u8` + variant playlists/segments, no upscaling beyond source); 480p fallback; `/status` polling; H2 cancel safety; H1 startup recovery; cache invalidation on `ready`.
- **Out-of-Scope Behavior**: Distributed external transcoding queues.
- **Existing Implementation**: [backend/app/routers/movies.py](../../../backend/app/routers/movies.py), [backend/app/services/hls_service.py](../../../backend/app/services/hls_service.py), [backend/app/services/movie_asset_service.py](../../../backend/app/services/movie_asset_service.py), [frontend/src/components/admin/MovieForm.tsx](../../../frontend/src/components/admin/MovieForm.tsx).
- **Known Defects**: `hls_service.py` 67% cov; **real FFmpeg runtime encode not yet verified** (`P0-10`).
- **Functional Acceptance Criteria**: See `AC-F09A-001`..`AC-F09A-004` in FIN-03 (`>= 2` real local video samples end-to-end).
- **Dependencies**: Local `ffmpeg`/`ffprobe`, `media/` storage, F03 admin auth.
- **Required Verification**: Mocked tests + **>=2 real licensed/public-domain MP4 uploads & FFmpeg HLS encodes**.
- **Required Graduation Evidence**: Real FFmpeg execution logs, version/hardware record, `master.m3u8`/variants, license records.

---

## F09B — Cloudflare R2 Direct Upload & FFmpeg HLS Processing (`MUST` per `DEC-06`)
- **Business Objective**: Support secure direct-to-R2 source video uploads (`UploadSession` + presigned PUT + `HeadObject` verification) and FFmpeg HLS transcoding from private R2 source objects.
- **User Roles**: `admin`.
- **In-Scope Behavior**: `POST /api/v1/admin/movies/{id}/uploads` (size/MIME validation, unguessable `sources/movie_<id>/<session_id>/<rand>.<ext>` key, presigned PUT); direct browser PUT to R2; `POST .../complete` (`HeadObject` size/content-type integrity check, ownership enforcement, idempotent replay, `source_storage="r2"`, `source_object_key`); `resolve_video_source()` isolated download to temp + guaranteed cleanup; FFmpeg HLS generation to local `media/videos/hls/movie_{id}/` (note: **source stored in R2; transcoded HLS delivered locally**); expired/failed cleanup script; zero permanent R2 credentials leaked to clients.
- **Out-of-Scope Behavior**: Serving transcoded HLS `.m3u8`/`.ts` segments directly from R2 CDN unless separately specified and verified.
- **Existing Implementation**: [backend/app/routers/admin_uploads.py](../../../backend/app/routers/admin_uploads.py), [backend/app/routers/admin_movie_source.py](../../../backend/app/routers/admin_movie_source.py), [backend/app/services/upload_session_service.py](../../../backend/app/services/upload_session_service.py), [backend/app/services/r2_storage_service.py](../../../backend/app/services/r2_storage_service.py), [backend/app/services/video_source_resolver.py](../../../backend/app/services/video_source_resolver.py), [backend/app/services/upload_cleanup_service.py](../../../backend/app/services/upload_cleanup_service.py), [frontend/src/components/admin/R2DirectUpload.tsx](../../../frontend/src/components/admin/R2DirectUpload.tsx).
- **Known Defects**: **`P0-12` Verification Gap** — 104+ unit/integration tests pass with mocked `boto3`, **0 live Cloudflare R2 end-to-end tests executed**.
- **Functional Acceptance Criteria**: See `AC-F09B-001`..`AC-F09B-005` in FIN-03 (`>= 2` real live R2 end-to-end video samples).
- **Dependencies**: Live Cloudflare R2 credentials/bucket (`boto3==1.43.118`), bucket CORS for PUT, `upload_sessions` table, FFmpeg.
- **Required Verification**: Mandatory live R2 verification gate (`P0-12` in FIN-04) with `>= 2` real video samples + error/expiration/unauthorized tests.
- **Required Graduation Evidence**: Real R2 upload session logs (redacted), `HeadObject` verification evidence, temp-file cleanup confirmation, HLS output & usage-rights records.

---

## F10 — Multi-Quality HLS Browser Playback (`MUST`)
- **Business Objective**: Adaptive browser playback across HLS quality ladders generated by both `F09A` and `F09B` with manual quality selection, Auto ABR, and watch-progress sync.
- **User Roles**: Anonymous guest, Authenticated `user`, `admin`.
- **In-Scope Behavior**: `HlsPlayer.tsx` loading `master.m3u8`, dynamic Plyr quality menu (`0 = Auto` + encoded heights), level switching without stall/loop, resume seek to `initialTime`, `onTimeUpdate`/`onPause`/`onEnded` progress callbacks.
- **Out-of-Scope Behavior**: Commercial DRM, ad-insertion, multi-audio track switching UI.
- **Existing Implementation**: [frontend/src/components/HlsPlayer.tsx](../../../frontend/src/components/HlsPlayer.tsx), [frontend/src/pages/MovieDetailPage.tsx](../../../frontend/src/pages/MovieDetailPage.tsx).
- **Known Defects**: `DEF-08` (`HlsPlayer.tsx` has **0 unit/integration tests**; live browser playback across `F09A` & `F09B` outputs unverified).
- **Functional Acceptance Criteria**: See `AC-F10-001`..`AC-F10-004` in FIN-03.
- **Dependencies**: F09A/F09B `master.m3u8`, F06 progress persistence, `hls.js` + `plyr`.
- **Required Verification**: New `HlsPlayer.test.tsx` (Vitest) + browser E2E playback check on local & VPS for both F09A and F09B samples.
- **Required Graduation Evidence**: Passing `HlsPlayer.test.tsx` + browser DevTools/network quality-switch & Continue Watching screenshots/logs.
