# Product Acceptance Criteria (`F01`–`F10` & `INFRA-CD`) — FIN-03

- **Document ID**: `FIN03-DOC-06`
- **Scope Baseline**: [`FEATURE_SCOPE_MATRIX.md`](../FIN-02/FEATURE_SCOPE_MATRIX.md) (`FIN-02 v1.1 OWNER_APPROVED`)
- **Machine-Readable Companion**: [`acceptance_criteria.csv`](./acceptance_criteria.csv)
- **Total Acceptance Criteria**: **22 Criteria** (`20 MUST`, `1 SHOULD`, `1 COULD`) across all committed features (`F01`–`F08`, `F09A`, `F09B`, `F10`, `INFRA-CD`, `SUP-ADMIN-EXPLAIN`, `REC-EXT-*`)
- **8 Required Verification Dimensions Covered**: Functional, Negative/Error, Edge/Boundary, Security, EN/VI Localization, Performance, Reliability/Recovery, UX/Usability

---

## 1. Mandatory Schema (13 Fields per Criterion)

Every row in `acceptance_criteria.csv` and Section 2 specifies:
1. `ac_id` | 2. `feature_id` | 3. `priority` (`MUST` / `SHOULD`) | 4. `actor` | 5. `precondition` | 6. `given_when_then` | 7. `negative_or_edge_case` | 8. `api_or_ui_surface` | 9. `verification_method` | 10. `automated_test_target` | 11. `manual_check_required` | 12. `acceptance_status` | 13. `evidence_artifact`

---

## 2. Detailed Acceptance Criteria Specification

### F01 — Authentication, Authorization & Account Security (`DEC-05`, `P0-04`..`P0-07`)

