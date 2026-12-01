# Feature Acceptance Matrix (F01–F10) — MovSug Finalization (FIN-01)

| Field | Value |
|---|---|
| **Audit Date** | 2026-12-01 |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Evidence Legend** | `EXECUTED` (offline tests run in TEC) · `CODE_PRESENT` (inspected in source) · `NOT_VERIFIED` (runtime/E2E not executed here) · `BLOCKED` (external service unavailable in offline audit) |

---

## 1. Summary Table (F01–F10)

| ID | Feature Group | Automated Tests Executed | Backend Cov (Selected Modules) | Runtime Verification Status | Readiness | Key Defects / Gaps |
|---|---|---|---|---|---|---|
| **F01** | Authentication & authorization | BE: 72 (`auth` 20, `pwd_reset` 29, `pwd_val` 11, `profile` 9, `norm` partial) / FE: 11 (`passwordValidator`) | `auth.py` 86%, `auth_service.py` 74%, `security.py` 92%, `admin_users.py` 39%, `mail_service.py` 60% | `EXECUTED` (unit/API tests, mocked SMTP); live UI/SMTP `NOT_VERIFIED` | **PARTIAL** | `user.status == 'suspect'` never enforced on login/JWT; no auth rate limiting; `change-password-confirm` token reusable; `admin_users.py` 39% coverage; no FE auth page tests |
| **F02** | Movie discovery, search & filtering | BE: 44 (`test_movies.py` incl. filters) / FE: 65 (`HomePage` 20, `MovieDetailPage` 26, `movieFilters` 19) | `movies.py` 79%, `movie_service.py` 83% | `EXECUTED` (SQLite/jsdom tests); live Postgres/browser `NOT_VERIFIED` | **STRONG** | `seed.py` broken (`poster_url` TypeError) impacts fresh catalog demo; `MovieCard` & `SkeletonCard` untested directly |
| **F03** | Movie administration | BE: 76+ (`movies` 44, `enrichment` 28+, `assets` 9) / FE: 33 (`MovieForm` 12, `MovieTable` 18, `MetadataEnrichmentPanel` 3) | `admin_dashboard.py` 93%, `admin_logs.py` 91%, `admin_metadata_enrichment.py` 92%, `admin_service.py` 64% | `EXECUTED` (unit/API tests; TMDB enrichment previously verified live in `d7af693`); live UI E2E `NOT_VERIFIED` | **STRONG (with gaps)** | `AdminDashboardPage`, `AdminUsersPage`, `AdminAuditLogsPage`, `AdminSecurityAuditPage`, `AdminMoviesPage` have 0 FE tests; `admin_dashboard`/`admin_logs` lack dedicated router test files |
| **F04** | Movie ratings | BE: 0 dedicated (`ratings` only exercised via rec tests) / FE: 18 (`StarRating.test.tsx`) | `ratings.py` 80%, `rating_service.py` 38% | `PARTIAL` (`EXECUTED` indirectly via rec tests + FE component; router `POST/GET` edge cases `NOT_VERIFIED`) | **PARTIAL** | No `test_ratings.py`; `upsert_rating` does not validate `movie_id` exists (returns 500 FK error on Postgres or orphan row on SQLite); `rating_service.py` only 38% cov |
| **F05** | Favorites | BE: 10 (`test_favorites.py` merge) / FE: 30 (`FavoriteHeart` 18, `guestFavorites` 12) | `favorites.py` 82%, `favorite_service.py` 65% | `EXECUTED` (merge + FE heart); CRUD `POST/DELETE` router endpoints & `FavoritesPage` `NOT_VERIFIED` | **PARTIAL** | Duplicate `"favorites"` keys in `en/movies.json` & `vi/movies.json` overwrite `toggleFavorite` etc.; `FavoritesPage.tsx` has 0 tests; `add_favorite` lacks explicit 404 movie check |
| **F06** | Watch history & continue watching | BE: 15 (`test_watch_progress.py`) / FE: 76 (`continueWatchingService` 48, `ContinueWatchingCard` 28) | `watch_progress.py` 100%, `history.py` 83%, `history_service.py` 84% | `EXECUTED` (API + FE service/card tests); `history.py` legacy router & live playback tracking `NOT_VERIFIED` | **STRONG** | Dual overlapping routers (`/api/v1/history` and `/api/v1/watch-progress`); `save_watch_progress` lacks 404 movie check |
| **F07** | TF-IDF & Cosine personalized recommendations | BE: 43 (`rec_engine` 18, `rec_eval` 16, `rec_fixes` 12, `rec_invariance` 1, `candidate_filter` 7, `mmr` 28, `semantic` 13) | `engine.py` 87%, `vectorizer.py` 94%, `user_profile.py` 96%, `movie_profile.py` 100% | `EXECUTED` (unit + offline MovieLens metrics); real-user evaluation `NOT_VERIFIED` | **STRONG (offline)** | Cache invalidation `_is_cache_valid()` relies on count + manual `invalidate_cache()` calls; **zero real-user experiment**; low absolute MovieLens `NDCG@10=0.00715` |
| **F08** | Cold-start & recommendation explanations | BE: 7+ (`TestColdStart` 4, `TestR3` 2, `TestAdminExplainer` 1) / FE: 0 (`RecommendationCard` & `RecsysMonitorPage` untested) | `explainer.py` 94%, `explainer_admin.py` 71%, `admin_recommendations.py` 59% | `EXECUTED` (backend unit tests); FE rendering & admin monitor page `NOT_VERIFIED` | **PARTIAL** | User-facing `explainer.py` gives generic profile summary ("Based on your ratings"), not item-level overlap; `explainer_admin.py` prints all movie genres as `"Matched genres"` without verifying user overlap; `RecsysMonitorPage` has 0 FE tests |
| **F09** | Video upload & FFmpeg processing | BE: 82 (`admin_uploads` 33, `r2_storage` 20, `movie_source_status` 18, `upload_cleanup` 14, `upload_limits` 8, `upload_source_consistency` 7, `hls_cache` 5, `hls_r2` 14) / FE: 77 (`R2DirectUpload` 26, `r2UploadService` 46, `movieSourceService` 5) | `admin_uploads.py` 100%, `hls_service.py` 67%, `r2_storage_service.py` 91%, `video_source_resolver.py` 90% | `EXECUTED` (mocked boto3/FFmpeg tests); live R2 upload & real FFmpeg encoding `BLOCKED` / `NOT_VERIFIED` | **PARTIAL** | `hls_service.py` 67% cov (126 missed lines); real FFmpeg binary transcoding and live R2 presigned PUT not verified in runtime audit |
| **F10** | Multi-quality HLS playback | BE: 5 (`TestSelectHlsQualities`) / FE: 0 (`HlsPlayer.tsx` has 0 unit tests) | `hls_service.py` (quality tier helper covered) | `CODE_PRESENT` + quality tier unit test only; `HlsPlayer.tsx` & browser HLS playback `NOT_VERIFIED` | **GAP** | **Zero tests for `HlsPlayer.tsx`** (`hls.js` + `Plyr` ABR/quality switching, resume seek, error recovery untested automatically or E2E) |

