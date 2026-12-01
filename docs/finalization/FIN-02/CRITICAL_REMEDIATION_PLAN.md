# Critical Remediation Plan (`P0-01` – `P0-11`) — MovSug Finalization (FIN-02)

| Field | Value |
|---|---|
| **Document Status** | `READY_FOR_OWNER_REVIEW` *(Specification Only — No Code Modified in FIN-02)* |
| **Target Execution Phase** | **FIN-04 (Product Stabilization)** after FIN-02/FIN-03 sign-off |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Constraint** | Existing applied Alembic migrations must NOT be altered without explicit compatibility analysis and owner approval. |

---

## P0-01: `seed.py` Model Field Mismatch
- **Existing Defect Reference**: `DEF-01` (FIN-01 `defect_register.csv`).
- **Affected Source Files**: [backend/app/seed.py](../../../backend/app/seed.py) (lines 19–120 use `"poster_url"` and `"backdrop_url"`), referencing [backend/app/models/movie.py](../../../backend/app/models/movie.py) (`poster_path`, `backdrop_path`).
- **Proposed Remediation**: Update all dictionaries in `MOVIES` inside `seed.py` to use `poster_path` and `backdrop_path` (or map via model-safe keys), and verify idempotent execution on an empty SQLite/Postgres DB.
- **Compatibility Risks**: Minimal; `seed.py` is a CLI script, not imported by FastAPI runtime routers.
- **Migration Risks**: None (no schema change).
- **Required Regression Tests**: Add `backend/tests/test_seed.py` running `seed_movies(db)` against an isolated in-memory SQLite DB twice (testing initial insert + idempotent skip).
- **Acceptance Conditions**: `python -m app.seed` exits 0 without `TypeError`, populates 12 sample movies, and skips duplicates on re-run.
- **Rollback Strategy**: `git revert` commit affecting `seed.py`.

---

## P0-02: Fresh Database Alembic Bootstrap
- **Existing Defect Reference**: `DEF-02` (FIN-01 `defect_register.csv`).
- **Affected Source Files**: [backend/alembic/versions/1780d0eefc59_initial_baseline.py](../../../backend/alembic/versions/1780d0eefc59_initial_baseline.py), [backend/alembic/env.py](../../../backend/alembic/env.py), [backend/app/database.py](../../../backend/app/database.py).
- **Proposed Remediation**: Require owner approval between two safe options before FIN-04 edits:
  - *Option A (Preferred — Zero alteration of applied migration history)*: Add a dedicated, idempotent bootstrap script/helper (e.g., `backend/scripts/init_db.py`) or `env.py` pre-check that creates missing baseline tables via SQLAlchemy `Base.metadata.create_all()` ONLY when `alembic_version` is absent and no core tables exist, then stamps `head` — OR creates the 6 baseline tables (`users`, `movies`, `ratings`, `user_favorites`, `watch_history`, `admin_audit_logs`) cleanly before `1780d0eefc59` runs.
  - *Option B (Conditional DDL in `1780d0eefc59` — requires owner approval)*: Inspect `sa.inspect(bind).get_table_names()` inside `1780d0eefc59.upgrade()`; if core tables do not exist, create them directly (making `1780d0eefc59` a valid clean-slate baseline) while keeping `alter_column` path untouched when tables already exist.
- **Compatibility Risks**: High if an already-migrated PostgreSQL production database exists; modifying `1780d0eefc59` without guarding existing tables could conflict with existing constraints/indexes.
- **Migration Risks**: Any change to applied migration files breaks checksum assumptions if Alembic history is verified; Option A preserves `1780d0eefc59`–`b8a4e2c1d905` bit-for-bit untouched.
- **Required Regression Tests**: Automated test executing fresh empty SQLite DB initialization + `alembic upgrade head` (and checking all 12 tables in `inspector.get_table_names()`).
- **Acceptance Conditions**: Starting from zero `.db` / blank schema yields all 12 tables and `alembic current == b8a4e2c1d905 (head)` without manual SQL workarounds, while an existing DB at `b8a4e2c1d905` remains unaffected.
- **Rollback Strategy**: Revert bootstrap script or restore `1780d0eefc59` from git history.

