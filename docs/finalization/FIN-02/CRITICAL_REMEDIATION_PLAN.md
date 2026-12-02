# Critical Remediation Plan (`P0-01` – `P0-12`) — MovSug Finalization (FIN-02 v1.1)

| Field | Value |
|---|---|
| **Document Status** | **`OWNER_APPROVED`** *(Specification Only — No Application Code Modified in FIN-02)* |
| **Target Execution Phase** | **FIN-04 (Product Stabilization)** *(requires separate implementation authorization)* |
| **Date** | `2026-12-02` (UTC+7) |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Added in v1.1** | Updated `P0-02` (DEC-04 Option A), `P0-04..07` (DEC-05 controls), and added **`P0-12`** (DEC-06 Mandatory R2 Live Gate) |

---

## P0-01: `seed.py` Model Field Mismatch (`Dũng`)
- **Defect Ref**: `DEF-01` (`backend/app/seed.py` L19–120 uses `poster_url`/`backdrop_url`; `Movie` uses `poster_path`/`backdrop_path`).
- **Proposed Remediation**: Update `MOVIES` dicts to `poster_path`/`backdrop_path` and verify idempotent seeding on SQLite/PostgreSQL.
- **Compatibility / Migration Risks**: Minimal (CLI only); no schema change.
- **Required Tests & Acceptance**: Add `backend/tests/test_seed.py`; `python -m app.seed` inserts 12 movies cleanly and skips duplicates on re-run.
- **Rollback**: `git revert seed.py`.

---

## P0-02: Fresh Database Alembic Bootstrap — Option A (`Dũng`)
- **Defect Ref**: `DEF-02` (`1780d0eefc59_initial_baseline.py` runs `batch_alter_table` without creating baseline tables).
- **Owner Decision (`DEC-04`)**: **Option A APPROVED**. Preserve all 8 existing applied Alembic migration files and historical revision identifiers unchanged.
- **Proposed Remediation**:
  1. Reconstruct the exact historical pre-`1780d0eefc59` baseline schema (initial 6 tables with original column types matching what `1780d0eefc59` expects to alter: `users`, `movies`, `ratings`, `user_favorites`, `watch_history`, `admin_audit_logs`) inside a dedicated database bootstrap utility (e.g., `backend/scripts/init_db.py`).
  2. Enforce pre-flight DB state detection:
     - **Verified empty DB** (`0` tables, no `alembic_version`) -> create historical baseline schema -> execute full `alembic upgrade head` (`1780d0eefc59` → `b8a4e2c1d905`) -> verify schema parity against SQLAlchemy `Base.metadata`.
     - **Existing DB at valid Alembic revision** -> skip baseline creation and run standard `alembic upgrade head` only.
     - **Partially initialized / inconsistent DB** -> fail fast with explicit diagnostic error (never silently overwrite).
  3. **Explicitly Prohibited**: Do NOT run `Base.metadata.create_all()` followed by `alembic stamp head` as a bypass for validating the real migration chain.
- **Compatibility / Migration Risks**: Zero risk to existing applied revisions (`1780d0eefc59`..`b8a4e2c1d905` remain bit-for-bit identical); must verify both SQLite and PostgreSQL dialect parity.
- **Required Tests & Acceptance**: Automated tests covering (a) fresh empty SQLite DB bootstrap + full upgrade + schema parity check, (b) already-migrated DB no-op safety, (c) partially initialized DB rejection.
- **Rollback**: Revert bootstrap helper script; migration files never modified.

---

## P0-03: Duplicate i18n Keys in `movies.json` (`Dũng` impl / `Hoàng` L10n check)
- **Defect Ref**: `DEF-03` (`en/movies.json` and `vi/movies.json` each define `"favorites"` 3 times: L36, L69, L96).
- **Proposed Remediation**: Consolidate all `"favorites"` keys into one non-duplicate JSON object per locale; verify all `t('movies:favorites.*')` usages.
- **Compatibility / Migration Risks**: Low; restored keys become active in UI. Zero schema impact.
- **Required Tests & Acceptance**: Vitest duplicate-key & EN/VI parity scan test + `FavoritesPage.test.tsx`.
- **Rollback**: `git revert` locale JSON files.