---

## 2. Detailed Feature Audit (F01–F10)

### F01 — Authentication & Authorization
- **Backend Implementation**: [auth.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/auth.py), [admin_users.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/admin_users.py), [users.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/users.py), [auth_service.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/auth_service.py), [security.py](file:///d:/TLTN/movie-recommendation-system/backend/app/core/security.py), [password_validator.py](file:///d:/TLTN/movie-recommendation-system/backend/app/core/password_validator.py), [mail_service.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/mail_service.py).
- **Frontend Implementation**: `LoginPage.tsx`, `RegisterPage.tsx`, `ForgotPasswordPage.tsx`, `ResetPasswordPage.tsx`, `ProfilePage.tsx`, `ConfirmPasswordChangePage.tsx`, `ProtectedAdminRoute.tsx`, `authService.ts`, `useAuth.ts`, `useAutoRefreshSession.ts`, `passwordValidator.ts`.
- **Database Entities**: `users` (`id`, `email`, `password_hash`, `role`, `status`, `failed_login_attempts`, `last_login_ip`, `last_login_at`, `password_reset_token`, `password_reset_expires`, `avatar_path`).
- **API Endpoints**: `POST /api/v1/auth/{register,login,forgot-password,reset-password,refresh,change-password-request,change-password-confirm}`, `GET /api/v1/auth/me`, `POST /api/v1/users/me/avatar`, `GET/PATCH/POST /api/v1/admin/users/*`.
- **Existing Tests**: `test_auth.py` (20), `test_password_reset_email.py` (29), `test_password_validator.py` (11), `test_user_profile.py` (9), `passwordValidator.test.ts` (11).
- **Missing Tests & Defects**:
  - `user.status == "suspect"` is recorded after 5 failed logins (`MAX_FAILED_ATTEMPTS=5`) in `auth_service.py`, **but neither `authenticate_user` nor `get_current_user` blocks `suspect` users**.
  - **No rate limiting** on `/login`, `/register`, `/forgot-password`, `/reset-password`.
  - **Token reuse**: `/change-password-confirm` validates JWT `purpose == "change_password"` and applies `new_hash`, but has no single-use token invalidation (`jti`/nonce tracking); replayable within 15 min.
  - `admin_users.py` has 39% line coverage (no dedicated test file). No FE tests for Login/Register/Profile/Reset pages.

### F02 — Movie Discovery, Search & Filtering
- **Backend Implementation**: [movies.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/movies.py), [movie_service.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/movie_service.py), [keyword_label_helpers.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/keyword_label_helpers.py).
- **Frontend Implementation**: `HomePage.tsx`, `MovieDetailPage.tsx`, `MovieCard.tsx`, `SkeletonCard.tsx`, `SourceAttribution.tsx`, `movieService.ts`, `useMovies.ts`, `movieFilters.ts`, `localizedMovie.ts`.
- **Database Entities**: `movies`.
- **API Endpoints**: `GET /api/v1/movies` (supports `page`, `limit`, `search`, `genre`, `year`, `director`, `cast`, `keyword`, `exclude`), `GET /api/v1/movies/{movie_id}`.
- **Existing Tests**: `test_movies.py` (44), `HomePage.test.tsx` (20), `MovieDetailPage.test.tsx` (26), `movieFilters.test.ts` (19).
- **Missing Tests & Defects**: `seed.py` fails with `TypeError` (`poster_url` vs `poster_path`); `MovieCard.tsx` and `localizedMovie.ts` have no standalone unit tests.

### F03 — Movie Administration (CRUD, Licensing, TMDB Enrichment, Dashboard, Audit Logs)
- **Backend Implementation**: `movies.py`, `admin_dashboard.py`, `admin_logs.py`, `movie_assets.py`, `admin_metadata_enrichment.py`, `admin_service.py`, `asset_license_service.py`, `license_checker.py`, `metadata_*_service.py`, `tmdb_client.py`.
- **Frontend Implementation**: `AdminDashboardPage.tsx`, `AdminMoviesPage.tsx`, `AdminUsersPage.tsx`, `AdminAuditLogsPage.tsx`, `AdminSecurityAuditPage.tsx`, `MovieForm.tsx`, `MovieTable.tsx`, `MetadataEnrichmentPanel.tsx`, `adminService.ts`, `metadataEnrichmentService.ts`.
- **Database Entities**: `movies`, `movie_assets`, `admin_audit_logs`, `metadata_enrichment_jobs`, `metadata_candidates`, `metadata_review_events`, `metadata_field_provenances`.
- **API Endpoints**: `POST/PUT/DELETE /api/v1/movies/*`, `GET /api/v1/admin/dashboard`, `GET /api/v1/admin/logs`, `GET/POST/DELETE /api/v1/movies/{id}/assets`, `POST/GET /api/v1/admin/enrichment/*`.
- **Existing Tests**: `test_movies.py` (44), `test_movie_assets.py` (9), `test_tmdb_client.py` (44), `test_tmdb_dotenv_loading.py` (24), `test_metadata_*.py` (27), `test_controlled_enrichment_integration.py` (1), `MovieForm.test.tsx` (12), `MovieTable.test.tsx` (18), `MetadataEnrichmentPanel.test.tsx` (3).
- **Missing Tests & Defects**: `admin_dashboard.py`, `admin_logs.py`, `admin_users.py`, and all 5 `Admin*Page.tsx` pages lack unit tests; `metadataEnrichmentService.ts` has no `.test.ts` file; `backend/tests/verify_live_*.py` duplicates `backend/scripts/verify_live_*.py`.

### F04 — Movie Ratings
- **Backend Implementation**: [ratings.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/ratings.py), [rating_service.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/rating_service.py).
- **Frontend Implementation**: `StarRating.tsx`, `ratingService.ts`, `MovieDetailPage.tsx`.
- **Database Entities**: `ratings` (`UNIQUE(user_id, movie_id)`, `CHECK 1..5`).
- **API Endpoints**: `POST /api/v1/ratings`, `GET /api/v1/ratings/me`, `GET /api/v1/ratings/{movie_id}/me`.
- **Existing Tests**: `StarRating.test.tsx` (18); **0 dedicated backend rating tests** (`rating_service.py` coverage = 38%).
- **Missing Tests & Defects**: No `test_ratings.py` verifying HTTP 201 upsert, 1–5 validation boundary, auth required, or invalid `movie_id` (missing 404 movie existence check in `upsert_rating`).

### F05 — Favorites
- **Backend Implementation**: [favorites.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/favorites.py), [favorite_service.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/favorite_service.py).
- **Frontend Implementation**: `FavoritesPage.tsx`, `FavoriteHeart.tsx`, `HeartIcon.tsx`, `favoriteService.ts`, `useFavorites.ts`.
- **Database Entities**: `user_favorites` (`UNIQUE(user_id, movie_id)`).
- **API Endpoints**: `GET /api/v1/favorites/me`, `GET /api/v1/favorites/me/ids`, `POST /api/v1/favorites/me/merge`, `POST/DELETE /api/v1/favorites/{movie_id}`.
- **Existing Tests**: `test_favorites.py` (10 — guest merge only), `FavoriteHeart.test.tsx` (18), `guestFavorites.test.ts` (12).
- **Missing Tests & Defects**: Duplicate `"favorites"` key (3 occurrences) in both `frontend/src/i18n/locales/en/movies.json` and `vi/movies.json` silently clobbers nested keys; `FavoritesPage.tsx` and `GET/POST/DELETE /favorites/*` lack dedicated tests.

### F06 — Watch History & Continue Watching
- **Backend Implementation**: [history.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/history.py), [watch_progress.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/watch_progress.py), [history_service.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/history_service.py).
- **Frontend Implementation**: `ContinueWatchingCard.tsx`, `continueWatchingService.ts`, `MovieDetailPage.tsx`, `HomePage.tsx`.
- **Database Entities**: `watch_history` (`UNIQUE(user_id, movie_id)`).
- **API Endpoints**: `POST /api/v1/watch-progress`, `GET /api/v1/watch-progress/{movie_id}`, `GET /api/v1/history/me`, `GET/POST /api/v1/history/{movie_id}`.
- **Existing Tests**: `test_watch_progress.py` (15), `continueWatchingService.test.ts` (48), `ContinueWatchingCard.test.tsx` (28).
- **Missing Tests & Defects**: Dual API surface (`history` + `watch-progress`) mutating the same `watch_history` table; `test_watch_progress.py` triggers 4 SQLite `ResourceWarning`s during test run; `save_watch_progress` lacks explicit 404 check when `movie_id` doesn't exist.

### F07 — TF-IDF & Cosine Personalized Recommendations
- **Backend Implementation**: `engine.py`, `vectorizer.py`, `user_profile.py`, `movie_profile.py`, `text_builder.py`, `semantic_engine.py`, `embeddings.py`, `embedding_cache.py`, `recommendations.py`.
- **Frontend Implementation**: `HomePage.tsx`, `MovieDetailPage.tsx`, `RecommendationCard.tsx`, `recommendationService.ts`.
- **Database Entities**: Reads `movies`, `ratings`, `user_favorites`, `watch_history`.
- **API Endpoints**: `GET /api/v1/recommendations/me?top_n=...`.
- **Existing Tests**: `test_recommendation_engine.py` (18), `test_recommendation_fixes.py` (12), `test_recommendation_invariance.py` (1), `test_candidate_filter.py` (7), `test_mmr.py` (28), `test_semantic_recommendations.py` (13), `test_recommendation_evaluation.py` (16).
- **Missing Tests & Defects**: `_is_cache_valid()` checks only `movie_count` and `filter_flag` (relies on all writers calling `invalidate_cache()`); no real-user experiment; optional semantic models (`semantic_en` / `semantic_multi`) underperformed TF-IDF v1.1 on MovieLens (`NDCG@10`: `0.00493` / `0.00292` vs `0.00715`).

### F08 — Cold-Start & Recommendation Explanations
- **Backend Implementation**: `_cold_start_fallback()` in [engine.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/recommendation/engine.py#L253-L284), [explainer.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/recommendation/explainer.py), [explainer_admin.py](file:///d:/TLTN/movie-recommendation-system/backend/app/services/recommendation/explainer_admin.py), [admin_recommendations.py](file:///d:/TLTN/movie-recommendation-system/backend/app/routers/admin_recommendations.py).
- **Frontend Implementation**: `RecsysMonitorPage.tsx`, `RecommendationCard.tsx`, `recommendationReason.ts`, `recsysService.ts`.
- **API Endpoints**: `GET /api/v1/recommendations/me` (cold start path), `GET /api/v1/admin/recommendations/explain/{user_id}`.
- **Existing Tests**: `TestColdStart` (4), `TestR3DeterministicColdStart` (2), `TestAdminExplainerSynchronization` (1).
- **Missing Tests & Defects**: User-facing `explainer.py` returns generic interaction summary rather than item-level matched genres/keywords/title; `explainer_admin.py` lines 112–123 emit *all* candidate movie genres/cast without computing actual intersection with the user's positive history; 0 frontend tests for `RecommendationCard.tsx`, `recommendationReason.ts`, and `RecsysMonitorPage.tsx`; `admin_recommendations.py` coverage is 59%.

### F09 — Video Upload & FFmpeg Processing
- **Backend Implementation**: `movies.py`, `admin_uploads.py`, `admin_movie_source.py`, `hls_service.py`, `upload_session_service.py`, `upload_cleanup_service.py`, `r2_storage_service.py`, `video_source_resolver.py`, `movie_source_service.py`, `file_storage_service.py`.
- **Frontend Implementation**: `MovieForm.tsx`, `R2DirectUpload.tsx`, `r2UploadService.ts`, `movieSourceService.ts`.
- **Database Entities**: `movies`, `upload_sessions`.
- **API Endpoints**: `POST /api/v1/movies/{id}/video`, `POST /api/v1/movies/{id}/process-hls`, `GET /api/v1/movies/{id}/status`, `POST /api/v1/movies/{id}/cancel-encode`, `GET /api/v1/admin/movies/{id}/source`, `POST /api/v1/admin/movies/{id}/uploads`, `POST /api/v1/admin/movies/{id}/uploads/{session_id}/complete`.
- **Existing Tests**: `test_admin_uploads.py` (33), `test_r2_storage_service.py` (20), `test_movie_source_status.py` (18), `test_upload_cleanup.py` (14), `test_upload_limits.py` (8), `test_upload_source_consistency.py` (7), `test_hls_cache_invalidation.py` (5), `test_hls_r2_integration.py` (14), `R2DirectUpload.test.tsx` (26), `r2UploadService.test.ts` (46), `movieSourceService.test.ts` (5), `MovieForm.test.tsx` (12).
- **Missing Tests & Defects**: `hls_service.py` line coverage is 67% (126 missed statements including `_spawn_ffmpeg` stderr parsing and single-quality fallback branches); live Cloudflare R2 uploads and real FFmpeg subprocess transcoding are `NOT_VERIFIED` at runtime; in-memory `encode_queue` loses queued jobs on restart (mitigated by `recover_stuck_encodes()` resetting to `failed`).

### F10 — Multi-Quality HLS Playback
- **Backend Implementation**: `hls_service.py` (`select_hls_qualities`, `_build_multi_quality_cmd`, static `/media` mount in `main.py`).
- **Frontend Implementation**: [HlsPlayer.tsx](file:///d:/TLTN/movie-recommendation-system/frontend/src/components/HlsPlayer.tsx), `MovieDetailPage.tsx`.
- **Database Entities**: `movies` (`hls_playlist_path`, `available_qualities`).
- **API Endpoints**: Static `/media/videos/hls/movie_{id}/master.m3u8` + segment `.ts` files, `GET /api/v1/movies/{id}/status`.
- **Existing Tests**: `TestSelectHlsQualities` (5 backend unit tests in `test_movies.py`).
- **Missing Tests & Defects**: **Zero unit or integration tests for `HlsPlayer.tsx`** (`hls.js` + `Plyr` manifest parsing, quality selection, Auto ABR, error recovery, resume seek). Browser playback across multi-quality playlists is `NOT_VERIFIED`.
