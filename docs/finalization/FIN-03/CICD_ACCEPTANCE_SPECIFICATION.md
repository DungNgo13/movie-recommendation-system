# CI/CD & Production VPS Acceptance Specification (`M12`, `DEC-03`, `DEC-09`) — FIN-03

- **Document ID**: `FIN03-DOC-16`
- **Target Production Environment**: `https://tltn.laetus.io.vn` (Linux VPS, Nginx HTTPS TLS, PostgreSQL, FastAPI/Uvicorn, React build)
- **Canonical Metrics Governed**: `M12.01`–`M12.06`, `M11.04`, `AC-INFRA-001`

---

## 1. Seven-Stage CI/CD Pipeline Architecture (Early Start in `FIN-04` / Hardened in `FIN-06`)

To avoid late-stage last-minute deploy rushes (`G6`), GitHub Actions `.github/workflows/ci-cd.yml` runs on all PRs (Stages 1–6) and deploys on protected `main` pushes (Stage 7):

| Stage | Job / Check | Exact Pass Condition | Blocks Deploy? | Linked Metric |
|---|---|---|---|---|
| **Stage 1** | **Frontend Lint, Typecheck & Build** | `npm ci`, `npx eslint .` (`0` errors), `npx tsc --noEmit` (`0` errors), `npm run build` cleanly | **YES** | `M11.01`, `M11.02` |
| **Stage 2** | **Backend Lint & Duplication** | `ruff check backend/` (`0` errors) + `jscpd` duplication gate (`<= 5%`) | **YES** | `M11.01`, `M11.03` |
| **Stage 3** | **Secret & Dependency Security Scan** | `gitleaks` (`0` exposed keys), `pip-audit` + `npm audit` (`0` unresolved Critical/High CVEs) | **YES** | `M11.04`, `G10` |
| **Stage 4** | **Backend Tests + Coverage + Clean PG Init (`Option A`)** | Ephemeral `postgres` service -> Option A clean init + `alembic upgrade head` + `seed.py` -> `pytest --cov` (`>= 80%` BE core, `0` warnings) | **YES** | `M07.01`, `M07.03`, `P0-02` |
| **Stage 5** | **Frontend Tests + V8 Coverage + i18n Parity** | `vitest run --coverage` (`>= 65%` FE coverage, `HlsPlayer.test.tsx` + locale duplicate key check pass) | **YES** | `M07.02`, `P0-03`, `P0-10` |
| **Stage 6** | **Release Artifact Tagging / Container Check (`DEC-09` optional)** | Build immutable dist tarball (or optional multi-service Docker build smoke check) | **YES** | `M12.01`, `M12.06` |
| **Stage 7** | **VPS CD Deploy (`main` only) + Health & Rollback Guard** | SSH deploy via encrypted GitHub Secrets to `tltn.laetus.io.vn` -> run `alembic upgrade head` -> restart systemd service -> verify `GET https://tltn.laetus.io.vn/api/v1/health == 200` & catalog smoke check; restore prior release symlink/unit on failure | **YES (auto-rollback)** | `M12.02`–`M12.05` |

---

## 2. VPS Operational, Committee Access & Fallback Requirements

1. **Health Endpoint (`FIN4-09`)**: `GET /api/v1/health` (FastAPI) executes live PostgreSQL `SELECT 1` connectivity check and returns `200 OK` JSON (`{"status": "ok", "database": "connected", "version": "<git_sha>"}`), returning `503` if DB unreachable.
2. **Zero-Secret Hygiene (`G6`, `G10`)**:
   - Production `.env`, Cloudflare R2 credentials, JWT `SECRET_KEY`, SMTP passwords, and SSH keys live **only** in VPS protected root/service env and GitHub Encrypted Secrets.
   - Branch protection / manual SSH approvals do **not** bypass CI checks.
3. **Verified Rollback Runbook (`M12.05`)**:
   - Releases stamped by commit SHA under e.g. `/opt/movsug/releases/<sha>` with atomic `current` symlink (or tag checkout + frozen virtualenv/dist restore) + automated DB backup `pg_dump` before schema migrations (`alembic upgrade`).
   - Documented drill proving `rollback <= 15 minutes` verified in `FIN-06`.
4. **Committee Evaluation Access & Local Fallback (`DEC-03`)**:
   - Provide pre-provisioned dedicated demo User & Admin accounts (rotated cleanly post-defense, passwords shared privately out-of-band, never in Git) for evaluators on `https://tltn.laetus.io.vn`.
   - Maintain offline/local laptop runbook (`localhost` FastAPI + Vite + pre-seeded PostgreSQL/SQLite + local `F09A` HLS samples) tested prior to `12-21` and `01-21` in case conference Wi-Fi fails.

---

## 3. Explicit `DEC-09` & `SUP-02` Docker `TC2.6 Level 5` Caveat

> [!WARNING]
> Under owner decision **`DEC-09`**, Docker containerization is **optional** for MovSug product deployment (`DEC-03` targets direct Linux VPS Nginx + systemd + PostgreSQL + Uvicorn/React). However, **official rubric `TC2.6 Level 5`** explicitly references multi-service Docker packaging/orchestration.
> - **Required Action (`SUP-02`)**: Either (a) obtain written supervisor confirmation from `TS. PHAN THỊ THỂ` before `2026-12-12` accepting direct Linux/systemd/Nginx VPS + automated CI/CD as `TC2.6` equivalent, **OR** (b) include a verified `docker-compose.yml` build/smoke stage in Stage 6 (`M12.06`) if `SUP-02` waiver is not granted.