- **`AC-F01-001` [MUST | Functional | Guest→User]**:
  - *Precondition*: Unauthenticated guest with valid email/password payload; DB seeded & migrated (`P0-02`).
  - *Given/When/Then*: **Given** a guest submits registration or login credentials, **When** `POST /api/v1/auth/register` or `/login` runs, **Then** the user receives a valid JWT `access` token (`purpose=access`) and authenticated profile state.
  - *Negative/Edge Case*: Duplicate email returns `409`; invalid password format fails Pydantic `422`.
  - *Surface*: `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `LoginPage.tsx`
  - *Verification*: Pytest + Vitest + Manual | *Automated*: `backend/tests/test_auth.py`; `frontend/src/pages/__tests__/LoginPage.test.tsx` | *Manual*: `YES` | *Status*: `READY_AT_BASELINE_WITH_SEC_FIXES` | *Evidence*: `tec` logs + FIN-04 auth audit

- **`AC-F01-002` [MUST | Security | User/Attacker | `P0-04`]**:
  - *Precondition*: Account triggers `5` failed login attempts or is marked `suspect=True`.
  - *Given/When/Then*: **Given** a `suspect` account attempts login, token refresh, or protected route access with a previously issued token, **When** auth middleware or `/auth/login`/`/auth/refresh` evaluates the user, **Then** access is blocked (`403`/`423`) with non-enumerating error handling and audit log entry until verified password reset or admin unlock.
  - *Negative/Edge Case*: Concurrent login failures must not bypass lockout race; non-existent emails must not leak account existence via response differential.
  - *Surface*: `backend/app/services/auth_service.py`, `backend/app/routers/auth.py`
  - *Verification*: Pytest security + concurrency suite | *Automated*: `backend/tests/test_auth.py` (`P0-04` expansion) | *Manual*: `YES` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: FIN-04 security test report

- **`AC-F01-003` [MUST | Security | User/Attacker | `P0-05`, `P0-06`]**:
  - *Precondition*: User requests password change / reset confirmation token (`purpose=change_password`).
  - *Given/When/Then*: **Given** a `change_password` JWT is presented to `get_current_user` or replayed after confirmation, **When** protected endpoints or `POST /auth/confirm-password-change` process it, **Then** non-access JWTs fail `401` on `get_current_user`, atomic SQL conditional UPDATE allows **only one** confirmation under concurrency, and pre-change active sessions invalidate cleanly.
  - *Negative/Edge Case*: Two parallel confirmation requests with the same valid `jti`/nonce: strictly 1 returns `200`, 1 returns `400/401/409` on both SQLite and PostgreSQL.
  - *Surface*: `backend/app/core/security.py`, `backend/app/routers/auth.py`
  - *Verification*: Pytest sequential + concurrent replay tests | *Automated*: `backend/tests/test_auth.py` (`P0-05`, `P0-06`) | *Manual*: `NO` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: Concurrency pytest output

- **`AC-F01-004` [MUST | Security / Reliability | Attacker | `P0-07`]**:
  - *Precondition*: Sliding-window rate limiter configured with explicit trusted-proxy header rules.
  - *Given/When/Then*: **Given** rapid repeated requests to `/auth/login`, `/auth/forgot-password`, or recovery endpoints exceed threshold, **When** the threshold is crossed, **Then** API returns `429 Too Many Requests` and rejects spoofed `X-Forwarded-For` headers from untrusted clients.
  - *Negative/Edge Case*: TestClient IP isolation across tests via reset fixture; untrusted proxy cannot evade IP bucket.
  - *Surface*: `backend/app/routers/auth.py`
  - *Verification*: Pytest burst + header spoof tests | *Automated*: `backend/tests/test_auth.py` (`P0-07`) | *Manual*: `YES` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: Rate-limit verification output

### F02 — Movie Discovery, Search & Bilingual Catalog (`P0-01`, `P0-02`)

- **`AC-F02-001` [MUST | Functional / Reliability | System/Admin | `P0-01`, `P0-02`]**:
  - *Precondition*: Fresh empty PostgreSQL or SQLite DB without prior tables.
  - *Given/When/Then*: **Given** clean DB initialization runs via Option A script + `alembic upgrade head` + `python -m app.seed`, **When** commands complete, **Then** all historical tables create cleanly, migrations apply with zero errors, and `seed.py` seeds movies idempotently using `poster_path`/`backdrop_path`.
  - *Negative/Edge Case*: Partial/corrupted DB without matching schema is **rejected loudly** rather than silently `create_all() + stamp head`.
  - *Surface*: `backend/scripts/init_db.py`, `backend/alembic/env.py`, `backend/app/seed.py`
  - *Verification*: Pytest integration + ephemeral PG CI job | *Automated*: `backend/tests/test_seed.py`, `backend/tests/test_db_bootstrap.py` | *Manual*: `YES` (VPS clean check) | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: CI clean PG bootstrap log

- **`AC-F02-002` [MUST | Functional / Localization | Guest/User]**:
  - *Precondition*: Catalog seeded with active published movies (`published=True`).
  - *Given/When/Then*: **Given** a guest browses `/movies`, filters by genre/year/sort, or searches by title/keyword in EN or VI, **When** `GET /api/v1/movies` executes, **Then** paginated results match filter/search criteria and display localized titles/badges per UI language toggle.
  - *Negative/Edge Case*: Empty query matches safe fallback or empty state; SQL special chars (`%`, `_`, `'`) safely parameterized; page `< 1` returns `422`.
  - *Surface*: `GET /api/v1/movies`, `GET /api/v1/movies/{id}`, `HomePage.tsx`, `MovieDetailPage.tsx`
  - *Verification*: Pytest + Vitest + Manual EN/VI | *Automated*: `backend/tests/test_movies.py`; `HomePage.test.tsx`; `MovieDetailPage.test.tsx` | *Manual*: `YES` | *Status*: `PASSING_ON_SEEDED_TEST_DB` | *Evidence*: `tec` report + UI screenshots

- **`AC-F02-003` [MUST | UX / Accessibility | Guest/User]**:
  - *Precondition*: Browser viewports at desktop (`1280px`) and mobile (`375px`).
  - *Given/When/Then*: **Given** a user opens Home and Movie Detail pages on mobile or desktop, **When** layout renders, **Then** navigation, cards, filter bar, and detail panels align without horizontal overflow or clipped primary CTAs.
  - *Negative/Edge Case*: Missing `poster_path` renders clean fallback poster rather than broken image icon.
  - *Surface*: `frontend/src/pages/HomePage.tsx`, `MovieDetailPage.tsx`
  - *Verification*: Manual responsive QA (`Hoàng`) + Vitest | *Automated*: `HomePage.test.tsx` | *Manual*: `YES` | *Status*: `PARTIAL_UNVERIFIED_RESPONSIVE_LOG` | *Evidence*: Manual QA screenshot bundle

### F03 — Movie Administration & User Governance