---

## P0-04: Suspect Account Enforcement & Recovery Policy (`Dũng`)
- **Defect Ref**: `DEF-04` / `SEC-01` (`auth_service.py` sets `status="suspect"` after 5 failed logins, never checked).
- **Owner Decision (`DEC-05`)**: Full enforcement across login, refresh, and protected routes + recovery via verified reset or authorized admin.
- **Proposed Remediation**:
  1. Block `user.status != "active"` (`suspect` or disabled) inside `authenticate_user()`, `/login`, `/refresh`, and `get_current_user()` (so existing JWTs cannot bypass lockout).
  2. Address **account enumeration**: return generic authentication/lockout behavior or safe error messaging without confirming whether unauthenticated emails exist on `/forgot-password`, and record `admin_audit_logs` / security events on lockout & recovery.
  3. Address **lockout abuse / DoS & concurrency**: pair counter updates with atomic SQL increment (`User.failed_login_attempts + 1`), trusted-proxy IP rate limiting (`P0-07`), and verified self-service recovery via `/forgot-password` -> `/reset-password` (or admin `force-reset-password` + audit log), which atomically resets `status="active"` and `failed_login_attempts=0`.
- **Compatibility / Migration Risks**: Low/Medium for tests triggering 5 failed logins; zero schema migration needed unless an explicit `locked_until` column is added later.
- **Required Tests & Acceptance**: Concurrent failure test, existing JWT blocked once suspect, `/refresh` blocked, recovery restores access, audit log created.
- **Rollback**: Revert status guards in `auth_service.py` / `auth.py`.

---

## P0-05: JWT Purpose Separation (`Dũng`)
- **Defect Ref**: `DEF-05` / `SEC-03` (`get_current_user()` accepts `change_password` tokens).
- **Owner Decision (`DEC-05`)**: Apply JWT purpose separation consistently across all authentication paths.
- **Proposed Remediation**: Embed explicit `"purpose": "access"` in `create_access_token()`, `"purpose": "change_password"` in password-change short-lived tokens, and enforce strict purpose validation inside `get_current_user()`, `/refresh`, and `/change-password-confirm` (rejecting any unexpected or mismatched `purpose`). Also update session invalidation checks (`last_password_change` vs `iat`) so tokens issued prior to a password change are invalidated.
- **Compatibility / Migration Risks**: Session tokens issued after upgrade carry `"purpose": "access"`; existing pre-upgrade sessions will be required to re-authenticate if `"purpose": "access"` is mandatory (acceptable for staging/VPS release). Zero DB migration.
- **Required Tests & Acceptance**: Cross-purpose tests (`change_password` JWT rejected on `/me` and `/refresh`; `access` JWT rejected on `/change-password-confirm`; pre-reset JWT invalidated after password reset/change).
- **Rollback**: Revert claim enforcement in `security.py` / `auth.py`.

---

## P0-06: Atomic Single-Use Password-Change Confirmation (`Dũng`)
- **Defect Ref**: `DEF-05` / `SEC-03` (`change-password-confirm` can be replayed within 15 min).
- **Owner Decision (`DEC-05`)**: Must be **atomic under concurrent requests**; do NOT rely solely on non-atomic timestamp comparison.
- **Proposed Remediation**: Include a unique nonce (`jti`) in `create_short_lived_token()` (or store single-use confirmation token hash / `consumed_jti` / version counter) and perform an **atomic conditional SQL `UPDATE`** (e.g., `UPDATE users SET password_hash = :new_hash, last_password_change = :now, ... WHERE id = :uid AND ...` checking `rowcount == 1`, or single-use nonce table/column cleared atomically in the transaction with `SELECT ... FOR UPDATE` / conditional `UPDATE`). Because `rowcount == 1` succeeds for only one concurrent transaction, duplicate/concurrent replays cleanly fail with HTTP `400`.
- **Compatibility / Migration Risks**: If using a new column (e.g., `password_change_nonce` or `password_version`), requires a clean forward Alembic migration appended after `b8a4e2c1d905` (applied via `alembic upgrade head`); zero alteration to historical migrations.
- **Required Tests & Acceptance**: Sequential replay test + concurrent confirmation test asserting exactly one succeeds and the second fails cleanly.
- **Rollback**: Downgrade new forward migration (if added) and revert `auth.py`/`auth_service.py`.

