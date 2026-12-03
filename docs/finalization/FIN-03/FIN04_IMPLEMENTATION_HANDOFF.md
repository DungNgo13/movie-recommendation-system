# FIN-04 Implementation Handoff Specification (`P0-01`–`P0-12` + `FIN4-09`)

- **Document ID**: `FIN03-DOC-21`
- **Authorization Status**: **`PENDING`** *(FIN-03/FIN-03R strictly forbids editing application code, installing packages, or touching DBs. Wait for explicit FIN-04A authorization!)*
- **Source Scope Baseline**: [`CRITICAL_REMEDIATION_PLAN.md`](../FIN-02/CRITICAL_REMEDIATION_PLAN.md), [`remediation_backlog.csv`](../FIN-02/remediation_backlog.csv)

---

## 1. Eight Mandatory Technical Safeguards for FIN-04 Execution

1. **`P0-02` Option A Only**: Never use `Base.metadata.create_all() + alembic stamp head` to hide broken migrations. Reconstruct the exact 6 pre-`1780d0eefc59` baseline tables explicitly on a **verified empty database**, preserve all **8** historical applied migrations unchanged (`1780d0eefc59` → `b8a4e2c1d905` actual HEAD), run Alembic `upgrade head`, and abort loudly on partial/inconsistent schemas.
2. **`P0-04` `suspect` Lockout Guard**: Enforce `suspect=True` across login, token refresh, AND protected routes; implement verified unlock recovery (admin reset / email verification flow), non-enumerating responses, brute-force DoS protection on account locking, and structured audit log entries.
3. **`P0-05` JWT Purpose Separation**: Enforce explicit `purpose` claim validation (`access` vs `refresh` vs `change_password` vs `reset_password`) inside `get_current_user` and token consumers; invalidate stale active sessions upon password change.
4. **`P0-06` Atomic Single-Use Confirm**: Use single-use nonce/`jti` + atomic conditional SQL `UPDATE ... WHERE used_at IS NULL` so concurrent replay requests allow strictly `1` success and fail `>= 1` duplicates identically on **both SQLite and PostgreSQL** (no racy timestamp comparison).
5. **`P0-07` Rate Limiting & Trusted Proxy**: Sliding-window rate limits on auth/recovery endpoints with explicit trusted-proxy config for `X-Forwarded-For` handling plus deterministic `TestClient` rate-limit reset fixture for automated tests.
6. **`P0-12` Live R2 + `P0-10` Local HLS**: Require `>= 2` real video runs each on `F09A` (local) and `F09B` (live Cloudflare R2 direct upload -> `HeadObject` -> `video_source_resolver` -> FFmpeg local HLS -> verified empty `media/videos/tmp_sources/`), plus `HlsPlayer.test.tsx`, negative/CORS/expired tests, and keeping `F09B` safely guarded by `is_r2_configured()` so `F09A` stays independent.
7. **`P0-11` Grounded Explanations (`R2` Integer Rule)**: Both user-facing (`explainer.py`, `recommendationReason.ts`) and admin-facing (`explainer_admin.py`) explanations must preserve `user_profile.py` **`R2` integer rating semantics** (`1`–`5` star integer scale where explicit `1` or `2` stars suppress positive interaction weights from favorites and watch history for the same movie; positive ratings are `3, 4, 5` stars), synchronized cleanly across `en`/`vi` locales.
8. **`POST_BASELINE_ADDITION` (`FIN4-09`)**: Add `GET /api/v1/health` (DB `SELECT 1` probe), fix the `4` SQLite `ResourceWarning`s in `test_watch_progress.py`, and remove/consolidate duplicate `backend/tests/verify_live_*.py` scripts cleanly.

---

## 2. Detailed Task Specifications (All 14 Mandatory Handoff Fields)

Fields per task: `1. task_id` | `2. priority` | `3. origin_classification` | `4. owner_student` | `5. linked_defects_acs` | `6. affected_files` | `7. root_cause_and_scope` | `8. implementation_spec` | `9. technical_safeguards` | `10. compatibility_and_migration_risk` | `11. required_automated_tests` | `12. required_runtime_evidence` | `13. rollback_plan` | `14. handoff_status`

