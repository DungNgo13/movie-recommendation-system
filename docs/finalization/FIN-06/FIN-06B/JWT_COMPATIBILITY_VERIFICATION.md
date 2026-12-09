# FIN-06B-R2 JWT Compatibility & Security Regression Verification

| Field | Value |
|---|---|
| **Authorization** | `AUTH-FIN06BR2-JWT-20261207` |
| **Core Module** | [backend/app/core/security.py](../../../../backend/app/core/security.py) |
| **Token Consumers** | [backend/app/routers/auth.py](../../../../backend/app/routers/auth.py), [backend/app/services/auth_service.py](../../../../backend/app/services/auth_service.py) |
| **Compatibility Fixture Store** | [backend/tests/fixtures/python_jose_compat_fixtures.json](../../../../backend/tests/fixtures/python_jose_compat_fixtures.json) |
| **Dedicated Regression Suite** | [backend/tests/test_jwt_compatibility.py](../../../../backend/tests/test_jwt_compatibility.py) |
| **Algorithm Policy** | Strict symmetric `HS256` only (`ALGORITHM = "HS256"` — unchanged) |

---

## 1. Repository-Wide JWT Usage Inventory (Pre- & Post-Migration)

| Layer | File | Usage Before (`python-jose==3.5.0`) | Usage After (`PyJWT==2.15.1`) | Notes |
|---|---|---|---|---|
| **Core Security** | [backend/app/core/security.py](../../../../backend/app/core/security.py) | `from jose import jwt, JWTError` (`jwt.encode` L53/L91, `jwt.decode` L59) | `import jwt`, `from jwt import PyJWTError` (`jwt.encode`, explicit hardened `jwt.decode` options) | Sole runtime JWT library import in entire codebase |
| **Auth Router** | [backend/app/routers/auth.py](../../../../backend/app/routers/auth.py) | Calls `create_access_token`, `decode_jwt_raw` | **Unchanged** (consumes `security.py` helpers only) | Enforces `purpose == "access"`, `sub`, `iat`, `ver`, `enforce_active_account`, `purpose == "change_password"`, `jti` |
| **Auth Service** | [backend/app/services/auth_service.py](../../../../backend/app/services/auth_service.py) | Calls `create_short_lived_token`; reset tokens are 64-hex DB strings (`secrets.token_hex(32)`) | **Unchanged** (`create_short_lived_token`; reset remains opaque DB token) | Password reset behavior & single-use PG concurrency locks untouched |
| **Test Files** | `test_auth.py`, `test_auth_security.py`, `test_postgres_integration.py` | `from jose import jwt` | `import jwt` | Pure test helper token inspection/minting |
| **Compatibility Suite** | `test_jwt_compatibility.py` | *(New in FIN-06B-R2)* | Reassembles split pre-recorded `python-jose==3.5.0` fixtures + PyJWT 2.15.1 negative matrix | Zero runtime/dev dependency on `python-jose` |

---

## 2. Behavioral & Claim-Validation Comparison (`python-jose` vs `PyJWT 2.15.1`)

| Verification Aspect | `python-jose 3.5.0` Prior Contract | `PyJWT 2.15.1` Hardened Contract (`security.py:67-93`) | Session Compatibility Outcome |
|---|---|---|---|
| **Empty / non-str token input** | Raised `JWTError` | Explicit pre-guard `if not isinstance(token, str) or not token: return None` | Preserved (`401 auth_invalid_token`) |
| **Signing algorithm** | `algorithms=["HS256"]` | `algorithms=[ALGORITHM]` (`["HS256"]`); header `alg=none`, `HS384`, `HS512`, `RS256` rejected via `InvalidAlgorithmError` | Preserved (`401 auth_invalid_token`) |
| **Required claims (`exp`, `iat`)** | `exp` verified if present; `auth.py` checked `iat` manually | `options={"verify_signature": True, "verify_exp": True, "verify_nbf": True, "verify_iat": True, "require": ["exp", "iat"]}` + explicit `bool` guard on `exp`/`iat` | Fail-closed (`401 auth_invalid_token`); all active MovSug tokens include `exp` & `iat` |
| **Subject (`sub`) validation** | Any JSON value decoded; `auth.py` checked truthiness | `PyJWT 2.15.1` raises `InvalidSubjectError` on non-str `sub`; `auth.py` still rejects empty `""` / missing `sub` | Fail-closed (`401 auth_invalid_token`); MovSug always sets `sub=str(user.id)` |
| **Timestamp precision** | `datetime` / `int` epoch | `datetime.now(timezone.utc)` (`int` epoch on wire) verified identically for both libraries | **100% interoperable** with active `python-jose` sessions |
| **Exception mapping** | `except JWTError: return None` | `except PyJWTError: return None` (covers `ExpiredSignatureError`, `InvalidSignatureError`, `DecodeError`, `InvalidAlgorithmError`, `MissingRequiredClaimError`, `InvalidSubjectError`, `ImmatureSignatureError`, `InvalidIssuedAtError`) | Preserved structured HTTP error codes (`CodedHTTPException`) |