---

## P0-03: Duplicate i18n Keys in `movies.json`
- **Existing Defect Reference**: `DEF-03` (FIN-01 `defect_register.csv`).
- **Affected Source Files**: [frontend/src/i18n/locales/en/movies.json](../../../frontend/src/i18n/locales/en/movies.json) (lines 36, 69, 96), [frontend/src/i18n/locales/vi/movies.json](../../../frontend/src/i18n/locales/vi/movies.json) (lines 36, 69, 96).
- **Proposed Remediation**: Merge all keys (`empty`, `title`, `guestSync`, `guestSyncPlural`, `guestSyncDesc`, `noFavorites`, `noFavoritesGuestDesc`, `noFavoritesDesc`, `add`, `remove`) into a single `"favorites"` object in both `en/movies.json` and `vi/movies.json`. Verify all `t('movies:favorites.*')` references across `frontend/src/`.
- **Compatibility Risks**: Low; currently dropped keys (`empty`, `guestSync`, `noFavorites`) will become active again — verify `FavoritesPage.tsx` and `FavoriteHeart.tsx` render expected wording.
- **Migration Risks**: None.
- **Required Regression Tests**: Add a Vitest test scanning all JSON files under `frontend/src/i18n/locales/` for duplicate keys and EN/VI key parity, plus `FavoritesPage.test.tsx`.
- **Acceptance Conditions**: Zero duplicate keys across all locale JSONs; 100% key parity between `en` and `vi`; `FavoritesPage` and `FavoriteHeart` tests pass.
- **Rollback Strategy**: `git revert` commit on the two JSON files.

---

## P0-04: Suspect Account Enforcement & Recovery Policy
- **Existing Defect Reference**: `DEF-04` / `SEC-01`.
- **Affected Source Files**: [backend/app/services/auth_service.py](../../../backend/app/services/auth_service.py), [backend/app/routers/auth.py](../../../backend/app/routers/auth.py), [backend/app/routers/admin_users.py](../../../backend/app/routers/admin_users.py).
- **Proposed Remediation**: Define and enforce policy in `authenticate_user()` and `get_current_user()`:
  1. When `user.status == "suspect"`, reject `/login` and `/refresh` with HTTP `403 Forbidden` (coded error e.g. `account_locked_suspect`) instructing user to use `/forgot-password` or contact admin. *(Note: `reset_password()` and `admin_users.force_reset_password()` ALREADY reset `status="active"` and `failed_login_attempts=0`, providing a clean recovery path!)*
  2. In `get_current_user()`, check `user.status != "active"` → reject with `403`/`401` so active JWTs cannot bypass suspect lockout.
  3. Optionally expose an admin unlock action or rely on documented `force-reset-password` + `forgot-password` recovery (owner confirmation required in FIN-02 decision register).
- **Compatibility Risks**: Existing test fixtures creating `User` rows rely on default `status="active"` (confirmed in `models/user.py` line 15); tests triggering 5 failed logins must expect lockout behavior afterward.
- **Migration Risks**: None (`status` column already exists on `users` with default `"active"`).
- **Required Regression Tests**: Tests in `test_auth.py` verifying 5 failed logins -> `status="suspect"` -> subsequent valid password login blocked (`403`), existing JWT blocked (`403`), and recovery via `reset-password` or `force-reset-password` restores login.
- **Acceptance Conditions**: Suspect users cannot authenticate or call protected endpoints until recovered via password reset or admin action.
- **Rollback Strategy**: Revert guard check in `auth_service.py` / `auth.py`.

---