### `P0-01` — Fix `seed.py` Catalog Schema Fields
- **Priority / Origin / Owner**: `P0` | `BASELINE_DEFECT` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-01`, `AC-F02-001` | `backend/app/seed.py`
- **Root Cause & Spec**: `seed.py` references deprecated `poster_url`/`backdrop_url` causing `TypeError` on Movie ORM construction. Replace with `poster_path`/`backdrop_path` and ensure idempotent repeated execution.
- **Safeguards / Risk**: Low risk (CLI script only); verify no broken local asset strings.
- **Tests & Evidence**: New `backend/tests/test_seed.py` (fresh insert + re-run idempotency) + VPS clean seed log.
- **Rollback / Status**: `git revert backend/app/seed.py` | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-02` — Option A Clean DB Schema Bootstrap (`DEC-04`)
- **Priority / Origin / Owner**: `P0` | `BASELINE_DEFECT` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-02`, `AC-F02-001` | `backend/scripts/init_db.py`, `backend/alembic/env.py`
- **Root Cause & Spec**: Existing Alembic chain (`1780d0eefc59..b8a4e2c1d905`) performs `ALTER` operations assuming historical tables pre-exist, crashing empty PostgreSQL instances. Implement Option A bootstrap helper detecting truly empty DB -> creating historical base schema prior to `1780d0eefc59` -> running full Alembic chain to `head`.
- **Safeguards / Risk**: **Strictly reject** partial/inconsistent DBs (no `create_all() + stamp head`). High if run unguarded; preserve production/existing PG intact via emptiness pre-check + pre-upgrade `pg_dump`.
- **Tests & Evidence**: `test_db_bootstrap.py` testing: (a) empty SQLite/PG bootstrap -> `head`, (b) already-migrated no-op, (c) partial DB hard rejection; plus CI ephemeral PG job log.
- **Rollback / Status**: Revert bootstrap helper script; zero mutation to historical migration files | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-03` — Merge Duplicate `"favorites"` Locale Keys
- **Priority / Origin / Owner**: `P0` | `BASELINE_DEFECT` | `Ngô Đình Dũng` & `Nguyễn Thanh Hoàng`
- **Linked / Files**: `DEF-03`, `AC-F05-001` | `frontend/src/i18n/locales/en/movies.json`, `frontend/src/i18n/locales/vi/movies.json`
- **Root Cause & Spec**: Each locale file contains 3 separate top-level `"favorites"` keys, causing JS JSON parser last-wins shadowing of UI copy. Merge into one structured `"favorites"` object per file while preserving all needed keys.
- **Safeguards / Risk**: Ensure 100% key parity between EN and VI; preserve existing UI copy strings safely.
- **Tests & Evidence**: Automated Vitest duplicate-key AST/raw-text check + EN/VI parity check + `FavoritesPage.test.tsx`.
- **Rollback / Status**: `git revert frontend/src/i18n/locales/*/movies.json` | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-04` — Enforce `suspect` Account Lockout & Recovery (`DEC-05`)
- **Priority / Origin / Owner**: `P0` | `BASELINE_SECURITY_GAP` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-04 / SEC-01`, `AC-F01-002` | `backend/app/services/auth_service.py`, `backend/app/routers/auth.py`, `backend/app/routers/admin_users.py`
- **Root Cause & Spec**: Account `suspect` flag can be set after repeated failures but is not consistently enforced across login, refresh, and active JWT calls. Block `suspect` state everywhere until admin unlock or verified reset recovery.
- **Safeguards / Risk**: Non-enumerating responses, audit log entries, guard against unauthorized mass-lockout abuse (rate-limit paired with `P0-07`). Medium test impact if existing suites reuse failed logins without resetting.
- **Tests & Evidence**: Lockout trigger, active-JWT post-lockout `403`, refresh rejection, admin/reset recovery, concurrency tests.
- **Rollback / Status**: Feature-revert commit on `auth_service.py`/`auth.py` | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-05` — JWT Purpose Separation & Session Invalidation (`DEC-05`)
- **Priority / Origin / Owner**: `P0` | `BASELINE_SECURITY_GAP` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-05 / SEC-03`, `AC-F01-003` | `backend/app/core/security.py`, `backend/app/routers/auth.py`
- **Root Cause & Spec**: Tokens issued for specialized flows (e.g. `change_password`) lack strict `purpose` enforcement in `get_current_user` and remain accepted as session access tokens; password changes do not cleanly revoke prior sessions. Enforce `purpose == "access"` strictly for API auth + token version / `password_changed_at` cutover invalidating pre-change sessions.
- **Safeguards / Risk**: Forward-only Alembic migration if `token_version` column added; cleanly handle tokens lacking legacy `purpose` claims (require re-login cleanly).
- **Tests & Evidence**: Cross-purpose token rejection (`401`), post-password-change old token rejection, fresh login pass.
- **Rollback / Status**: Downgrade forward migration if any + revert security guard | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-06` — Atomic Single-Use Password-Change Confirmation (`DEC-05`)
- **Priority / Origin / Owner**: `P0` | `BASELINE_SECURITY_GAP` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-05 / SEC-03`, `AC-F01-003` | `backend/app/routers/auth.py`, `backend/app/services/auth_service.py`
- **Root Cause & Spec**: Non-atomic confirmation allows replay or race windows. Persist/check confirmation `jti`/token via atomic conditional SQL `UPDATE` (`rowcount == 1` succeeds; `rowcount == 0` rejects) working identically on SQLite and PostgreSQL.
- **Safeguards / Risk**: Strict forward-only schema migration if token table/column added; never use lossy timestamp compare only.
- **Tests & Evidence**: Sequential replay test + multi-thread/async concurrent confirmation test (`1` succeeds, concurrent `1` rejected).
- **Rollback / Status**: Revert confirm logic & downgrade forward migration if added | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-07` — Auth/Recovery Rate Limiting & Trusted Proxy Config (`DEC-05`)
- **Priority / Origin / Owner**: `P0` | `BASELINE_SECURITY_GAP` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-06 / SEC-02`, `AC-F01-004` | `backend/app/routers/auth.py`, `backend/app/core/config.py`
- **Root Cause & Spec**: Login/forgot-password/recovery lack brute-force rate limits. Add sliding-window limiter + explicit `TRUSTED_PROXY_IPS` config controlling `X-Forwarded-For` parsing behind VPS Nginx.
- **Safeguards / Risk**: Provide clean pytest fixture resetting limiter buckets between tests so `TestClient` suite does not flake.
- **Tests & Evidence**: `429` burst test + untrusted `X-Forwarded-For` spoofing resistance test.
- **Rollback / Status**: Disable rate-limit dependency cleanly | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-08` — 404 Movie Existence Guards (`ratings`, `favorites`, `watch_progress`)
- **Priority / Origin / Owner**: `P0` | `BASELINE_DEFECT` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-07`, `AC-F04-002`, `AC-F05-001`, `AC-F06-001` | `rating_service.py`, `favorite_service.py`, `history_service.py`
- **Root Cause & Spec**: Submitting non-existent valid UUID `movie_id` raises raw FK `IntegrityError` (`500`) on PostgreSQL; `rating_service` sits at `38%` coverage with `0` backend rating tests. Validate movie existence and raise HTTP `404` for direct requests while keeping guest sync tolerant of removed items.
- **Safeguards / Risk**: Check any existing tests passing dummy UUIDs without seeded `Movie` rows and fix fixtures cleanly.
- **Tests & Evidence**: New `backend/tests/test_ratings.py` + expanded `test_favorites.py` & `test_watch_progress.py`.
- **Rollback / Status**: Revert service existence checks | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-09` — Pin `backend/requirements.txt` Reproducibly
- **Priority / Origin / Owner**: `P0` | `BASELINE_DEFECT` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-14` | `backend/requirements.txt` (optional `requirements-ml.txt` split)
- **Root Cause & Spec**: Unpinned package versions cause non-reproducible CI/VPS installs and `pip-audit` noise. Export verified tested core dependencies with exact/compatible pins, keeping heavy optional research ML packages separate if unneeded on runtime VPS.
- **Safeguards / Risk**: Verify Linux `x86_64` wheel resolution cleanly in Ubuntu GitHub Actions runner before deploying.
- **Tests & Evidence**: Clean CI venv install + full `pytest` pass + `pip-audit`.
- **Rollback / Status**: Restore prior `requirements.txt` | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-10` — `HlsPlayer.tsx` Tests & Local `F09A` FFmpeg Runtime Proof (`DEC-06`)
- **Priority / Origin / Owner**: `P0` | `BASELINE_DEFECT_AND_GAP` | `Ngô Đình Dũng` & `Nguyễn Thanh Hoàng`
- **Linked / Files**: `DEF-08`, `AC-F09A-001`, `AC-F10-001` | `frontend/src/components/HlsPlayer.tsx`, `backend/app/services/hls_service.py`
- **Root Cause & Spec**: `HlsPlayer.tsx` has `0` automated tests and `F09A` FFmpeg transcode has never been proved runtime end-to-end. Create `HlsPlayer.test.tsx` (Vitest) and execute `>= 2` real local licensed MP4 -> FFmpeg (`master.m3u8` + variants, no upscale) -> browser quality switch/Auto ABR/resume playback tests.
- **Safeguards / Risk**: Require server FFmpeg/FFprobe binaries & `Hoàng`'s copyright rights log.
- **Tests & Evidence**: `HlsPlayer.test.tsx` pass (`>= 60%` player cov) + `2/2` local FFmpeg logs, manifests, browser captures.
- **Rollback / Status**: Keep `HlsPlayer.test.tsx`; isolate any playback defects cleanly | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-11` — Grounded User & Admin Recommendation Explanations (`DEC-07`)
- **Priority / Origin / Owner**: `P0` | `BASELINE_DEFECT` | `Ngô Đình Dũng`
- **Linked / Files**: `DEF-11`, `AC-F08-001`, `AC-F08-002` | `backend/app/services/recommendation/explainer.py`, `explainer_admin.py`, `frontend/src/utils/recommendationReason.ts`, `en/vi` locale files
- **Root Cause & Spec**: `explainer_admin.py` (L112–123) produces ungrounded tokens not strictly computed from profile overlap; user explanations are generic. Compute genuine intersection of candidate movie's genres/keywords/cast/director with **positive-only** user interactions (integer ratings `3, 4, 5` / favorite / completed watches, strictly applying **`R2`** so explicit `1` or `2` star integer ratings suppress positive weights for the same movie) and map accurately to localized EN/VI reason strings.
- **Safeguards / Risk**: Preserve clean fallback for zero-overlap & cold-start scenarios; never hallucinate attributes or redefine the `1`–`5` integer scale.
- **Tests & Evidence**: Grounded overlap unit assertions + negative-rating exclusion check + 5 scenario outputs + FE rendering test.
- **Rollback / Status**: Revert explainer modules & `recommendationReason.ts` | `READY_FOR_FIN04_UPON_APPROVAL`