> [!IMPORTANT]
> **Session Compatibility Policy**: Active valid HS256 `access` and `change_password` tokens previously minted by `python-jose==3.5.0` remain **fully compatible** after deployment without forcing a global session invalidation. Only tokens violating `require=["exp", "iat"]` or non-string `sub` are rejected (MovSug `create_access_token` and `create_short_lived_token` always emitted `exp`, `iat`, and string `sub`).

---

## 3. Pre-Removal `python-jose==3.5.0` Fixture Provenance

Captured BEFORE removing `python-jose==3.5.0` using an isolated test secret (`isolated_hmac_digest_prefix = "a3967d244ea29951"`, test user UUID `a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d` with hex letters to avoid SQLite numeric type coercion). Tokens are stored with split segments (`header_b64`, `payload_b64`, `signature_b64`) plus full-token `sha256` so secret scanning (`gitleaks`) confirms `0` leaks while runtime tests reconstruct `".".join([...])` and assert exact SHA-256 integrity:

| Fixture Name | Full Token SHA-256 | Verified Outcome Under `PyJWT 2.15.1` |
|---|---|---|
| `valid_access` | Reassembled & verified in `test_python_jose_compat_valid_access_and_refresh_preserved` | `200 OK` on `/api/v1/auth/me` & `/api/v1/auth/refresh`; re-minted token accepted; revoked (`401 auth_session_revoked`) once `token_version` increments |
| `valid_change_password` | Reassembled & verified in `test_python_jose_compat_change_password_and_negative_fixtures` | `200 OK` on `/api/v1/auth/change-password-confirm`, increments `token_version -> 1`, revokes pre-existing `valid_access` |
| `expired_access`, `wrong_key_signature`, `tampered_signature`, `invalid_iat_string` | Reassembled & verified | `decode_jwt_raw` returns `None` -> `401 auth_invalid_token` |
| `wrong_purpose_access`, `missing_purpose_legacy` | Reassembled & verified | `decode_access_token` returns `None` -> `401 auth_invalid_token_purpose` |
| `invalid_sub_empty` | Reassembled & verified | `401 auth_invalid_token` |
| `wrong_version_access` | Reassembled & verified | `401 auth_session_revoked` |

---

## 4. 26 Security Regression Matrix Coverage

