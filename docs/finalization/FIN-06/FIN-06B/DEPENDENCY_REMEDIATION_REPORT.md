# FIN-06B-R2 Dependency Remediation & Clean Audit Report

| Field | Value |
|---|---|
| **Authorization** | `AUTH-FIN06BR2-JWT-20261207` |
| **Manifest Updated** | [backend/requirements.txt](../../../../backend/requirements.txt#L13) |
| **Removed Package** | `python-jose[cryptography]==3.5.0` (eliminated transitive `ecdsa==0.19.2`, `rsa==4.9.1`, `pyasn1==0.6.4`, `cryptography==49.0.0`, `cffi==2.1.0`) |
| **Installed Replacement** | `PyJWT==2.15.1` (no optional `[crypto]` extra; `requires_python >= 3.9`; `yanked = False`; OSV `0` vulnerabilities) |

---

## 1. Revalidated Advisory Findings (`Before FIN-06B-R2`)

Re-verified directly via `pip-audit 2.10.1 --desc on`, PyPI JSON API, and OSV (`api.osv.dev/v1/query`) during FIN-06B-R2 preflight:

| Exception ID | Package | Version | `pip-audit` ID | Aliases | Direct / Transitive Path | Upstream Fix (`fix_versions`) | Post-Migration Status |
|---|---|---|---|---|---|---|---|
| **`EXP-FIN06B-01`** | `python-jose` | `3.5.0` | `PYSEC-2026-4298` | `CVE-2026-85394`, `GHSA-3qf3-8w2g-rqmx` *(OSV also links `CVE-2024-33663`)* | Direct runtime (`backend/requirements.txt`) | `[]` *(latest on PyPI `3.5.0`)* | **`CLOSED_BY_DEPENDENCY_REMOVAL`** *(Never Approved)* |
| **`EXP-FIN06B-02`** | `ecdsa` | `0.19.2` | `PYSEC-2026-1325` *(2 duplicate records)* | `CVE-2024-23342`, `GHSA-wj6h-64fc-37mp` | Transitive exclusively via `python-jose==3.5.0` | `[]` *(won't fix upstream)* | **`CLOSED_BY_DEPENDENCY_REMOVAL`** *(Never Approved)* |

**Why migration was necessary**: Neither `python-jose` nor `ecdsa` has an upstream fixed release, leaving CI Step 12 (`pip-audit -r backend/requirements.txt --desc on`) legitimately blocked unless an exception was approved or `python-jose` was replaced. Replacing `python-jose` with `PyJWT==2.15.1` (symmetric `HS256` without `[crypto]`) removes all `5` transitive cryptography packages (`ecdsa`, `rsa`, `pyasn1`, `cryptography`, `cffi`) in addition to `python-jose`.

---

## 2. PyJWT 2.15.1 Selection & Clean Environment Matrix

| Verification Environment | Manifest Installed | Total Pkgs | `PyJWT==2.15.1` | `python-jose` | `ecdsa` | `rsa` / `pyasn1` / `cryptography` | `pip check` | `pip-audit` Outcome |
|---|---|---|---|---|---|---|---|---|
| **Local Clean `runtime` venv (Py 3.14.3)** | `backend/requirements.txt` | `47` | Present | **Absent** | **Absent** | **Absent** | `No broken requirements found.` | Verified via clean dev `pip-audit -r` |
| **Local Clean `dev` venv (Py 3.14.3)** | `backend/requirements-dev.txt` | `80` | Present | **Absent** | **Absent** | **Absent** | `No broken requirements found.` | **`0` vulns** (`-r requirements.txt` & `--local`) |
| **Local Clean `research` venv (Py 3.14.3)** | `backend/requirements-research.txt` | `61` | Present | **Absent** | **Absent** | **Absent** | `No broken requirements found.` | Clean install & dep resolution |
| **Workspace `backend/.venv`** | Reconciled dev+runtime | Updated | Present | **Uninstalled** | **Uninstalled** | **Uninstalled** | `No broken requirements found.` | **`pip-audit -r requirements.txt`: `No known vulnerabilities found`** (`exit 0`) |
| **Remote Linux CI Python 3.12 (`Backend Linux 3.12`)** | `requirements-dev.txt` + `requirements-research.txt` | CI venvs | Present | **Absent** | **Absent** | Verified clean | `No broken requirements found.` | Covered by Quality Gate `pip-audit` |
| **Remote Linux CI Python 3.14 (`Backend Linux 3.14`)** | `requirements-dev.txt` | CI venv | Present | **Absent** | **Absent** | Verified clean | `No broken requirements found.` | Covered by Quality Gate `pip-audit` |
| **Remote CI `Quality & Security Gates (FIN-06B)`** | `pip-audit -r backend/requirements.txt --desc on` | CI Py 3.12 | Present | **Absent** | **Absent** | **Absent** | N/A | **`No known vulnerabilities found`** (`exit 0`, **no suppressions**) |

---

## 3. Repository Manifest & Source Cleanliness Proof

- Searched `backend/app`, `backend/scripts`, `backend/tests`, `backend/requirements*.txt`, and `.github`: **`0`** remaining runtime/dev/research dependencies on `python-jose` or `ecdsa`; **`0`** `from jose` / `import jose` imports anywhere in source or tests.
- Only `backend/tests/fixtures/python_jose_compat_fixtures.json` and docstring/provenance assertions in `test_jwt_compatibility.py` retain historical string metadata `python-jose==3.5.0`.
