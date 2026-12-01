# Feature Scope Matrix (F01–F10) — MovSug Finalization (FIN-02)

| Field | Value |
|---|---|
| **Document Status** | `READY_FOR_OWNER_REVIEW` |
| **Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **MoSCoW Scope** | F01–F10 are all **MUST HAVE** core features for graduation completion |

---

## F01 — Authentication & Authorization (`MUST`)
- **Business Objective**: Provide secure account registration, JWT authentication, role-based access (`user` vs `admin`), self-service password recovery/change, and basic profile management.
- **User Roles**: Anonymous guest (register/login/forgot/reset), Authenticated `user` (`/me`, `/refresh`, `/change-password-*`, avatar), `admin` (user list, security audit, role change, force password reset).
- **In-Scope Behavior**: Register with complexity check; bcrypt hashing; JWT access token (`HS256`) + sliding refresh hook; forgot/reset password via email (SMTP or console fallback); email-confirmed password change; admin role update (last-admin protection) & security audit table; enforce `suspect` account policy (`P0-04`), JWT purpose separation (`P0-05`), single-use confirmation (`P0-06`), and auth rate limiting (`P0-07`).
- **Out-of-Scope Behavior**: OAuth2/SSO (Google/GitHub login), 2FA/MFA, enterprise RBAC, distributed Redis token revocation cluster.
- **Existing Implementation**: [backend/app/routers/auth.py](../../../backend/app/routers/auth.py), [backend/app/routers/admin_users.py](../../../backend/app/routers/admin_users.py), [backend/app/routers/users.py](../../../backend/app/routers/users.py), [backend/app/services/auth_service.py](../../../backend/app/services/auth_service.py), [backend/app/core/security.py](../../../backend/app/core/security.py), [frontend/src/pages/LoginPage.tsx](../../../frontend/src/pages/LoginPage.tsx), [frontend/src/pages/AdminUsersPage.tsx](../../../frontend/src/pages/AdminUsersPage.tsx), [frontend/src/components/ProtectedAdminRoute.tsx](../../../frontend/src/components/ProtectedAdminRoute.tsx).
- **Known Defects**: `SEC-01` (`suspect` status never enforced), `SEC-02` (no rate limiting), `SEC-03` (`change_password` JWT reusable & accepted by `get_current_user`), `admin_users.py` 39% test coverage, `mail_service.py` pathless `load_dotenv()`.
- **Functional Acceptance Criteria**: Invalid credentials increment `failed_login_attempts` and trigger enforced `suspect` lockout policy at 5 failures; protected routes return 401 without valid session JWT and 403 for non-admin on admin routes; `change_password` token cannot access general API endpoints and fails on replay; admin cannot demote last admin.
- **Dependencies**: Database (`users`), `SECRET_KEY` env var, SMTP config (or safe console fallback).
- **Required Verification**: Backend pytest (`test_auth.py` + new `test_admin_users.py` + security regression tests for `P0-04..07`), frontend auth UI smoke/E2E verification.
- **Required Graduation Evidence**: Passing test artifacts, security audit matrix, API walkthrough screenshots/logs.

---

## F02 — Movie Discovery, Search & Filtering (`MUST`)
- **Business Objective**: Enable users to browse the catalog, search titles, filter by genre/year/director/cast/keyword, sort results, and view bilingual movie details & license attributions.
- **User Roles**: Anonymous guest, Authenticated `user`, `admin`.
- **In-Scope Behavior**: Paginated `GET /api/v1/movies` with `search`, `genre`, `year`, `director`, `cast`, `keyword`, `exclude`; detail endpoint `GET /api/v1/movies/{movie_id}`; metadata discovery links on `MovieDetailPage`; EN/VI display switching via `localizedMovie.ts`; clean working database seed (`seed.py` fixed via `P0-01`).
- **Out-of-Scope Behavior**: Elasticsearch/full-text typo tolerance, multi-region CDN catalog replication, user reviews/comments.
- **Existing Implementation**: [backend/app/routers/movies.py](../../../backend/app/routers/movies.py), [backend/app/services/movie_service.py](../../../backend/app/services/movie_service.py), [backend/app/seed.py](../../../backend/app/seed.py), [frontend/src/pages/HomePage.tsx](../../../frontend/src/pages/HomePage.tsx), [frontend/src/pages/MovieDetailPage.tsx](../../../frontend/src/pages/MovieDetailPage.tsx), [frontend/src/utils/movieFilters.ts](../../../frontend/src/utils/movieFilters.ts).
- **Known Defects**: `DEF-01` (`seed.py` crashes with `TypeError` due to `poster_url`/`backdrop_url`); `DEF-02` (Alembic `1780d0eefc59` cannot initialize blank DB).
- **Functional Acceptance Criteria**: Fresh DB bootstraps and seeds cleanly; search/filter/sort queries return accurate paginated subsets; clicking director/cast/keyword triggers in-place metadata discovery excluding the current movie; source/license attribution renders properly.
- **Dependencies**: Database (`movies`, `movie_assets`), fixed `seed.py` & DB init.
- **Required Verification**: `test_movies.py`, `HomePage.test.tsx`, `MovieDetailPage.test.tsx`, `movieFilters.test.ts`, plus new `test_seed.py` and blank-DB migration check.
- **Required Graduation Evidence**: Passing test suite + verified seeded demo screenshots in EN/VI and Light/Dark modes.