| # | Requirement | Automated Test Reference | Verified Outcome |
|---:|---|---|---|
| 1 | Valid HS256 access token | `test_auth.py::test_login_success`, `test_get_me_success` | **PASS** |
| 2 | Valid token compatibility (old `python-jose` -> `PyJWT`) | `test_jwt_compatibility.py::test_python_jose_compat_valid_access_and_refresh_preserved`, `..._change_password_...` | **PASS** |
| 3 | Expired access token | `test_auth.py::test_expired_token`, `test_jwt_compatibility.py` (`expired_access` fixture) | **PASS** |
| 4 | Malformed token | `test_auth.py::test_invalid_token`, `test_jwt_compatibility.py` (empty / 1-part / 2-part / bad b64) | **PASS** |
| 5 | Invalid signature | `test_auth_security.py::test_p005_...`, `test_jwt_compatibility.py` (`wrong_key_signature`, `tampered_signature`) | **PASS** |
| 6 | Unsupported algorithm (`HS384`, `HS512`, forged `RS256`) | `test_jwt_compatibility.py::test_pyjwt_rejects_alg_none_unsupported_algorithms_and_malformed_tokens` | **PASS** |
| 7 | Algorithm `none` rejection (unsigned & non-empty sig) | `test_jwt_compatibility.py::test_pyjwt_rejects_alg_none_unsupported_algorithms_and_malformed_tokens` | **PASS** |
| 8 | Missing required claims (`exp`, `iat`, `sub`, `ver`) | `test_jwt_compatibility.py::test_pyjwt_rejects_missing_and_invalid_claims_and_future_nbf` | **PASS** |
| 9 | Invalid subject (`""`, numeric `sub`, nonexistent UUID) | `test_jwt_compatibility.py` + `test_auth_security.py` (`nonexistent_sub`) | **PASS** |
| 10 | Invalid `iat` (`str`, `bool`) & `exp` (`bool`) / future `nbf` | `test_jwt_compatibility.py::test_pyjwt_rejects_missing_and_invalid_claims_and_future_nbf` | **PASS** |
| 11 | Access-token purpose enforcement | `test_auth_security.py::test_p005_jwt_purpose_separation_and_no_secret_in_change_token` | **PASS** |
| 12 | Password-change-token purpose enforcement | `test_auth_security.py`, `test_user_profile.py::TestChangePasswordConfirm` | **PASS** |
| 13 | Password-reset opaque token enforcement | `test_auth_security.py`, `test_jwt_compatibility.py::test_account_status_disabled_suspect_rbac_and_reset_token_isolation` | **PASS** |
| 14 | Cross-purpose token rejection | `test_auth_security.py`, `test_jwt_compatibility.py` | **PASS** |
| 15 | Token-version mismatch | `test_auth_security.py`, `test_jwt_compatibility.py` (`wrong_version_access`) | **PASS** |
| 16 | Revoked existing access token | `test_jwt_compatibility.py` (old `python-jose` token fails with `401 auth_session_revoked` after confirm), `test_auth_security.py` | **PASS** |
| 17 | Suspect account enforcement | `test_auth_security.py`, `test_jwt_compatibility.py` (`403 auth_account_suspect`) | **PASS** |
| 18 | Disabled account behavior | `test_jwt_compatibility.py::test_account_status_disabled_suspect_rbac_and_reset_token_isolation` (`403 auth_account_inactive`) | **PASS** |
| 19 | RBAC (`admin` vs `user`) | `test_admin_users.py`, `test_auth_security.py`, `test_jwt_compatibility.py` (`403` vs `200`) | **PASS** |
| 20 | Password-change confirmation single-use behavior | `test_auth_security.py::test_p006_single_use_replay_tamper_wrong_user_and_superseded_invalidation` | **PASS** |
| 21 | Password-change replay rejection | `test_auth_security.py::test_p006_single_use_...`, `test_postgres_integration.py` | **PASS** |
| 22 | Concurrent password-change confirmation | `test_auth_security.py` (`SQLite Barrier(4)`) + `test_postgres_integration.py` (`PG 16 Barrier(4)` & `test_p006_concurrent_confirmations_postgresql`) | **PASS (`21/21 PG`)** |
| 23 | Failed-login lockout concurrency | `test_auth_security.py::test_p004_concurrent_failed_logins_do_not_lose_counter_updates` + `test_postgres_integration.py` | **PASS (`21/21 PG`)** |
| 24 | Stale successful-login state regression (`DEF-PG-RACE-04`) | `test_auth_security.py::test_p004_stale_login_*` + `test_postgres_integration.py::test_postgres_race04_*` | **PASS (`21/21 PG`)** |
| 25 | Password reset and admin recovery token revocation | `test_auth_security.py`, `test_postgres_integration.py::test_postgres_unlock_reset_and_cross_op_revocation` | **PASS (`21/21 PG`)** |
| 26 | Existing authentication error contract (`detail` + `code`) | `test_jwt_compatibility.py`, `test_auth_security.py`, `test_auth.py` | **PASS** |