### `P0-12` — Mandatory Live Cloudflare R2 -> HLS Verification Gate (`DEC-06`)
- **Priority / Origin / Owner**: `P0` | `OWNER_ADDED_SCOPE_GATE` (`DEC-06`) | `Ngô Đình Dũng` & `Nguyễn Thanh Hoàng`
- **Linked / Files**: `VERIFICATION_GAP`, `AC-F09B-001`, `AC-F09B-002` | `admin_uploads.py`, `upload_session_service.py`, `video_source_resolver.py`, `movie_source_service.py`, `upload_cleanup_service.py`, `R2DirectUpload.tsx`
- **Root Cause & Spec**: `F09B` (`R2 -> HeadObject -> tmp_sources resolver -> FFmpeg local HLS`) passed only mocked tests at `ee6b7f7`. Run `>= 2` live real videos via Cloudflare R2 presigned PUT -> `complete` -> `HeadObject` -> `video_source_resolver.py` -> FFmpeg local HLS -> browser playback/resume -> verify `tmp_sources/` cleaned cleanly in `finally`, plus negative checks (`missing object`, `expired/completed replay`, `non-admin 403`, `CORS`) and `cleanup_r2_uploads.py --dry-run`.
- **Safeguards / Risk**: Never expose R2 secret keys or live signed URLs in Git/logs (redact all signatures); keep `F09B` gated on `is_r2_configured()` so `F09A` stays unaffected if R2 is disabled.
- **Tests & Evidence**: Existing mocked tests + `2/2` redacted live R2 session logs, `HeadObject` verification, empty `tmp_sources` directory proof, playback screenshots.
- **Rollback / Status**: Keep `is_r2_configured()` gate safe; fallback operationally to `F09A` without breaking catalog | `READY_FOR_FIN04_UPON_APPROVAL`