## P0-05: JWT Purpose Separation
- **Existing Defect Reference**: `DEF-05` / `SEC-03`.
- **Affected Source Files**: [backend/app/core/security.py](../../../backend/app/core/security.py), [backend/app/routers/auth.py](../../../backend/app/routers/auth.py) (`get_current_user` L43–78, `create_short_lived_token` L344, `login` L240, `refresh` L306).
- **Proposed Remediation**:
  1. Add an explicit `"purpose": "access"` (or `"token_type": "access"`) claim to session JWTs in `create_access_token()`, and keep `"purpose": "change_password"` in `create_short_lived_token()`.
  2. Enforce in `get_current_user()` that `payload.get("purpose")` is either `"access"` or absent ONLY if legacy backward-compat is desired — or **strictly reject any token where `payload.get("purpose") not in (None, "access")`** (specifically rejecting `"change_password"` and any non-access purpose), while `change_password_confirm` strictly requires `purpose == "change_password"`.
- **Compatibility Risks**: Rejecting `purpose == "change_password"` on `get_current_user()` has zero impact on valid user sessions while immediately blocking purpose confusion. Requiring `purpose == "access"` strictly would invalidate pre-existing issued session tokens on upgrade (mitigated cleanly if existing tokens without `purpose` are accepted during transition OR if a clean logout/re-login is acceptable for local/demo).
- **Migration Risks**: None.
- **Required Regression Tests**: Test that a `change_password` JWT is rejected (`401`) on `/api/v1/auth/me`, and a session JWT is rejected (`400`) on `/api/v1/auth/change-password-confirm`.
- **Acceptance Conditions**: Zero cross-purpose JWT acceptance between session auth and action confirmation tokens.
- **Rollback Strategy**: Revert claim validation in `auth.py` / `security.py`.

---

## P0-06: Atomic Single-Use Password-Change Confirmation
- **Existing Defect Reference**: `DEF-05` / `SEC-03`.
- **Affected Source Files**: [backend/app/routers/auth.py](../../../backend/app/routers/auth.py) (L319–398), [backend/app/services/auth_service.py](../../../backend/app/services/auth_service.py) (L181–194).
- **Proposed Remediation**: Without requiring a schema migration:
  1. Ensure `create_short_lived_token()` stores `"iat"` as UTC numeric timestamp (already present in `security.py` L54–56) and ensure `user.last_password_change` is updated atomically in `change_password()`.
  2. In `change_password_confirm()`, reject the token if `token_iat <= user.last_password_change` (once used, `last_password_change` becomes `>= token_iat`, making any replay fail cleanly) AND/OR track consumed `jti` / compare `user.password_hash == new_hash`. Adding an explicit `jti` + `last_password_change` comparison (using naive-UTC normalization helper `_ensure_naive` already in `auth_service.py`!) enforces single-use without schema changes; optionally add conditional atomic update `WHERE id = :id AND (last_password_change IS NULL OR last_password_change < :iat_dt)`.
- **Compatibility Risks**: Must handle SQLite naive-UTC vs aware-UTC comparisons carefully using `_ensure_naive()` to prevent `TypeError`. Also note if two `change-password-request` tokens are requested back-to-back within 1 second (`int` timestamp granularity), comparing sub-second or storing `password_reset_token`-style nonce hash or bumping `iat` comparison handles it cleanly.
- **Migration Risks**: None if using `last_password_change` + atomic DB predicate; if adding a `used_token_jti` column instead, an Alembic migration would be required (avoided unless needed).
- **Required Regression Tests**: Test confirming `change-password-confirm` succeeds once (HTTP 200) and fails on immediate second replay (HTTP 400).
- **Acceptance Conditions**: Replaying a used password-change confirmation token fails deterministically even before `exp`.
- **Rollback Strategy**: Revert replay guard in `auth.py` / `auth_service.py`.

---