---

## P0-07: Auth Rate Limiting & Trusted Proxy Configuration (`Dũng`)
- **Defect Ref**: `DEF-06` / `SEC-02`.
- **Owner Decision (`DEC-05`)**: Apply rate limiting on authentication and recovery endpoints with trusted-proxy consideration.
- **Proposed Remediation**: Enforce configurable sliding-window rate limits per client IP/account on `/login`, `/register`, `/forgot-password`, `/reset-password`, `/change-password-request`, `/change-password-confirm` (`HTTP 429`). Configure `_extract_client_ip()` to honor `X-Forwarded-For` / `X-Real-IP` **only** when `request.client.host` is a configured trusted proxy (`TRUSTED_PROXIES`, defaulting to localhost `127.0.0.1,::1` behind Nginx), preventing header spoofing.
- **Compatibility / Migration Risks**: Pytest suites sharing `TestClient` need per-test limiter reset fixture; no DB migration.
- **Required Tests & Acceptance**: Burst test returns `429`; spoofed `X-Forwarded-For` from untrusted IP ignored; normal suite unaffected.
- **Rollback**: Disable/remove rate-limit dependency.

---

## P0-08: Invalid `movie_id` Handling (`Dũng`)
- **Defect Ref**: `DEF-07` (`upsert_rating`, `add_favorite`, `save_watch_progress` omit movie existence check).
- **Proposed Remediation**: Return HTTP `404` when `movie_id` is absent in `movies`, while keeping `merge_guest_favorites()` and `merge_guest_history()` safely skipping deleted/nonexistent movie IDs.
- **Compatibility / Migration Risks**: Check existing tests in `test_favorites.py` & `test_watch_progress.py` for synthetic UUID fixtures; zero DB migration.
- **Required Tests & Acceptance**: New `backend/tests/test_ratings.py` + `404` checks in `test_favorites.py` & `test_watch_progress.py`.
- **Rollback**: Revert existence check.

---

## P0-09: Reproducible Dependency Installation (`Dũng`)
- **Defect Ref**: `DEF-14` (`backend/requirements.txt` has 14/15 unpinned packages and omits optional ML/test packages).
- **Proposed Remediation**: Pin tested core runtime/test dependencies in `backend/requirements.txt` and extract optional ML/dev packages (`onnxruntime`, `huggingface_hub`, `tokenizers`, `ruff`, `bandit`, `pip-audit`) cleanly.
- **Compatibility / Migration Risks**: Verify Linux CI (`ubuntu-latest`) & Windows wheel resolution. Zero migration impact.
- **Required Tests & Acceptance**: Clean venv install + full pytest execution passes.
- **Rollback**: Restore `requirements.txt`.

---