---

## F03 — Movie Administration (`MUST`)
- **Business Objective**: Provide administrators with catalog CRUD, media/source metadata management, license tracking, system dashboard metrics, audit logging, and human-in-the-loop TMDB enrichment.
- **User Roles**: `admin` only (enforced by `get_current_admin_user` + `ProtectedAdminRoute`).
- **In-Scope Behavior**: Create/update/delete movies; upload poster/backdrop; manage movie assets & rights; view admin dashboard & audit logs; run optional human-in-the-loop TMDB metadata enrichment (staging -> review -> explicit approve -> apply with provenance & `metadata_version` increment).
- **Out-of-Scope Behavior**: Automated unreviewed bulk TMDB overwriting, multi-approver editorial workflow.
- **Existing Implementation**: [backend/app/routers/movies.py](../../../backend/app/routers/movies.py), [backend/app/routers/admin_dashboard.py](../../../backend/app/routers/admin_dashboard.py), [backend/app/routers/admin_logs.py](../../../backend/app/routers/admin_logs.py), [backend/app/routers/movie_assets.py](../../../backend/app/routers/movie_assets.py), [backend/app/routers/admin_metadata_enrichment.py](../../../backend/app/routers/admin_metadata_enrichment.py), [frontend/src/pages/AdminMoviesPage.tsx](../../../frontend/src/pages/AdminMoviesPage.tsx), [frontend/src/components/admin/MetadataEnrichmentPanel.tsx](../../../frontend/src/components/admin/MetadataEnrichmentPanel.tsx).
- **Known Defects**: `Admin*Page.tsx` pages have 0 FE unit tests; `admin_dashboard.py` & `admin_logs.py` lack dedicated router test files; duplicate `verify_live_*.py` in `backend/tests/`.
- **Functional Acceptance Criteria**: Non-admins receive 403 on all admin endpoints; CRUD updates write to `admin_audit_logs` and invalidate recommendation cache; TMDB enrichment never writes directly to `movies` before explicit admin approval.
- **Dependencies**: F01 admin auth, F07 cache invalidation, `backend/.env` for optional live TMDB.
- **Required Verification**: Backend & frontend admin component tests + new router tests for `admin_dashboard`/`admin_logs` + clean removal of duplicate scripts in `backend/tests/`.
- **Required Graduation Evidence**: Admin CRUD + audit log walkthrough + existing TMDB verification report (`TMDB_ENRICHMENT_FIX_VERIFICATION.md`).

---

## F04 — Movie Ratings (`MUST`)
- **Business Objective**: Allow authenticated users to rate movies from 1 to 5 stars to feed explicit preference signals into the recommendation engine.
- **User Roles**: Authenticated `user` / `admin`.
- **In-Scope Behavior**: `POST /api/v1/ratings` (upsert 1–5), `GET /api/v1/ratings/me`, `GET /api/v1/ratings/{movie_id}/me`; validate `movie_id` exists (`P0-08`); update UI `StarRating`.
- **Out-of-Scope Behavior**: Half-star ratings, public aggregate user reviews, rating moderation.
- **Existing Implementation**: [backend/app/routers/ratings.py](../../../backend/app/routers/ratings.py), [backend/app/services/rating_service.py](../../../backend/app/services/rating_service.py), [frontend/src/components/StarRating.tsx](../../../frontend/src/components/StarRating.tsx).
- **Known Defects**: `DEF-07` (`rating_service.py` 38% coverage, 0 dedicated backend rating tests; missing 404 movie existence check in `upsert_rating` causing FK 500 on Postgres for invalid `movie_id`).
- **Functional Acceptance Criteria**: Unauthenticated requests return 401; values `<1` or `>5` return 422; non-existent `movie_id` returns 404; re-rating updates existing row without duplicate (`UNIQUE(user_id, movie_id)`).
- **Dependencies**: F01 auth, `movies` table.
- **Required Verification**: New `backend/tests/test_ratings.py` + existing `StarRating.test.tsx`.
- **Required Graduation Evidence**: Passing rating API & UI test results.