### `FIN4-09` (`POST_BASELINE_ADDITION`) — `/api/v1/health`, Zero `ResourceWarning`s & Test Dir Hygiene
- **Priority / Origin / Owner**: `P1` | **`POST_BASELINE_ADDITION`** (`DEC-03` / FIN-01 Hygiene) | `Ngô Đình Dũng`
- **Linked / Files**: `AC-INFRA-001`, `AC-F06-001` | `backend/app/routers/health.py` (new), `backend/app/main.py`, `backend/tests/test_watch_progress.py`, stale duplicate `backend/tests/verify_live_*.py`
- **Root Cause & Spec**: VPS CI/CD monitoring requires a DB-aware `GET /api/v1/health` probe; `test_watch_progress.py` emits 4 SQLite unclosed `ResourceWarning`s; duplicate `verify_live_*.py` scripts sit redundantly in `backend/tests/`. Add `/api/v1/health` (returning `200`/`503` via `SELECT 1`), close SQLite sessions properly (`0` warnings), and remove/consolidate duplicate scripts cleanly.
- **Safeguards / Risk**: Keep `/health` non-authenticated, fast, and non-leaking (no DB DSN or secrets in JSON).
- **Tests & Evidence**: New `test_health.py` (`200` healthy + mocked DB error `503`), `pytest -W error::ResourceWarning test_watch_progress.py` clean.
- **Rollback / Status**: Revert `health.py` route registration | `READY_FOR_FIN04_UPON_APPROVAL`

