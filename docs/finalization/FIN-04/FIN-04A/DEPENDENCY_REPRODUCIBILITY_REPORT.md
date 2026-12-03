# FIN-04A Dependency Reproducibility Report (`P0-09`)

- **Date**: `2026-12-03`
- **Python Runtime Verified**: `Python 3.14.3` (Windows `amd64`)
- **Status**: **`PASS`**

## 1. Split & Pinned Manifest Inventory

| Manifest | Role | Pinned Direct Entries |
| :--- | :--- | :--- |
| [backend/requirements.txt](../../../../backend/requirements.txt) | Core FastAPI / SQLAlchemy / Alembic / ML runtime | `16` (`fastapi==0.139.0`, `uvicorn[standard]==0.51.0`, `sqlalchemy==2.0.51`, `psycopg2-binary==2.9.12`, `pydantic[email]==2.13.4`, `alembic==1.18.5`, `bcrypt==5.0.0`, `python-jose[cryptography]==3.5.0`, `python-multipart==0.0.32`, `numpy==2.5.1`, `scikit-learn==1.9.0`, `scipy==1.18.0`, `python-dotenv==1.2.2`, `jinja2==3.1.6`, `boto3==1.43.118`, `httpx==0.28.1`) |
| [backend/requirements-dev.txt](../../../../backend/requirements-dev.txt) | Test & coverage tooling (`-r requirements.txt`) | `2` (`pytest==9.1.1`, `pytest-cov==7.1.0`) |
| [backend/requirements-research.txt](../../../../backend/requirements-research.txt) | Offline semantic embedding & research tooling (`-r requirements.txt`) | `6` (`onnxruntime==1.31.1`, `tokenizers==0.23.3`, `huggingface-hub==2.4.0`, `PyYAML==6.0.3`, `certifi==2026.6.17`, `tqdm==4.70.1`) |

> Note: Installing `requirements-research.txt` downgraded two transitive packages (`PyYAML 6.0.4 -> 6.0.3`, `certifi 2026.11.20 -> 2026.6.17`) cleanly with zero dependency conflicts reported by `pip check`.

## 2. Clean Isolated Virtual Environment Verification Protocol

Executed inside a disposable clean virtual environment `.local/venv_fin04a_runtime` (created via `python -m venv`, destroyed cleanly after verification):

| Step | Action Executed | Verification Check | Observed Result |
| :--- | :--- | :--- | :--- |
| **Step 1 — Runtime Only** | `pip install -r backend/requirements.txt` | `pip check` + `from app.main import app; print('RUNTIME_IMPORTS_OK', app.title)` | `No broken requirements found.`, `RUNTIME_IMPORTS_OK Mov-Sug API`, exit `0` |
| **Step 2 — Dev & Bootstrap Tests** | `pip install -r backend/requirements-dev.txt` | `pip check` + `pytest backend/tests/test_db_bootstrap.py backend/tests/test_seed.py -v` | `No broken requirements found.`, `16 passed, 1 skipped in 5.57s`, exit `0` |
| **Step 3 — Research Stack** | `pip install -r backend/requirements-research.txt` | `pip check` + `import onnxruntime, tokenizers, huggingface_hub, yaml, tqdm; print('RESEARCH_IMPORTS_OK')` | `No broken requirements found.`, `RESEARCH_IMPORTS_OK`, exit `0` |
| **Step 4 — Cleanup** | Remove `.local/venv_fin04a_runtime` | Inspect `.local/` | No leftover `.local/venv_*` directory (`CLEAN_VENV_VERIFIED=PASS`) |

## 3. Documentation Alignment

- Updated [docs/deployment.md](../../../deployment.md) (Section 6: *Backend Dependencies & Safe Database Initialization*) to document the three-tier manifest install order and Option A bootstrap commands (`init_db.py`, `--inspect-only`, `--dry-run`, and `seed.py`).

## 4. Supported Environments & Scope Limitations

- **Verified Host Environment**: `Windows-11-10.0.26300-SP0` (`amd64`), `Python 3.14.3` with default TF-IDF runtime dependencies (`numpy==2.5.1`, `scikit-learn==1.9.0`, `scipy==1.18.0`) working across runtime startup and full backend regression.
- **Unverified Environments**: Linux and VPS staging/production hosts were **not** executed during FIN-04A; Linux/VPS wheel resolution and runtime compatibility are **not** claimed and must be verified separately on target Linux/VPS environments.