---

## F05 — Favorites (`MUST`)
- **Business Objective**: Allow users (and guests via `localStorage` with login merge) to bookmark favorite movies.
- **User Roles**: Anonymous guest (local storage), Authenticated `user` / `admin`.
- **In-Scope Behavior**: `GET /api/v1/favorites/me`, `GET /api/v1/favorites/me/ids`, `POST /api/v1/favorites/me/merge`, `POST/DELETE /api/v1/favorites/{movie_id}`; validate `movie_id` exists on `add_favorite` (`P0-08`); fix duplicate `"favorites"` JSON keys (`P0-03`); render `FavoritesPage` & `FavoriteHeart`.
- **Out-of-Scope Behavior**: Custom user playlists/collections, public shareable lists.
- **Existing Implementation**: [backend/app/routers/favorites.py](../../../backend/app/routers/favorites.py), [backend/app/services/favorite_service.py](../../../backend/app/services/favorite_service.py), [frontend/src/pages/FavoritesPage.tsx](../../../frontend/src/pages/FavoritesPage.tsx), [frontend/src/components/FavoriteHeart.tsx](../../../frontend/src/components/FavoriteHeart.tsx), [frontend/src/i18n/locales/en/movies.json](../../../frontend/src/i18n/locales/en/movies.json).
- **Known Defects**: `DEF-03` (duplicate `"favorites"` keys 3x in `en/movies.json` & `vi/movies.json` dropping `empty`, `guestSync`, `noFavorites`); missing 404 check on `add_favorite`; no `FavoritesPage.test.tsx` or `POST/DELETE /favorites/{id}` router tests.
- **Functional Acceptance Criteria**: All i18n keys under `favorites` resolve without missing-key fallback; guest favorites persist locally and merge idempotently upon login; `POST /favorites/{missing_id}` returns 404.
- **Dependencies**: F01 auth, `movies` table, fixed i18n locale JSONs.
- **Required Verification**: Expand `test_favorites.py`, add i18n duplicate-key test, add `FavoritesPage.test.tsx`.
- **Required Graduation Evidence**: Passing tests + EN/VI Favorites UI verification.

---

## F06 — Watch History & Continue Watching (`MUST`)
- **Business Objective**: Track playback position and completion so users can resume watching seamlessly and provide implicit viewing signals to recommendations.
- **User Roles**: Anonymous guest (local storage merged at login via `guest_history`), Authenticated `user` / `admin`.
- **In-Scope Behavior**: `POST /api/v1/watch-progress`, `GET /api/v1/watch-progress/{movie_id}`, `GET /api/v1/history/me`, `GET/POST /api/v1/history/{movie_id}`; mark `is_completed = True` at `>= 95%`; resume from `0` once completed; validate `movie_id` exists (`P0-08`).
- **Out-of-Scope Behavior**: Multi-event granular watch telemetry stream (one row per `(user, movie)` last-state is retained).
- **Existing Implementation**: [backend/app/routers/watch_progress.py](../../../backend/app/routers/watch_progress.py), [backend/app/routers/history.py](../../../backend/app/routers/history.py), [backend/app/services/history_service.py](../../../backend/app/services/history_service.py), [frontend/src/components/ContinueWatchingCard.tsx](../../../frontend/src/components/ContinueWatchingCard.tsx).
- **Known Defects**: Dual routers (`history` + `watch-progress`) sharing `watch_history`; missing 404 check in `save_watch_progress`; 4 SQLite `ResourceWarning`s in `test_watch_progress.py`.
- **Functional Acceptance Criteria**: Progress saves deterministically, resumes unfinished movies at saved timestamp, resets finished (`>= 95%`) movies to start, returns 404 on invalid movie ID, and cleans up test DB connections with 0 warnings.
- **Dependencies**: F01 auth, F10 player callbacks (`onTimeUpdate`, `onPause`, `onEnded`).
- **Required Verification**: `test_watch_progress.py` (warnings fixed), `continueWatchingService.test.ts`, `ContinueWatchingCard.test.tsx`.
- **Required Graduation Evidence**: Passing tests + local resume playback check.