---

## 3. Concrete FIN-04A Execution Plan (`P0-01`, `P0-02`, `P0-09`) — **`AUTHORIZATION = PENDING`**

> [!IMPORTANT]
> **Read-Only Code Inspection Completed (`2026-12-03`)**: Zero patches applied, zero packages installed, zero databases touched. Execution begins only after explicit **FIN-04A Authorization**.

### 3.1 `P0-01` — Fix `backend/app/seed.py` Catalog Field Mismatches
- **Inspected Source Findings**:
  - `backend/app/seed.py` L12–121 defines `12` sample movie dicts using `"poster_url"` and `"backdrop_url"`.
  - `backend/app/models/movie.py` L17–18 defines ORM columns **`poster_path`** and **`backdrop_path`** (so `Movie(**movie_data)` raises `TypeError: 'poster_url' is an invalid keyword argument for Movie`).
  - Minor formatting issue on L85 (`Spirited Away` extra indentation), and L148–150 catches `Exception` after `db.rollback()` without re-raising (masking seed failure).
- **Minimal Compatible Implementation Steps**:
  1. Rename `"poster_url"` → `"poster_path"` and `"backdrop_url"` → `"backdrop_path"` across all `12` `MOVIES` dicts in `backend/app/seed.py` (keeping existing TMDB CDN image paths unchanged as minimal data-preserving fix) and fix L85 indentation.
  2. Update `seed_movies(db: Session)` to return `tuple[int, int]` `(added_count, skipped_count)` (preserving existing signature `seed_movies(db)` compatibility) and re-raise exceptions after `db.rollback()`.
  3. Add `backend/tests/test_seed.py` running strictly against an **isolated SQLite temporary DB bootstrapped via `P0-02`** (zero production writes): verify `12` movies inserted with non-null `poster_path`/`backdrop_path` and verify repeat execution adds `0` duplicates (`added == 0, skipped == 12`, total `== 12`).

