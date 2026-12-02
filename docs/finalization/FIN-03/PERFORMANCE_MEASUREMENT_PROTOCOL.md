# Performance & Scalability Measurement Protocol (`M10`) — FIN-03

- **Document ID**: `FIN03-DOC-13`
- **Target Evaluation Environment**: `https://tltn.laetus.io.vn` (Linux VPS, Nginx TLS reverse proxy, FastAPI/Uvicorn, PostgreSQL) + clean local comparison note
- **Canonical Metrics Governed**: `M10.01`, `M10.02`, `M10.03`

---

## 1. Non-Conflation Principle (Offline Scoring vs Live HTTP)

At baseline (`ee6b7f7`), the only measured speed figure is offline MovieLens batch scoring (`p95 = 39.66 ms`). That figure **does NOT measure** HTTP network serialization, TLS handshake, auth JWT validation, PostgreSQL query execution, or cold TF-IDF matrix construction. Therefore, all live performance claims reported in FIN-06/FIN-07/FIN-08 **must come exclusively from this HTTP benchmark protocol**.

---

## 2. Cold vs. Warm Cache State Definitions

| Cache State | Precise Operational Definition | Endpoints Affected |
|---|---|---|
| **Cold Start** | First request immediately after FastAPI/Uvicorn worker restart when in-memory TF-IDF vectorizer/similarity cache is empty and PostgreSQL OS page cache is unprimed. (`N = 5` sequential post-restart samples recorded separately.) | `GET /api/v1/recommendations`, `GET /api/v1/movies` |
| **Warm Steady State** | After `>= 20` warm-up requests have initialized in-memory TF-IDF artifacts and pooled DB connections; measured under controlled concurrency (`N >= 200` requests per endpoint). | All API targets (`M10.01`, `M10.02`) |

---

## 3. Target Endpoints & Acceptance Thresholds (`M10.01`–`M10.03`)

| Endpoint Group | Endpoint & Method | Test Profile | `p50` Target | `p95` Min Acceptance (`FIN03`) | `p95` Target | Error Rate (`M10.03`) |
|---|---|---|---|---|---|---|
| **Health (`FIN4-09`)** | `GET /api/v1/health` | `N=200`, `C=10` | `<= 50 ms` | `<= 150 ms` | `<= 80 ms` | `0%` `5xx` |
| **Catalog List (`M10.01`)** | `GET /api/v1/movies?page=1&limit=20` | `N=200`, `C=10` (warm) | `<= 120 ms` | **`<= 300 ms`** | `<= 200 ms` | `<= 1%` (`>= 99%` ok) |
| **Movie Detail (`M10.01`)** | `GET /api/v1/movies/{id}` | `N=200`, `C=10` (warm) | `<= 120 ms` | **`<= 300 ms`** | `<= 200 ms` | `<= 1%` |
| **Auth Login (`M10.01`)** | `POST /api/v1/auth/login` *(valid creds, rate-limit aware cohort)* | `N=50`, `C=5` *(distinct test accounts so `P0-07` IP/lockout respects production guard)* | `<= 200 ms` | **`<= 400 ms`** *(incl. bcrypt verify)* | `<= 250 ms` | `<= 1%` |
| **Personalized RecSys (`M10.02` Warm)** | `GET /api/v1/recommendations` (authenticated warm profile) | `N=200`, `C=10` | `<= 200 ms` | **`<= 500 ms`** | `<= 250 ms` | `<= 1%` |
| **Personalized RecSys (`M10.02` Cold)** | `GET /api/v1/recommendations` (first call post worker restart) | `N=5` sequential restarts | Logged | **`<= 2,000 ms`** | `<= 1,200 ms` | `0%` `5xx` |
| **Mixed Concurrency Spike (`M10.03`)** | Mixed read catalog + movie detail + recsys (`k6` or `Locust`) | `60s` @ `C=20` VUs | Logged | `<= 600 ms` | `<= 350 ms` | **`>= 99.0%` HTTP non-5xx** |

---

## 4. Environment Disclosure & Safety Guardrails

1. Always record VPS specs (`vCPU`, RAM, PostgreSQL version, Nginx TLS, Uvicorn `--workers` count, catalog movie count, client geographic latency distance) alongside raw output files (`k6`/`locust` JSON/CSV summaries in `FIN-06`).
2. **Never run destructive stress tests (`C > 50`)** during live user-study windows (`FIN-05`) or immediately before defense without pre-announced isolation windows.
3. Rate-limit testing (`P0-07`) is measured functionally (confirming `429` triggers at threshold), **not** counted as a latency failure in steady-state `M10` percentiles.