---

## F07 — TF-IDF & Cosine Personalized Recommendations (`MUST`)
- **Business Objective**: Deliver fast, reproducible, content-based personalized movie recommendations from explicit and implicit user interactions.
- **User Roles**: Authenticated `user` / `admin` (`GET /api/v1/recommendations/me`).
- **In-Scope Behavior**: Fit `TfidfVectorizer` on candidate movie pool (`title×2, keywords×2, overview, genres, cast, director`, English-only invariant to `*_vi`); build weighted user preference vector (ratings `5★=5, 4★=3, 3★=1`, favorite `3.0`, watch `1.0–3.0` with time decay); **R1** exclude favorited/rated/substantially watched (`>=80%`); **R2** suppress positive weights on `1–2★` disliked films; rank by cosine similarity; invalidate cache on catalog/metadata/HLS mutations.
- **Out-of-Scope Behavior**: New collaborative filtering / matrix factorization / deep neural hybrid engine; mandatory Semantic Embeddings or MMR in default production path (both remain `COULD` optional flags).
- **Existing Implementation**: [backend/app/services/recommendation/engine.py](../../../backend/app/services/recommendation/engine.py), [backend/app/services/recommendation/vectorizer.py](../../../backend/app/services/recommendation/vectorizer.py), [backend/app/services/recommendation/user_profile.py](../../../backend/app/services/recommendation/user_profile.py), [backend/app/services/recommendation/movie_profile.py](../../../backend/app/services/recommendation/movie_profile.py).
- **Known Defects**: Cache validity check relies on `movie_count` + `filter_flag` plus explicit `invalidate_cache()` calls; zero real-user evaluation yet.
- **Functional Acceptance Criteria**: R1 excludes seen/rated/≥80%-watched items; R2 prevents 1–2★ favorites/watches from steering profile; Vietnamese display edits never alter TF-IDF vectors; candidate filter respects `RECOMMEND_ONLY_UPLOADED_MOVIES`.
- **Dependencies**: F02 catalog, F04 ratings, F05 favorites, F06 watch progress.
- **Required Verification**: `test_recommendation_*.py`, `test_candidate_filter.py`, offline MovieLens evaluation artifacts, and FIN-05 user study.
- **Required Graduation Evidence**: Verified test runs, MovieLens ablation reports, and real-user study metrics.

---

