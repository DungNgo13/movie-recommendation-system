# FIN-04C Functional Correctness Verification (`P0-03` & `P0-08`) + Full Regression Matrix

- **Date**: `2026-12-04`
- **Reference Commit**: `f22404e4ce49183f1a653e69a681a226b2b0ff1c` (`main`)
- **Reference TEC Run ID**: `tec-20261204-034432-f22404e`
- **Scope Covered**: `P0-03` (Duplicate Localization Keys & EN/VI Favorites UI) and `P0-08` (Movie Existence `404` Validation & Guest Merge Tolerance)

---

## 1. `P0-03` — Duplicate Localization Keys & EN/VI UI Integrity (`PASS`)

### 1.1 Implemented Fix
- Consolidated 3 duplicate `"favorites"` JSON object definitions (which previously shadowed each other under JSON key-overwrite semantics, losing keys such as `"title"`, `"guestWarning"`, `"emptyTitle"`, and `"syncPlural"`) into a single complete **10-key** `"favorites"` object in both [en/movies.json](../../../../frontend/src/i18n/locales/en/movies.json) and [vi/movies.json](../../../../frontend/src/i18n/locales/vi/movies.json).
- Verified `favorites.title` in Vietnamese resolves to `"Phim yêu thích của tôi"` and no longer falls back to raw i18n keys.
- Added [locales.integrity.test.ts](../../../../frontend/src/i18n/locales.integrity.test.ts):
  - Uses Vite `?raw` imports across all `10` locale files (`5` namespaces × `en`/`vi`: `common`, `auth`, `movies`, `player`, `recommendation`).
  - Recursively tokenizes raw JSON text to fail on **any duplicate object key at any nesting depth** (which `JSON.parse` alone silently hides).
  - Asserts bidirectional EN/VI key parity (accounting for valid `_one`/`_other` plural suffixes) and explicit availability of all `movies:favorites.*` keys used by [FavoritesPage.tsx](../../../../frontend/src/pages/FavoritesPage.tsx).
- Added [FavoritesPage.test.tsx](../../../../frontend/src/pages/FavoritesPage.test.tsx):
  - Exercises guest empty state, singular sync banner (`sync`), plural sync banner (`syncPlural`), authenticated empty state, and authenticated non-empty favorites grid under both `en` and `vi` locales.

