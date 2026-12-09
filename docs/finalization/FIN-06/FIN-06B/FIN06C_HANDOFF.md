# FIN-06C Operational Deployment & Verification Handoff

| Field | Value |
|---|---|
| **From Phase** | `FIN-06B` (Quality & Security Gates — Local-Only Offline Checkpoint) |
| **To Phase** | `FIN-06C` (Live VPS Deployment, Health Probe, Rollback Drill & HTTP Performance `M10`) |
| **Target Host** | Production VPS `tltn.laetus.io.vn` (uninspected during `FIN-06B`; read-only discovery required first) |
| **Out of Scope in `FIN-06B`** | Zero VPS SSH calls, zero Docker/CD triggers, zero `M10` live load tests, zero live R2 calls |

---

## 1. Environment & Stack Alignment Checklist

1. **Host OS & Disk Capacity**: Verify Ubuntu LTS OS version, FFmpeg version, Node runtime, free RAM/CPU, and available NVMe/disk capacity on `tltn.laetus.io.vn` before deploying or transcoding real HLS catalogs.
2. **Python Runtime (`P0-09`)**: Provision **Python `3.12+`** explicitly on the VPS (`backend/requirements.txt` & `requirements-research.txt` pin `numpy==2.5.1` and `scipy==1.18.0`, which require Python `>=3.12`). Verify `backend/.venv/bin/python -m pip check` passes cleanly on the VPS host.
3. **Database Engine & Migrations (`P0-02`)**: Provision **PostgreSQL 16** and bootstrap new or empty schemas strictly via the CI-proven `Option A` sequence:
   - `python -m scripts.init_db` (verifies `VALID_HEAD = c9f1d4e8a723` / chain -> `f7c3d9a1b2e4`, `13` tables, `0` drift),
   - `python -m scripts.validate_migration_pg` (upgrade/downgrade integrity),
   - Run mandatory `pg_dump` snapshot **before** every migration upgrade in production deployments (`<= 15m` rollback SLA).

---

## 2. Reverse Proxy, Rate Limiter & Concurrency Policy (`P0-07`)

- **Critical Runtime Constraint**: Current brute-force / recovery rate limiting (`P0-07` in `backend/app/core/rate_limit.py` & `routers/auth.py`) stores sliding-window counters **process-locally in memory**.
- **Required VPS Process Policy Options** (choose explicitly in `FIN-06C`):
  1. **Recommended Immediate Thesis/VPS Configuration**: Deploy Nginx reverse proxy + TLS in front of a **single Uvicorn worker (`--workers 1`)** behind `systemd` (`127.0.0.1:8000`) so `P0-07` process-local counters remain consistent within one application process (this is a proposed operational policy, not yet verified on live VPS; multi-worker Nginx/app setups CANNOT share account-specific limits via Nginx IP rate-limiting alone and would require Redis under separate authorization). Configure exact implementation env var **`TRUSTED_PROXIES=127.0.0.1,::1`** (`backend/app/core/rate_limit.py:43` uses `TRUSTED_PROXIES`, not `TRUSTED_PROXY_IPS`).
  2. **Future Scale Alternative (Out of Immediate Single-Node Scope)**: If multi-worker Uvicorn/Gunicorn (`--workers N > 1`) is enabled on VPS, migrate the rate-limit backend from in-memory to **shared Redis** (`P0-07` multi-worker parity test mandatory before enabling `N > 1`).

---

## 3. HLS Storage & Media Disk Capacity Planning (`2.21x` Empirical Factor)

- From verified `FIN-04D1` / `FIN-04D2-R1` multi-rendition FFmpeg measurements across real licensed MP4 inputs:
  - Across two real licensed MP4 sample inputs verified in `FIN-04D1` / `FIN-04D2-R1` (**`28,930,722` source bytes -> `64,045,185` generated HLS bytes**, observed empirical ratio **`~2.21x`**), multi-rendition HLS artifacts expand roughly twofold over raw upload size over those two verified samples (not a universal constant across arbitrary codecs, bitrates, or 4K profiles).
  - Reserve at least **`3.5x`** temporary headroom per largest active upload (`1x` transient `tmp_sources/` download + `~2.2x` HLS output + safety margin) and monitor `media/videos/tmp_sources/` after transcodes to guarantee `0` orphaned files (`finally` cleanup already proven in `video_source_resolver.py`).
- Enforce periodic scheduled `cleanup_r2_uploads.py --dry-run` / grace-window audit (`>24h`) on `movsug-media` once production bucket operations begin (keeping test bucket `movsug-media-test` isolated and `AUTH-FIN04D2-R2-LIVE-20261205` strictly `CLOSED`).

---

## 4. Health Endpoint (`FIN4-09`), Deploy Rollback & `M10` Verification

1. **Health Check Implementation (`FIN4-09`)**: Implement `GET /api/v1/health` returning `HTTP 200` ONLY after verifying active DB connectivity (`SELECT 1`), plus unit tests (`test_health.py`) to gate CI Stage 7 / CD post-deploy smoke checks.
2. **Rollback Drill (`M12.05 <= 15m`)**: Document and test symlink/release swap rollback + database `pg_dump` restore procedure cleanly on staging/VPS prior to `2026-12-21`.
3. **HTTP Performance Measurement (`M10.01..M10.03`)**: Run `k6` or `Locust` against `https://tltn.laetus.io.vn` outside active `FIN-05` user-study hours (`>=200` warm reqs `C=10` for catalog/auth `p95`, warm vs `N=5` cold `/recommendations` logging raw cold samples/median/max, `60s` mixed `C=20` stability >= `99%`).
4. **Monitoring & Alerts**: Configure systemd restart/journald alerts, Nginx `5xx`/`429` rate log checks, disk-usage threshold warning (`>80%`), and periodic `/api/v1/health` synthetic probe.