## P0-07: Auth Rate Limiting
- **Existing Defect Reference**: `DEF-06` / `SEC-02`.
- **Affected Source Files**: [backend/app/routers/auth.py](../../../backend/app/routers/auth.py), [backend/app/main.py](../../../backend/app/main.py) (optional middleware/dependency).
- **Proposed Remediation**: Add a lightweight, dependency-free in-memory sliding-window rate limiter dependency (or `slowapi` if approved for `requirements.txt`) keyed by `(client_ip, endpoint)` using existing `_extract_client_ip(request)` on `/login`, `/register`, `/forgot-password`, and `/reset-password` (returning `HTTP 429 Too Many Requests` with `Retry-After`). Include a clean `reset_rate_limiter()` hook or test config toggle so existing pytest suites don't accidentally hit limits across test cases.
- **Compatibility Risks**: Automated test suites sharing `127.0.0.1` (`TestClient`) can collide across test functions unless rate limiter state resets per test or respects an explicit test bypass/fixture.
- **Migration Risks**: None.
- **Required Regression Tests**: Test verifying threshold enforcement (`429` returned after N requests from same IP) and successful isolation across tests.
- **Acceptance Conditions**: Repeated auth bursts return `429`; normal login/register flows and all existing 583+ backend tests pass cleanly.
- **Rollback Strategy**: Remove rate-limit dependency from auth routes.

---

## P0-08: Invalid `movie_id` Handling (`ratings`, `favorites`, `watch-progress`)
- **Existing Defect Reference**: `DEF-07` (FIN-01 `defect_register.csv`).
- **Affected Source Files**: [backend/app/services/rating_service.py](../../../backend/app/services/rating_service.py), [backend/app/services/favorite_service.py](../../../backend/app/services/favorite_service.py), [backend/app/services/history_service.py](../../../backend/app/services/history_service.py), and their routers (`ratings.py`, `favorites.py`, `watch_progress.py`, `history.py`).
- **Proposed Remediation**: Before inserting into `ratings`, `user_favorites`, or `watch_history`, query `Movie.id == movie_id`; if `None`, raise HTTP `404 Not Found` (`"Movie not found"`). Ensure `merge_guest_favorites()` and `merge_guest_history()` continue skipping missing/deleted movie IDs silently without failing login/merge.
- **Compatibility Risks**: Must verify `test_favorites.py`, `test_watch_progress.py`, and `test_auth.py` — check if any existing tests insert ratings/watch progress using random `uuid4()` movie IDs without creating a `Movie` row first! (If so, update test fixtures or distinguish test data cleanly.)
- **Migration Risks**: None (eliminates PostgreSQL FK `IntegrityError` 500s).
- **Required Regression Tests**: Add `backend/tests/test_ratings.py` and expand `test_favorites.py` & `test_watch_progress.py` to assert `404` for nonexistent `movie_id` while guest merges safely skip nonexistent IDs.
- **Acceptance Conditions**: Invalid `movie_id` returns structured `404` on both SQLite and PostgreSQL.
- **Rollback Strategy**: Revert movie existence validation in the three service modules.

---

## P0-09: Reproducible Dependency Installation
- **Existing Defect Reference**: `DEF-14` (FIN-01 `defect_register.csv`).
- **Affected Source Files**: [backend/requirements.txt](../../../backend/requirements.txt), (optionally `backend/requirements-dev.txt` or `requirements-research.txt`).
- **Proposed Remediation**: Pin exact tested versions from `backend/.venv` in `backend/requirements.txt` (core runtime deps + `pytest`, `pytest-cov`, `httpx`), and separate optional/research deps (`numpy`, `onnxruntime`, `huggingface_hub`, `tokenizers`, `ruff`, `bandit`, `pip-audit`) cleanly into `requirements-dev.txt` / `requirements-optional.txt` (or documented extras) without forcing heavy ML packages onto minimal API installs.
- **Compatibility Risks**: Verify pinned versions install cleanly on Linux CI (`ubuntu-latest`, Python 3.12/3.14) and Windows local dev (`psycopg2-binary`, `onnxruntime` platform wheels).
- **Migration Risks**: None.
- **Required Regression Tests**: Clean virtualenv install test / GitHub Actions `pip install -r requirements.txt` + `pytest` pass.
- **Acceptance Conditions**: Clean venv installation produces deterministic versions with zero missing runtime/test imports.
- **Rollback Strategy**: Restore prior `requirements.txt` from git.

---