- **`AC-F03-001` [MUST | Functional / Security | Admin]**:
  - *Precondition*: Authenticated user with `role=admin`; standard user also tested for negative boundary.
  - *Given/When/Then*: **Given** admin creates, edits, publishes/unpublishes, or deletes a movie via admin API, **When** `POST/PATCH/DELETE /api/v1/admin/movies` completes, **Then** movie state persists, recommendation vector/cache invalidates, and audit trail records the action.
  - *Negative/Edge Case*: Non-admin `User` or `Guest` receives `403`/`401`; non-existent movie UUID returns `404`.
  - *Surface*: `backend/app/routers/admin_movies.py`, `admin_users.py`
  - *Verification*: Pytest + Manual Admin walkthrough (`Hoàng`/`Dũng`) | *Automated*: `backend/tests/test_admin_movies.py`, new `test_admin_users.py` | *Manual*: `YES` | *Status*: `PARTIAL_LOW_ADMIN_USERS_COV` | *Evidence*: Admin QA log + coverage report

- **`AC-F03-002` [SHOULD | Functional / Security | Admin (`SUP-ADMIN-EXPLAIN`)]**:
  - *Precondition*: Existing `TMDB_API_KEY` and `TMDB_ENABLE_LIVE_REQUESTS=true` in `.env` on authorized admin machine.
  - *Given/When/Then*: **Given** admin triggers HITL TMDB preview in UI, **When** preview loads, **Then** candidate EN/VI metadata renders side-by-side without overwriting DB until explicit human approval.
  - *Negative/Edge Case*: When live requests disabled, clear actionable banner renders cleanly without unhandled crash (zero extra batch TMDB scrapes allowed per `DEC-07`).
  - *Surface*: `admin_tmdb.py`, `AdminMovieForm`
  - *Verification*: Existing mock + prior live report `ee6b7f7` (frozen) | *Automated*: `backend/tests/test_tmdb_*.py` | *Manual*: `OPTIONAL` | *Status*: `VERIFIED_BASELINE` | *Evidence*: Historical TMDB verification report

### F04 — Movie Ratings (`P0-08`)

- **`AC-F04-001` [MUST | Functional | Authenticated User]**:
  - *Precondition*: Authenticated user and existing published movie.
  - *Given/When/Then*: **Given** a user submits or updates a rating (`1`–`5` stars), **When** `POST/PUT /api/v1/ratings` runs, **Then** rating persists idempotently per `(user_id, movie_id)`, aggregates movie average rating accurately, and updates UI `StarRating`.
  - *Negative/Edge Case*: Rating `< 1` or `> 5` returns `422`; unauthenticated guest returns `401`.
  - *Surface*: `backend/app/services/rating_service.py`, `StarRating.tsx`
  - *Verification*: New Pytest `test_ratings.py` + Vitest + Manual | *Automated*: `backend/tests/test_ratings.py` (new); `StarRating.test.tsx` | *Manual*: `YES` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: FIN-04/FIN-06 pytest report

- **`AC-F04-002` [MUST | Negative / Data Integrity | User | `P0-08`]**:
  - *Precondition*: Non-existent valid UUID `movie_id`.
  - *Given/When/Then*: **Given** a user rates a non-existent `movie_id`, **When** service executes, **Then** API returns deterministic `404 Not Found` rather than PostgreSQL foreign-key `500 IntegrityError`.
  - *Negative/Edge Case*: Malformed non-UUID `movie_id` returns `422`.
  - *Surface*: `backend/app/services/rating_service.py`
  - *Verification*: Pytest `test_ratings.py` | *Automated*: `backend/tests/test_ratings.py` | *Manual*: `NO` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: Pytest FK-404 assertion

### F05 — Favorites (`P0-03`, `P0-08`)

- **`AC-F05-001` [MUST | Functional / Localization | Guest/User | `P0-03`]**:
  - *Precondition*: `en/movies.json` and `vi/movies.json` merged cleanly (`P0-03`); movie exists.
  - *Given/When/Then*: **Given** a user toggles favorite on a movie card or detail page, **When** state saves (local for Guest, DB for User) and UI renders `FavoritesPage`, **Then** all EN & VI favorite labels, empty states, and tooltips render without missing or shadowed translation keys.
  - *Negative/Edge Case*: Guest logs in -> local favorites merge cleanly without crashing on deleted/stale movie IDs (`404` tolerant guest merge, strict `404` on direct authenticated favorite POST per `P0-08`).
  - *Surface*: `favorite_service.py`, `en/vi/movies.json`, `FavoritesPage.tsx`
  - *Verification*: Pytest + Vitest i18n parity test + Manual EN/VI | *Automated*: `test_favorites.py`; `FavoritesPage.test.tsx`; new i18n key-uniqueness test | *Manual*: `YES` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: i18n parity & Favorites test logs