## F08 — Cold-Start & Grounded Recommendation Explanations (`MUST`)
- **Business Objective**: Provide deterministic recommendations for cold-start users and accurate, verifiable explanations for both end-users and thesis/admin inspection.
- **User Roles**: Authenticated `user` (cold-start & `/recommendations/me` reason), `admin` (`/admin/recommendations/explain/{user_id}` & `RecsysMonitorPage`).
- **In-Scope Behavior**: **R3** deterministic cold-start fallback (`release_date DESC NULLS LAST, id ASC`) with accurate reason label; grounded user-facing & admin explanations showing **true intersecting** genres/director/cast/keywords and top contributing profile interactions (`P0-11`).
- **Out-of-Scope Behavior**: LLM-generated natural-language rationales at inference time.
- **Existing Implementation**: [backend/app/services/recommendation/explainer.py](../../../backend/app/services/recommendation/explainer.py), [backend/app/services/recommendation/explainer_admin.py](../../../backend/app/services/recommendation/explainer_admin.py), [backend/app/routers/admin_recommendations.py](../../../backend/app/routers/admin_recommendations.py), [frontend/src/pages/RecsysMonitorPage.tsx](../../../frontend/src/pages/RecsysMonitorPage.tsx), [frontend/src/utils/recommendationReason.ts](../../../frontend/src/utils/recommendationReason.ts).
- **Known Defects**: `DEF-11` (`explainer.py` is generic user-level only; `explainer_admin.py` L112–123 claims all candidate movie genres/cast are `"Matched"` without checking overlap with user's liked history); `admin_recommendations.py` 59% cov; 0 FE tests for `RecommendationCard` & `RecsysMonitorPage`.
- **Functional Acceptance Criteria**: Cold-start returns deterministic order across SQLite/Postgres; explanation factors only claim a matched genre/director/cast/keyword when it actually intersects the user's positive preference profile; frontend safely displays/localizes reasons.
- **Dependencies**: F07 engine & user profile.
- **Required Verification**: Grounded explanation unit tests (`P0-11`), `RecsysMonitorPage`/`RecommendationCard` UI check.
- **Required Graduation Evidence**: Passing tests + admin explainer demo screenshots for defense.

---

## F09 — Local Video Upload & FFmpeg Processing (`MUST`)
- **Business Objective**: Allow admins to upload MP4 source videos locally and encode them reliably into multi-quality HLS streams without exhausting server CPU.
- **User Roles**: `admin`.
- **In-Scope Behavior**: Local upload (`POST /api/v1/movies/{id}/video`), serialized singleton `asyncio.Queue` + `encoding_worker`, multi-quality FFmpeg transcoding (`select_hls_qualities`) with 480p fallback, progress polling (`/status`), safe cancellation (`cancel-encode`, H2 fix), startup stuck-job recovery (`recover_stuck_encodes`, H1 fix), cache invalidation on `ready`. *(Existing R2 direct-upload code stays intact as `COULD` optional extension.)*
- **Out-of-Scope Behavior**: Distributed transcoding workers (Celery/AWS MediaConvert), mandatory live Cloudflare R2 runtime in graduation demo.
- **Existing Implementation**: [backend/app/routers/movies.py](../../../backend/app/routers/movies.py), [backend/app/services/hls_service.py](../../../backend/app/services/hls_service.py), [backend/app/services/movie_asset_service.py](../../../backend/app/services/movie_asset_service.py), [frontend/src/components/admin/MovieForm.tsx](../../../frontend/src/components/admin/MovieForm.tsx).
- **Known Defects**: `hls_service.py` 67% cov; **real FFmpeg binary transcoding not verified in runtime audit** (`P0-10`).
- **Functional Acceptance Criteria**: Admin uploads real MP4 locally, triggers `process-hls` (HTTP 202), polls `/status` to `ready`, generates verified `master.m3u8` + multiple resolution variants matching source dimensions, and handles cancel/restart safely.
- **Dependencies**: Local `ffmpeg` and `ffprobe` binaries, disk `media/` directory, F03 admin auth.
- **Required Verification**: Existing mocked unit tests + **real local FFmpeg encode integration check (`P0-10`)** using a small public-domain sample video.
- **Required Graduation Evidence**: Execution log + generated `master.m3u8` / variant playlists + status progression screenshots.

---

## F10 — Multi-Quality HLS Browser Playback (`MUST`)
- **Business Objective**: Play adaptive multi-quality HLS streams smoothly in the browser with manual quality switching, Auto ABR, and progress tracking.
- **User Roles**: Anonymous guest, Authenticated `user` / `admin`.
- **In-Scope Behavior**: `HlsPlayer.tsx` loading `/media/videos/hls/movie_{id}/master.m3u8`, parsing `MANIFEST_PARSED` heights into Plyr quality selector (`0 = Auto` + encoded resolutions), switching levels without infinite loop or stall, seeking to `initialTime` for resume, emitting `onTimeUpdate`/`onPause`/`onEnded`.
- **Out-of-Scope Behavior**: DRM, picture-in-picture analytics pipeline, subtitle WebVTT editor, native mobile SDK player.
- **Existing Implementation**: [frontend/src/components/HlsPlayer.tsx](../../../frontend/src/components/HlsPlayer.tsx), [frontend/src/pages/MovieDetailPage.tsx](../../../frontend/src/pages/MovieDetailPage.tsx).
- **Known Defects**: `DEF-08` (**0 frontend unit tests for `HlsPlayer.tsx`**; live browser multi-quality HLS playback is `NOT_VERIFIED`).
- **Functional Acceptance Criteria**: `HlsPlayer.tsx` renders player, populates quality options from manifest, handles unmount cleanup without zombie Plyr instances, and plays real FFmpeg-encoded `master.m3u8` in a browser with working quality switch and resume seek (`P0-10`).
- **Dependencies**: F09 generated HLS playlist, F06 resume callbacks, `hls.js` + `plyr`.
- **Required Verification**: New `HlsPlayer.test.tsx` (Vitest) + real browser verification against local backend serving `master.m3u8`.
- **Required Graduation Evidence**: Passing `HlsPlayer.test.tsx` + browser playback & quality-switch verification screenshots/logs.