## P0-10: Real FFmpeg & Browser HLS Verification (`F09A` + `F10`) (`Dũng` & `Hoàng`)
- **Defect Ref**: `DEF-08` (real local FFmpeg transcoding & browser HLS playback unverified; `HlsPlayer.tsx` has 0 tests).
- **Proposed Remediation**: Implement `HlsPlayer.test.tsx` in Vitest AND execute real end-to-end verification of **`>= 2` licensed/public-domain MP4 videos** through `F09A` (upload -> FFmpeg encode -> `master.m3u8` + variants -> browser playback -> manual quality switch -> Auto ABR -> Continue Watching resume + error/cancel/restart recovery).
- **Compatibility / Migration Risks**: CI stays mocked; real runtime check runs in local/VPS environment with `ffmpeg`/`ffprobe`.
- **Required Tests & Acceptance**: `HlsPlayer.test.tsx` passes + 2/2 local runtime video evidence logs archived.
- **Rollback**: Test/verification artifacts only unless FFmpeg/player defect is uncovered.

---

## P0-11: Grounded Recommendation Explanations (`Dũng`)
- **Defect Ref**: `DEF-11` (`explainer_admin.py` emits all genres/cast as matched without overlap; `explainer.py` is generic).
- **Owner Decision (`DEC-07`)**: Grounded user-facing explanations are **`MUST`**.
- **Proposed Remediation**: Compute exact set intersections between recommended movie attributes (`genres`, `director`, `cast`, `keywords`) and user's positive interacted movies (`weight > 0`, excluding `1–2★` disliked films) in both `explainer.py` (user-facing) and `explainer_admin.py`, preserving EN/VI i18n compatibility (`recommendationReason.ts` + locale files).
- **Compatibility / Migration Risks**: Update `recommendationReason.ts` & `recommendation.json` locales synchronously if reason formats expand. Zero DB migration.
- **Required Tests & Acceptance**: 100% of claimed matched factors trace to positive interactions; disliked `1–2★` movies excluded; 5 controlled user-profile scenarios pass.
- **Rollback**: Revert `explainer*.py` and locale keys.

---

## P0-12 (NEW — Added per `DEC-06`): Cloudflare R2 Live End-to-End Verification Gate (`Dũng` & `Hoàng`)
- **Classification**: **`VERIFICATION_GAP`** *(unless live execution uncovers a source-code defect, in which case the uncovered defect is logged and fixed in FIN-04)*.
- **Affected Source Files**: [admin_uploads.py](../../../backend/app/routers/admin_uploads.py), [upload_session_service.py](../../../backend/app/services/upload_session_service.py), [r2_storage_service.py](../../../backend/app/services/r2_storage_service.py), [video_source_resolver.py](../../../backend/app/services/video_source_resolver.py), [movie_source_service.py](../../../backend/app/services/movie_source_service.py), [upload_cleanup_service.py](../../../backend/app/services/upload_cleanup_service.py), [R2DirectUpload.tsx](../../../frontend/src/components/admin/R2DirectUpload.tsx).
- **Proposed Verification & Remediation Gate (FIN-04)**:
  1. Verify R2 bucket CORS configuration for browser `PUT` from local & `https://tltn.laetus.io.vn` origins.
  2. Execute **`>= 2` real licensed/public-domain video uploads** end-to-end via `F09B`: session creation -> presigned PUT -> real Cloudflare R2 upload -> `HeadObject` completion check -> `resolve_video_source()` download + verified temp cleanup -> FFmpeg multi-quality HLS encode -> `F10` browser playback (quality switch, Auto ABR, Continue Watching).
  3. Execute negative/security runtime checks: missing/mismatched size object failure, expired session cleanup, unauthorized access blocked, zero R2 permanent secrets exposed to client.
  4. Resolve any real R2 integration defects discovered (e.g., CORS headers, large-file timeout, boto3/TLS errors).
- **Compatibility / Migration Risks**: Requires valid non-production/authorized R2 bucket credentials in server `.env`; zero DB schema change (`upload_sessions` already migrated at `a1e5c7b9d3f2`).
- **Required Evidence**: Real R2 execution logs (redacted of tokens/presigned URLs), >=2 video sample records + rights proof, `master.m3u8` + browser playback evidence.
- **Rollback**: Keep `F09B` code isolated behind `is_r2_configured()` check; `F09A` remains unaffected.