### F06 — Watch History & Continue Watching (`P0-08`, `FIN4-09`)

- **`AC-F06-001` [MUST | Functional / Reliability | Guest/User]**:
  - *Precondition*: Video playback progresses past `10s` (or user finishes >= 90%).
  - *Given/When/Then*: **Given** progress updates fire from `HlsPlayer`, **When** `watch_progress` / `history` API saves `position_seconds` and `duration_seconds`, **Then** reloading `MovieDetailPage` or `ContinueWatchingCard` resumes from saved position; direct invalid `movie_id` returns `404`.
  - *Negative/Edge Case*: `position_seconds < 0` or `> duration_seconds` handled safely; all `test_watch_progress.py` DB sessions close with `0` SQLite `ResourceWarning`s.
  - *Surface*: `history_service.py`, `watch_progress` router, `ContinueWatchingCard.tsx`
  - *Verification*: Pytest + Vitest + Manual resume test | *Automated*: `backend/tests/test_watch_progress.py`; `continueWatchingService.test.ts`; `ContinueWatchingCard.test.tsx` | *Manual*: `YES` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: 0-warning pytest log + resume capture

### F07 — TF-IDF & Cosine Personalized Recommendations (`DEC-07`)

- **`AC-F07-001` [MUST | Functional / Algorithm | User]**:
  - *Precondition*: Authenticated user has `>= 1` positive interaction (explicit integer rating `3, 4, 5` stars, favorite, or completed watch).
  - *Given/When/Then*: **Given** user requests personalized recommendations (`GET /api/v1/recommendations`), **When** `TF-IDF v1.1 + Cosine Similarity` executes, **Then** ranked movies exclude already-watched/negatively-rated items where specified, return deterministic scores, and pass `R1`–`R3` invariants.
  - *Negative/Edge Case*: Under **`R2`**, explicit integer ratings of **`1` or `2` stars** suppress positive interaction weights (`favorite`, `watch_history`) for the same movie; disliked-only profiles (`1–2` stars) fall back safely to cold-start/popular items. Integer `1`–`5` rating scale preserved.
  - *Surface*: `backend/app/services/recommendation/`, `GET /api/v1/recommendations`
  - *Verification*: Pytest + MovieLens offline suite (`ml-latest-small`) | *Automated*: `backend/tests/test_recommendation_*.py` | *Manual*: `YES` (5 personas) | *Status*: `PARTIAL_NEGATIVE_SCENARIO_AUDIT` | *Evidence*: `test_recommendation` + FIN-05 report

- **`AC-F07-002` [COULD | Optional Extensions | System/Research (`REC-EXT-MMR`, `REC-EXT-SEM`)]**:
  - *Precondition*: Optional flags disabled by default (`TF-IDF v1.1` default per `DEC-07`).
  - *Given/When/Then*: **Given** MMR or Semantic strategy flags are inspected/tested, **When** evaluated, **Then** code/tests pass and thesis/UI never falsely claim superior relevance if statistical significance is absent (`MMR p=0.1386`).
  - *Negative/Edge Case*: Uncomputed semantic `.npz` falls back cleanly without breaking default TF-IDF path.
  - *Surface*: `mmr.py`, semantic recommendation tests
  - *Verification*: Pytest + FIN-05 ablation report | *Automated*: `test_mmr.py`, `test_semantic_recommendations.py` | *Manual*: `NO` | *Status*: `PASSING_AT_BASELINE` | *Evidence*: Phase 8B/8C artifacts

### F08 — Cold-Start & Mandatory Grounded Explanations (`P0-11`, `DEC-07`)

- **`AC-F08-001` [MUST | Functional / UX | Guest/New User]**:
  - *Precondition*: Zero-history user (`Guest` or new account).
  - *Given/When/Then*: **Given** cold-start user views recommendations, **When** engine computes list, **Then** non-empty cold-start list (popularity/trending) renders with honest non-fabricated EN/VI cold-start label (never claiming nonexistent watch history).
  - *Negative/Edge Case*: Empty catalog edge returns empty list cleanly without divide-by-zero errors.
  - *Surface*: `explainer.py`, `recommendationReason.ts`, EN/VI locales
  - *Verification*: Pytest + Vitest + Manual EN/VI | *Automated*: `backend/tests/test_recommendation_explainer.py` (new/expanded) | *Manual*: `YES` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: 5 scenario outputs