## P0-10: Real FFmpeg & Browser HLS Verification
- **Existing Defect Reference**: `DEF-08` (FIN-01 `defect_register.csv` + F09/F10 runtime gap).
- **Affected Source Files**: [frontend/src/components/HlsPlayer.tsx](../../../frontend/src/components/HlsPlayer.tsx), [backend/app/services/hls_service.py](../../../backend/app/services/hls_service.py), new `frontend/src/components/HlsPlayer.test.tsx`, verification script/checklist.
- **Proposed Remediation**:
  1. Add unit tests `HlsPlayer.test.tsx` (mocking `hls.js` and `Plyr`) covering `MANIFEST_PARSED` quality menu generation, Auto ABR (`0`) vs explicit level switch, `initialTime` seek, and unmount cleanup.
  2. During FIN-04 stabilization, execute an end-to-end local verification using a small public-domain MP4 video: upload via `/api/v1/movies/{id}/video`, queue `POST /process-hls`, poll `/status` until `ready`, verify generated `master.m3u8` + multi-resolution `.m3u8`/`.ts` files on disk, and verify real playback + manual quality switching + progress resume in browser (and document evidence).
- **Compatibility Risks**: Requires `ffmpeg` / `ffprobe` installed locally (or in test environment); CI unit tests must continue using mocked subprocesses so CI does not require binary FFmpeg unless explicitly installed.
- **Migration Risks**: None.
- **Required Regression Tests**: `HlsPlayer.test.tsx` in Vitest + documented local FFmpeg/HLS runtime check log.
- **Acceptance Conditions**: Automated `HlsPlayer` tests pass in Vitest AND at least one real multi-quality HLS stream is encoded and played back cleanly in browser.
- **Rollback Strategy**: Test-only addition; no risky production behavior changes expected unless FFmpeg edge cases are uncovered.

---

## P0-11: Grounded Recommendation Explanations
- **Existing Defect Reference**: `DEF-11` (FIN-01 `defect_register.csv`).
- **Affected Source Files**: [backend/app/services/recommendation/explainer.py](../../../backend/app/services/recommendation/explainer.py), [backend/app/services/recommendation/explainer_admin.py](../../../backend/app/services/recommendation/explainer_admin.py), [backend/app/services/recommendation/engine.py](../../../backend/app/services/recommendation/engine.py), [frontend/src/utils/recommendationReason.ts](../../../frontend/src/utils/recommendationReason.ts).
- **Proposed Remediation**:
  1. In `explainer_admin.py` (currently lines 111–124 emit ALL movie genres and top 3 cast unconditionally as `"Matched genres"` / `"Notable cast"`), compute actual intersections with the user's **positively weighted** (`weight > 0`, excluding `1–2★` disliked films) interacted movies (`genres`, `director`, `cast`, `keywords`), labeling non-overlapping attributes accurately or omitting false `"Matched"` claims.
  2. In user-facing `explainer.py` / `engine.py`, enrich explanations with grounded matched features (or optional `explanation_details` / item-level reason fallback) while preserving backward compatibility with `RecommendedMovieSchema.reason` and `getLocalizedRecommendationReason()` in `recommendationReason.ts`.
- **Compatibility Risks**: `frontend/src/utils/recommendationReason.ts` maps exact hardcoded English strings (`"Based on your ratings · Strong match"` -> i18n keys) and returns raw backend strings if no key matches. Changing `reason` format blindly would render untranslated English strings in Vietnamese mode. Mitigation: keep `reason` compatible or update `recommendationReason.ts` + EN/VI `recommendation.json` locales together (or add structured fields alongside `reason`).
- **Migration Risks**: None (API response backward-compatible if `reason` stays string).
- **Required Regression Tests**: Assert that an unshared genre/director/actor is NEVER reported as `"Matched"` in `explainer_admin.py`, disliked `1–2★` movies never appear in `"Profile influenced by"`, and frontend localization handles updated reason strings cleanly.
- **Acceptance Conditions**: 100% of explanation claims trace directly to verified intersection with positive user interactions.
- **Rollback Strategy**: Revert `explainer*.py` and locale mappings.
