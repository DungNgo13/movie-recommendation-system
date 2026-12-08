# FIN-06B Security Exception Review & Closure Register

| Field | Value |
|---|---|
| **FIN-06B-R1 Authorization** | `AUTH-FIN06BR1-FIN03R-20261207` (Authorizes investigation & proposal ONLY; **NO automatic acceptance**) |
| **FIN-06B-R2 Authorization** | `AUTH-FIN06BR2-JWT-20261207` (Authorizes `python-jose -> PyJWT==2.15.1` remediation; **exceptions NEVER approved**) |
| **Security Acceptance Status** | **`CLOSED_BY_DEPENDENCY_REMOVAL`** *(transitioned from `BLOCKED_OWNER_DECISION` after actual removal + clean `pip-audit` = `0` in Run `48022331843`)* |
| **Package Registries / Audit Source** | Fresh `pip-audit 2.10.1 --desc on` (`PYSEC` / OSV / `GHSA` advisory records) |
| **Post-FIN-06B-R2 Runtime Vulnerabilities** | **`0` vulnerabilities** (`No known vulnerabilities found`, exit `0` — zero suppressions) |
| **Historical Exception Records** | `2` (`EXP-FIN06B-01`, `EXP-FIN06B-02`) — both **`CLOSED_BY_DEPENDENCY_REMOVAL`** *(NEVER marked `APPROVED`)* |

> [!IMPORTANT]
> Per Section 6 of `AUTH-FIN06BR1-FIN03R-20261207` and Section 11 of `AUTH-FIN06BR2-JWT-20261207`, CI workflow [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml) executes `pip-audit -r backend/requirements.txt --desc on` **without any allowlist suppression**. Under `FIN-06B-R1` (`83007192`, `bb69d3cc`), Step 12 failed transparently (`BLOCKED_OWNER_DECISION`). Under `FIN-06B-R2` (`AUTH-FIN06BR2-JWT-20261207`, implementation SHA `1adb825f42822a86373255b074ab204f06f5f4d3`), migrating [security.py](../../../../backend/app/core/security.py) and [requirements.txt](../../../../backend/requirements.txt) from `python-jose[cryptography]==3.5.0` to `PyJWT==2.15.1` removed both `python-jose` and transitive `ecdsa` completely, causing CI Run [`48022331843`](https://github.com/DungNgo13/movie-recommendation-system/actions/runs/48022331843) Step 12 to exit `0` with `No known vulnerabilities found`.

---

## 1. Concise Closure Register (Prior Failed Baseline Preserved)

| Exception ID | Package & Version | Primary Advisory ID | Aliases | Upstream Fix | Closure Resolution (`FIN-06B-R2`) | Exception Approved? | Final Status |
|---|---|---|---|---|---|---|---|
| **`EXP-FIN06B-01`** | `python-jose==3.5.0` *(removed)* | `PYSEC-2026-4298` | `CVE-2026-85394`, `GHSA-3qf3-8w2g-rqmx` | **None** (`fix_versions=[]`) | Replaced by `PyJWT==2.15.1` (`HS256`-only, no `[crypto]`) in `1adb825f`; verified absent in clean runtime/dev/research venvs & `pip-audit` `0` in Run `48022331843` | **NO** | **`CLOSED_BY_DEPENDENCY_REMOVAL`** |
| **`EXP-FIN06B-02`** | `ecdsa==0.19.2` *(removed)* | `PYSEC-2026-1325` | `CVE-2024-23342`, `GHSA-wj6h-64fc-37mp` | **None** (`fix_versions=[]`) | Transitive dependency removed along with `python-jose==3.5.0`; verified absent across all manifests, clean venvs, & `pip-audit` `0` in Run `48022331843` | **NO** | **`CLOSED_BY_DEPENDENCY_REMOVAL`** |

---

## 2. Detailed Individual Exception Records (16 Mandatory Fields)

### Exception Record 1 — `EXP-FIN06B-01`

| Field | Record Value |
|---|---|
| **Exception ID** | `EXP-FIN06B-01` |
| **Exact advisory ID** | `PYSEC-2026-4298` *(pip-audit OSV primary ID)* |
| **Aliases** | `CVE-2026-85394`, `GHSA-3qf3-8w2g-rqmx` *(incomplete fix follow-on to `CVE-2024-33663`)* |
| **Package** | `python-jose` |
| **Exact affected version** | `3.5.0` (pinned in [backend/requirements.txt](../../../../backend/requirements.txt)) |
| **Runtime or development dependency** | **Direct runtime dependency** (`backend/requirements.txt`, also inherited by `requirements-dev.txt`) |
| **Vulnerability description** | `python-jose <= 3.5.0` fails to reject unarmored DER-encoded asymmetric public keys passed to HMAC initialization, potentially allowing attackers holding a service's RSA/EC public key to forge `HS256` tokens when algorithm checks are permissive (`pip-audit --desc on`). |
| **Applicability analysis** | Attack prerequisites require: (1) an asymmetric public key exposed by the service, AND (2) `jwt.decode` accepting `HS256` with an asymmetric key or unpinned algorithm list. MovSug uses symmetric high-entropy secret `SECRET_KEY` exclusively (`ALGORITHM = "HS256"`), holds **no RSA/ECDSA keypair** and exposes **no JWKS/public-key endpoint**. Not practically exploitable under current config, though risky as residual architecture debt (`python-jose` is effectively unmaintained since `3.5.0`). |
| **Actual code references** | [security.py:5](../../../../backend/app/core/security.py#L5) (`from jose import jwt, JWTError`), [security.py:19](../../../../backend/app/core/security.py#L19) (`ALGORITHM = "HS256"`), [security.py:53](../../../../backend/app/core/security.py#L53) (`create_access_token`), [security.py:59](../../../../backend/app/core/security.py#L59) (`jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])`), [security.py:91](../../../../backend/app/core/security.py#L91) (`create_short_lived_token`); consumers: [auth.py](../../../../backend/app/routers/auth.py#L80-L150) (`get_current_user` checking `purpose`, `ver`, `status`), `change_password_confirm` (`purpose == "change_password"`), [auth_service.py](../../../../backend/app/services/auth_service.py) (`reset_password`). |
| **Existing mitigation** | 1) Strict `algorithms=["HS256"]` allowlist at sole `jwt.decode()` entrypoint (`security.py:59`); 2) Symmetric-only non-empty `SECRET_KEY` fail-closed at startup (`security.py:12-18`); 3) Strict `purpose` check (`access` vs `change_password` vs `reset_password`), `token_version`, DB `status == "active"`, and single-use nonce consumption. |
| **Regression evidence** | Offline suite `tec-20261207-062547-f4c1314`: `test_auth.py` (`20`), `test_auth_security.py` (`12` local + PG suite), `test_auth_rate_limit.py` (`8`) — all passed (`0` failures); live PG 16 concurrency suite (`21/21` in Run `47657243071`). |
| **Residual risk** | **Medium-Low (Architectural Debt)** — Any future accidental introduction of RS256 public keys alongside permissive HS256 secret loading would recreate exposure; no upstream fix version exists in `python-jose`. |
| **Proposed expiration date** | **`2026-12-28`** *(short review window prior to thesis freeze `12-31`, extendable only to `2027-01-31` if owner defers `PyJWT` migration until post-defense)* |
| **Review trigger** | Any change to JWT algorithms/key types, any new `python-jose` advisory, or owner authorization to replace `python-jose` with maintained `PyJWT` + `cryptography`. |
| **Recommended remediation** | Keep scoped temporary exception ONLY with explicit owner sign-off, OR authorize a dedicated PR migrating [security.py](../../../../backend/app/core/security.py) from `python-jose` to `PyJWT` (`pyjwt`), which eliminates **both** `EXP-FIN06B-01` and `EXP-FIN06B-02` simultaneously. |
| **Owner decision** | **`CLOSED_BY_DEPENDENCY_REMOVAL`** *(Never `APPROVED`; `python-jose==3.5.0` removed under `AUTH-FIN06BR2-JWT-20261207` on `1adb825f`, fresh `pip-audit` = `0`)* |