- **`AC-F08-002` [MUST | Functional / Integrity | User & Admin | `P0-11`]**:
  - *Precondition*: User with positive interaction (`rating in {3, 4, 5}` — e.g., `4` or `5` stars — or favorite on Movie A) and/or negative `1`–`2` star ratings (`R2`).
  - *Given/When/Then*: **Given** Movie B is recommended to the user (and/or inspected in admin explainer), **When** `explainer.py` and `explainer_admin.py` generate reasons, **Then** displayed matched genres, keywords, cast, and director equal the **strict computed intersection** with the user's positive history (excluding movies suppressed by explicit `1` or `2` star ratings per `R2`) and localize cleanly in EN/VI.
  - *Negative/Edge Case*: Movie sharing zero metadata tokens with user profile falls back to TF-IDF/score-based neutral wording; never invents fake genre/cast strings (`DEF-11`).
  - *Surface*: `explainer.py`, `explainer_admin.py`, `recommendationReason.ts`
  - *Verification*: Pytest grounded intersection assertions across 5 scenarios | *Automated*: `P0-11` unit + scenario suite | *Manual*: `YES` | *Status*: `REQUIRES_FIN04_REMEDIATION` | *Evidence*: Scenario trace report + UI capture

### F09A — Local Video Upload & FFmpeg HLS Processing (`DEC-06`, `P0-10`)

- **`AC-F09A-001` [MUST | Functional / Reliability | Admin]**:
  - *Precondition*: FFmpeg & FFprobe available on host; `Hoàng` has prepared `>= 2` verified licensed MP4 sample videos (H.264/AAC, clean rights record).
  - *Given/When/Then*: **Given** admin uploads a valid local MP4 via `F09A`, **When** `hls_service.py` transcodes without upward scaling above source resolution, **Then** job succeeds (`status=ready`), generating `master.m3u8`, bitrate/resolution variants, `.ts`/`.m4s` segments, and persisting movie stream status cleanly.
  - *Negative/Edge Case*: Upscaling above native height (e.g., requesting `1080p` from `720p` source) is omitted cleanly; corrupt/non-video file returns graceful failed job status without leaving orphan broken streams.
  - *Surface*: `admin_videos` router, `hls_service.py`
  - *Verification*: Pytest mocked + **`>= 2` real local MP4->FFmpeg->HLS runs** | *Automated*: `test_hls_service.py` | *Manual*: `YES` (2/2 mandatory) | *Status*: `REQUIRES_FIN04_RUNTIME_PROOF` | *Evidence*: FFmpeg logs, HW specs, `master.m3u8`, rights docs

### F09B — Cloudflare R2 Direct Upload & FFmpeg HLS Processing (`DEC-06`, `P0-12`)

- **`AC-F09B-001` [MUST | Functional / Integration | Admin | `P0-12`]**:
  - *Precondition*: Live Cloudflare R2 bucket, bucket CORS policy configured for browser origin, valid server-only R2 env vars (`is_r2_configured() == True`), `>= 2` licensed test videos prepared.
  - *Given/When/Then*: **Given** admin creates upload session (`POST /api/v1/admin/movies/{id}/uploads`), browser uploads directly to R2 via presigned PUT URL, and client calls `POST .../complete`, **When** `upload_session_service.py` runs `HeadObject`, verifies size/checksum/object key (`sources/movie_<id>/<session_id>/...`), and `video_source_resolver.py` downloads to `media/videos/tmp_sources/`, **Then** FFmpeg generates local HLS (`master.m3u8` + variants) and removes temporary download in `finally` with `0` leaked temp files and `0` exposed credentials.
  - *Negative/Edge Case*: Presign response omits secret keys; completion call before object exists in R2 fails gracefully (`400/404`); expired session rejects completion; non-admin receives `403`; idempotent repeat completion does not spawn duplicate transcodes.
  - *Surface*: `admin_uploads.py`, `upload_session_service.py`, `video_source_resolver.py`, `upload_cleanup_service.py`, `R2DirectUpload.tsx`
  - *Verification*: Mocked Pytest + **`>= 2` live Cloudflare R2 end-to-end samples** + negative checks | *Automated*: `test_admin_uploads.py`, `test_upload_session_service.py` | *Manual*: `YES` (2/2 mandatory `P0-12`) | *Status*: `REQUIRES_FIN04_P0_12_GATE` | *Evidence*: Redacted R2 session logs, `HeadObject` proof, empty `tmp_sources` dir proof, HLS playout