### 3.2 `P0-02` — Option A Clean DB Bootstrap (`backend/scripts/init_db.py` + `alembic/env.py`)
- **Verified 8-Revision Linear Alembic History (DO NOT EDIT ANY OF THESE FILES)**:
  1. `1780d0eefc59_initial_baseline.py` (`down_revision = None`) — runs `batch_alter_table` on 6 pre-existing tables (`admin_audit_logs`, `movies`, `ratings`, `user_favorites`, `users`, `watch_history`) + adds `ix_users_password_reset_token`.
  2. `87079e588ea0_add_cascade_deletes_and_indexes.py` — adds `ix_user_favorites_movie_id`, `ix_watch_history_movie_id`, and PG `ON DELETE CASCADE` FKs.
  3. `c3a1f7e9d042_add_source_license_fields.py` — adds 7 rights columns to `movies`.
  4. `d4b2e8f1a053_create_movie_assets_table.py` — creates `movie_assets` + `ix_movie_assets_movie_type`.
  5. `e5f3a1b2c7d8_add_vietnamese_display_metadata.py` — adds `title_vi`, `overview_vi`, `keyword_labels_vi` to `movies`.
  6. `f7c3d9a1b2e4_add_r2_upload_sessions.py` — adds `source_storage`, `source_object_key` to `movies` + creates `upload_sessions` (`uq_upload_sessions_object_key`, `ix_upload_sessions_movie_status`).
  7. `a1e5c7b9d3f2_add_upload_session_cleanup_tracking.py` — adds `object_deleted_at` + `ix_upload_sessions_status_expires` to `upload_sessions`.
  8. **`b8a4e2c1d905_add_metadata_enrichment_staging.py` (ACTUAL HEAD)** — adds `tmdb_id` (unique), `imdb_id`, `original_title`, `original_language`, `metadata_version` to `movies` + creates `metadata_enrichment_jobs`, `metadata_candidates`, `metadata_field_provenances`, `metadata_review_events`.
- **Exact Pre-Migration Baseline DDL (`PRE_1780_TABLES`)**:
  - Construct an isolated `sa.MetaData()` inside `backend/scripts/init_db.py` (using a clean helper function `build_pre_1780_metadata(dialect_name: str)`) matching **only** the `6` pre-`1780d0eefc59` tables (`users`, `movies`, `ratings`, `user_favorites`, `watch_history`, `admin_audit_logs`), excluding later columns/tables and excluding `ix_users_password_reset_token`, `ix_user_favorites_movie_id`, `ix_watch_history_movie_id`.
  - **PostgreSQL vs SQLite Dialect Compatibility**: `1780d0eefc59` runs `alter_column(..., type_=sa.UUID())` and `alter_column('is_completed', type_=sa.Boolean())` without a PostgreSQL `USING` clause. On PostgreSQL (`varchar`/`numeric` -> `UUID` fails without `USING`), `build_pre_1780_metadata("postgresql")` MUST define UUID columns as `sa.Uuid()` and `is_completed` as `sa.Boolean()` (`server_default=sa.text("false")`), while keeping explicit named FKs (`ratings_movie_id_fkey`, etc., matching `87079e588ea0` `drop_constraint`), unique constraints (`uq_user_movie`, `uq_user_movie_watch`, `uq_user_movie_rating`), and `ck_rating_range` (`rating >= 1 AND rating <= 5`).
  - Also update `backend/alembic/env.py` `load_dotenv()` to load explicit `Path(__file__).resolve().parent.parent / ".env"` so Alembic resolves `DATABASE_URL` identically regardless of CWD (`app/main.py` pattern).