### 1.2 Verification Results
- `npx vitest run src/i18n/locales.integrity.test.ts src/pages/FavoritesPage.test.tsx` (included in full frontend run): `PASS` (`0` duplicate keys across `10/10` locale files; `EN`/`VI` favorites flows verified).
- Full frontend Vitest (`npm run test:run`): **`28 files, 435 passed, 0 failed`** in `6.84s` (`+10` passing tests vs. FIN-04B's `425`).
- `npm run lint`: exit `0`.
- `npx tsc --noEmit`: exit `0`.
- `npm run build` (`tsc -b && vite build`): exit `0` (`329ms`; pre-existing Vite chunk size `>500 kB` note).

---

## 2. `P0-08` — Movie Existence `404` Validation & Guest Merge Tolerance (`LOCAL_PASS`)

### 2.1 Implemented Architecture
- Created shared helper [movie_lookup.py](../../../../backend/app/services/movie_lookup.py):
  - `MovieNotFoundError(LookupError)`
  - `ensure_movie_exists(db, movie_id) -> Movie` (returns matched `Movie` or raises `MovieNotFoundError`)
  - `is_unique_violation(exc)` (cross-driver SQLite/PostgreSQL unique check)
  - `is_movie_fk_error(exc)` (maps DB-level `IntegrityError` FK violations cleanly instead of leaking `500`)
- Updated services & routers while keeping FastAPI auth dependencies (`get_current_user` / `get_current_active_user`) ordered ahead of business logic so unauthenticated requests return `401` rather than leaking existence checks:
  - [rating_service.py](../../../../backend/app/services/rating_service.py) & [ratings.py](../../../../backend/app/routers/ratings.py): `POST /api/v1/ratings/{movie_id}` and `GET /api/v1/ratings/{movie_id}` validate movie existence first -> `404 Not Found` (`MOVIE_NOT_FOUND`), rollback cleanly on DB integrity errors.
  - [favorite_service.py](../../../../backend/app/services/favorite_service.py) & [favorites.py](../../../../backend/app/routers/favorites.py): `POST /api/v1/favorites/{movie_id}` and `DELETE /api/v1/favorites/{movie_id}` raise `404` when the movie does not exist (returning existing `200`/`404` favorite state when the movie does exist); `merge_guest_favorites` validates existing target movies, deduplicates incoming IDs, skips missing movies cleanly without aborting valid merges, and calls `db.rollback()` on DB integrity failures.
  - [history_service.py](../../../../backend/app/services/history_service.py), [watch_progress.py](../../../../backend/app/routers/watch_progress.py), & [history.py](../../../../backend/app/routers/history.py): `POST /api/v1/watch-progress/{movie_id}`, `GET /api/v1/watch-progress/{movie_id}`, and `POST /api/v1/history/{movie_id}` verify `Movie` existence -> `404` (`MOVIE_NOT_FOUND`), preserving `COMPLETION_THRESHOLD = 95.0` and boundary validation (`422` for negative/invalid durations or progress).
  - [auth_service.py](../../../../backend/app/services/auth_service.py): `merge_guest_history` validates each movie ID against `Movie` table, skips nonexistent guest IDs safely while persisting valid entries, and rolls back cleanly on DB `IntegrityError`.

### 2.2 Test Evidence (SQLite `PRAGMA foreign_keys=ON`)
- Created [test_ratings.py](../../../../backend/tests/test_ratings.py) (enforcing SQLite `PRAGMA foreign_keys=ON` to mirror PostgreSQL FK enforcement) and extended [test_favorites.py](../../../../backend/tests/test_favorites.py) and [test_watch_progress.py](../../../../backend/tests/test_watch_progress.py).
- Targeted execution (`backend/.venv/Scripts/python.exe -m pytest backend/tests/test_ratings.py backend/tests/test_favorites.py backend/tests/test_watch_progress.py -v`): **`36 passed, 0 failed in 14.56s`** (`task-1788`), re-verified inside full backend pytest (`task-1849`).
- Verified assertions include:
  - Missing movie `UUID` returns `404` across ratings `POST`/`GET`, favorites `POST`/`DELETE`, watch progress `POST`/`GET`, and watch history `POST` (`0` unintended `500` errors).
  - Unauthenticated requests remain `401`; boundary validation remains `422`.
  - Guest favorite & guest history merges skip missing/deleted movie IDs cleanly while preserving all valid items without failing the login/merge transaction.
- **Explicit Environment Limitation (`BLOCKED_POSTGRES_TEST_ENVIRONMENT`)**: SQLite with `PRAGMA foreign_keys=ON` verifies FK parity locally, but live PostgreSQL `IntegrityError` mapping and transaction rollback under concurrent requests remain unexecuted here and must be verified in `FIN-06A`.

---

## 3. Executed Command Matrix & FIN-04B Delta

| Check | Command | Exit | Result | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **P0-08 Targeted Backend** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_ratings.py backend/tests/test_favorites.py backend/tests/test_watch_progress.py -v` | `0` | **`36 passed`** (`14.56s`) | `PRAGMA foreign_keys=ON` |
| **P0-11 Recsys Suite** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_recommendation_explanations.py backend/tests/test_recommendation_engine.py backend/tests/test_recommendation_fixes.py backend/tests/test_recommendation_invariance.py backend/tests/test_mmr.py backend/tests/test_semantic_recommendations.py -v` | `0` | **`79 passed`** (`5.20s`) | Includes claim benchmark |
| **BE Isolation Check** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_movies.py backend/tests/test_recommendation_explanations.py -q` | `0` | **`56 passed`** (`4.89s`) | Confirms `test_movies.py` leak isolation |
| **Backend Complete Suite** | `backend/.venv/Scripts/python.exe -m pytest backend/tests/ -v` | `0` | **`636 passed, 2 skipped`** (`638`, `55.76s`) | `+18` passed vs FIN-04B (`2` skips = PG tests) |
| **Frontend Vitest Suite** | `npm run test:run` (`frontend`) | `0` | **`435 passed`** (`28` files, `6.84s`) | `+10` passed vs FIN-04B |
| **Frontend Lint / TSC / Build** | `npm run lint` / `npx tsc --noEmit` / `npm run build` | `0`/`0`/`0` | Clean (`build`: `329ms`) | Zero TS/ESLint errors |
| **TEC Doctor** | `backend/.venv/Scripts/python.exe -m test_center doctor` | `0` | Pass | All checks passed (`f22404e4ce49`) |
| **TEC `all-safe` Suite** | `backend/.venv/Scripts/python.exe -m test_center run --suite all-safe` | `0` | Pass (`tec-20261204-034432-f22404e`, `70.6s`) | BE `636/638`, FE `435/435`, `18` experiments |
| **TEC Self-Tests** | `backend/.venv/Scripts/python.exe -m pytest test_center/tests/ -v` | `0` | **`51 passed`** (`0.51s`) | Unchanged `51/51` |