---

### Exception Record 2 — `EXP-FIN06B-02`

| Field | Record Value |
|---|---|
| **Exception ID** | `EXP-FIN06B-02` |
| **Exact advisory ID** | `PYSEC-2026-1325` *(reported twice in pip-audit JSON across overlapping OSV/NVD mappings)* |
| **Aliases** | `CVE-2024-23342`, `GHSA-wj6h-64fc-37mp` |
| **Package** | `ecdsa` |
| **Exact affected version** | `0.19.2` (transitive dependency pulled by `python-jose==3.5.0`) |
| **Runtime or development dependency** | **Transitive runtime dependency** (not directly imported anywhere in MovSug `backend/app/`) |
| **Vulnerability description** | `python-ecdsa` is vulnerable to Minerva timing side-channel attacks on the P-256 curve via `ecdsa.SigningKey.sign_digest()`, potentially leaking signing nonces and recovering ECDSA private keys during repeated signature generation (`pip-audit --desc on`). Signature verification is unaffected. Upstream maintainers consider side-channel hardening out of scope (`no planned fix`). |
| **Applicability analysis** | Inspected every Python file under `backend/app/`: **`0` direct imports or calls to `ecdsa`**. Inside `security.py:19,53,59,91`, `python-jose` executes only `HMAC-SHA256` (`HS256`) using Python standard-library `hmac`/`hashlib`, never invoking `ecdsa.SigningKey.sign_digest()` or `ECDH`. Attack vector is **not reachable** under current `HS256` configuration. |
| **Actual code references** | [security.py:5,19,53,59,91](../../../../backend/app/core/security.py#L5) (confirms `ALGORITHM = "HS256"` for all `jwt.encode` & `jwt.decode` calls); repository search across `backend/app/**/*.py` returns `0` references to `ecdsa` or `ES256`/`ES384`/`ES512`. |
| **Existing mitigation** | Exclusive symmetric `HS256` signing (`ALGORITHM = "HS256"`), zero ECDSA keys configured or parsed (`algorithms=["HS256"]`). |
| **Regression evidence** | Confirmed `0` `ecdsa` matches via source grep + `test_auth*.py` regression (`40` local tests passing). |
| **Residual risk** | **Low** (dormant transitive dependency; exposed only if asymmetric `ES256` signing keys were newly added in future). |
| **Proposed expiration date** | **`2026-12-28`** *(coupled to `EXP-FIN06B-01`; immediately resolved if `python-jose` is replaced by `PyJWT`)* |
| **Review trigger** | Any future use of `ES*` JWT algorithms or owner authorization to remove `python-jose`. |
| **Recommended remediation** | Approve scoped temporary exception for `ecdsa==0.19.2` while `HS256`-only policy holds, OR authorize migrating `python-jose -> PyJWT` in a small separate change. |
| **Owner decision** | **`CLOSED_BY_DEPENDENCY_REMOVAL`** *(Never `APPROVED`; transitive `ecdsa==0.19.2` eliminated on `1adb825f`, fresh `pip-audit` = `0`)* |