- **Four-State Transaction-Safe Algorithm in `backend/scripts/init_db.py`**:
  1. **State A — Empty DB (`user_tables == set()`)**: Within an explicit engine transaction (`with engine.begin() as conn:`), create `PRE_1780_TABLES`; then invoke Alembic `command.upgrade(cfg, "head")` (`1780d0eefc59` → `b8a4e2c1d905`).
  2. **State B — Pre-Alembic Baseline DB (`user_tables == PRE_1780_TABLE_NAMES` and no `alembic_version`)**: Verify exact required baseline columns/constraints exist; run `command.upgrade(cfg, "head")` directly without recreating tables.
  3. **State C — Managed DB (`alembic_version` present with known revision)**: If at `b8a4e2c1d905`, safe no-op (`return "already_at_head"`); if behind `head`, run `command.upgrade(cfg, "head")`.
  4. **State D — Partial / Inconsistent Schema**: Any missing baseline table, unexpected stray tables without `alembic_version`, or unknown revision **raises `RuntimeError` loudly with non-zero exit** (never calls `create_all() + stamp head`).
- **Required Tests (`backend/tests/test_db_bootstrap.py`) & Backup/Rollback**:
  - Test fresh SQLite bootstrap -> verify `alembic_version == b8a4e2c1d905` -> run full **`sqlalchemy.inspect` schema parity comparison** against `Base.metadata` (all `12` tables, columns, foreign keys, unique constraints, `ck_rating_range` check constraint, indexes).
  - Test fresh PostgreSQL initialization (guarded cleanly on `TEST_POSTGRES_URL` env var; mandatory pass in CI ephemeral PG job).
  - Test existing pre-Alembic baseline DB upgrade preserving seeded data, existing head no-op safety, and partial/corrupt DB loud rejection + zero mutation.
  - **Backup & Rollback Rule**: Never connect to production DB in dev/CI; before any future production upgrade run `pg_dump -Fc`; rollback deletes/reverts `init_db.py` only (0 changes to the 8 migrations).

### 3.3 `P0-09` — Cross-Platform Dependency Reproducibility (`backend/requirements*.txt`)
- **Inspected Actual Imports (`backend/app`, `tests`, `scripts`) & Observed Environment**:
  - Host & `backend/.venv`: **`Python 3.14.3`**, Node **`v24.14.0`**, npm **`11.9.0`** (`frontend/package.json` already locked cleanly via `package-lock.json`).
  - Current `backend/requirements.txt` (`15` unpinned libs except `boto3==1.43.118`), whereas `.venv` holds `80+` packages incl. Windows/build artifacts (`colorama==0.4.6`, etc.).
- **Clean 3-File Split (No Blind `.venv` Freeze)**:
  1. `backend/requirements.txt` (**Core Runtime, 15 direct packages**, cross-platform pins compatible with Python `3.12` LTS VPS/CI & Windows `3.14`): `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `psycopg2-binary`, `pydantic[email]`, `alembic`, `bcrypt`, `python-jose[cryptography]`, `python-multipart`, `scikit-learn`, `numpy`, `python-dotenv`, `jinja2`, `boto3`, `httpx`.
  2. `backend/requirements-dev.txt` (**Dev/Test/QA**): `-r requirements.txt` plus pinned `pytest`, `pytest-cov`, `ruff`, `pip-audit`.
  3. `backend/requirements-research.txt` (**Optional Semantic / Evaluation Phase 8B–8E**): `-r requirements.txt` plus pinned `onnxruntime`, `tokenizers`, `huggingface-hub`, `PyYAML`, `certifi`, `tqdm`.
- **Verification Requirements (Only Upon FIN-04A Authorization)**:
  - Install `requirements.txt` + `requirements-dev.txt` in a **brand-new clean venv** (`0` leftover packages) -> verify `python -c "from app.main import app"` -> run `pytest` full suite (`>= 583` + new `test_seed.py` & `test_db_bootstrap.py`) -> verify optional `requirements-research.txt` imports (`onnxruntime`, `tokenizers`, `yaml`, `certifi`) -> document Ubuntu CI Python (`3.12`/`3.14`) wheel check.
- **Required Explicit Authorization for Next Turn**: Owner approval of **`FIN-04A` (`P0-01`, `P0-02`, `P0-09`)** strictly scoped to local isolated test DBs and clean test virtual environments (zero production DB, zero live R2/TMDB, zero deploy).