- **`AC-F09B-002` [MUST | Operational / Security | Admin / Operator]**:
  - *Precondition*: Orphaned/expired/failed test upload sessions exist in R2 / DB.
  - *Given/When/Then*: **Given** `scripts/cleanup_r2_uploads.py` runs in dry-run or live opt-in mode, **When** evaluating objects past 24h grace period, **Then** active/completed/protected prefixes are never deleted while abandoned test objects delete safely with audit logs.
  - *Negative/Edge Case*: Wrong prefix or active `pending` within grace window triggers guard rejection.
  - *Surface*: `backend/app/services/upload_cleanup_service.py`, `scripts/cleanup_r2_uploads.py`
  - *Verification*: Pytest cleanup guard tests + dry-run CLI log | *Automated*: `test_upload_cleanup.py` | *Manual*: `YES` | *Status*: `PASSING_MOCKED_NEEDS_LIVE_DRYRUN` | *Evidence*: Dry-run CLI capture

### F10 — Multi-Quality HLS Browser Playback (`P0-10`)

- **`AC-F10-001` [MUST | Functional / UX / Reliability | Guest/User | `P0-10`]**:
  - *Precondition*: Both `F09A` (local HLS) and `F09B` (R2-sourced HLS) generated ready streams exist (`>= 2` each).
  - *Given/When/Then*: **Given** a viewer loads `MovieDetailPage` / `HlsPlayer.tsx` in Chrome/Edge desktop and mobile viewport, **When** playing stream, switching explicit quality levels, toggling `Auto` ABR, seeking, and reloading page, **Then** video plays smoothly without console errors, respects selected level & `Auto` ABR, fires progress updates, and resumes at saved timestamp (`F06`).
  - *Negative/Edge Case*: Network segment stall or invalid manifest triggers user-friendly retry/error banner cleanly; Safari native HLS branch vs `hls.js` branch handled cleanly.
  - *Surface*: `frontend/src/components/HlsPlayer.tsx`
  - *Verification*: New Vitest `HlsPlayer.test.tsx` + Live browser walkthrough on `F09A` + `F09B` | *Automated*: `frontend/src/components/__tests__/HlsPlayer.test.tsx` (new) | *Manual*: `YES` (mandatory on F09A & F09B) | *Status*: `REQUIRES_FIN04_P0_10_REMEDIATION` | *Evidence*: `HlsPlayer.test.tsx` pass + browser network/player screenshots

### INFRA-CD — VPS Deployment & Automated CI/CD (`DEC-03`, `DEC-09`, `FIN4-09`, `FIN6-01`)

- **`AC-INFRA-001` [MUST | Operations / Performance / Security | DevOps/Committee]**:
  - *Precondition*: GitHub Actions configured with encrypted SSH/VPS secrets and PostgreSQL service for CI; VPS configured at `https://tltn.laetus.io.vn`.
  - *Given/When/Then*: **Given** a commit/PR merges to `main`, **When** the `>= 6`-stage CI/CD pipeline runs (`lint`, `typecheck/ruff`, `pytest+cov`, `vitest+cov`, `secret+CVE scan`, `deploy+health+smoke`), **Then** deployment updates `tltn.laetus.io.vn` automatically over HTTPS, `GET /api/v1/health` returns HTTP `200` (with DB connectivity check), rollback runbook works within `<= 15 min`, and reproducible local fallback guide launches cleanly without external dependencies for defense safety.
  - *Negative/Edge Case*: Failed health probe triggers automatic rollback or blocks traffic switch cleanly; any secret scan / CVE Critical failure fails CI before deploy; `DEC-09` Docker omission noted cleanly against `TC2.6 Level 5`.
  - *Surface*: `.github/workflows/*.yml`, `backend/app/routers/health.py` (`GET /api/v1/health`), Nginx/systemd on VPS
  - *Verification*: Live green GitHub Actions run + `curl https://tltn.laetus.io.vn/api/v1/health` + Rollback drill | *Automated*: CI workflow logs + smoke test | *Manual*: `YES` | *Status*: `NOT_CONFIGURED_AT_BASELINE` | *Evidence*: GitHub Actions URLs, VPS `/health` response, rollback log
