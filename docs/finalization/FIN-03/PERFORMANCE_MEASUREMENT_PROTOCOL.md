# Performance & Scalability Measurement Protocol (`M10`) — FIN-03

- **Document ID**: `FIN03-DOC-13`
- **Target Evaluation Environment**: `https://tltn.laetus.io.vn` (Linux VPS, Nginx TLS reverse proxy, FastAPI/Uvicorn, PostgreSQL) + clean local comparison note
- **Canonical Metrics Governed**: `M10.01`, `M10.02`, `M10.03`

---

## 1. Non-Conflation Principle (Offline Scoring vs Live HTTP)

At baseline (`ee6b7f7`), the only measured speed figure is offline MovieLens batch scoring (`p95 = 39.66 ms`). That figure **does NOT measure** HTTP network serialization, TLS handshake, auth JWT validation, PostgreSQL query execution, or cold TF-IDF matrix construction. Therefore, all live performance claims reported in FIN-06/FIN-07/FIN-08 **must come exclusively from this HTTP benchmark protocol**.

---

## 2. Cold vs. Warm Cache State Definitions & Small-Sample Rule

| Cache State | Precise Operational Definition | Reporting & Statistical Rule |
|---|---|---|
| **Cold Start** | First request immediately after FastAPI/Uvicorn worker restart when in-memory TF-IDF vectorizer/similarity cache is empty and PostgreSQL OS page cache is unprimed (`N = 5` sequential post-restart samples). | **Small-Sample Rule**: For `N = 5` cold-start runs, report **all `5` individual latency values, median, and max** rather than claiming a statistically reliable `p95`. |
| **Warm Steady State** | After `>= 20` warm-up requests have initialized in-memory TF-IDF artifacts and pooled DB connections; measured under controlled concurrency (`N >= 200` requests per endpoint). | Compute empirical `p50`, `p95`, `p99`, and success rate over the warm request batch (`M10.01`–`M10.03`). |

---

## 3. Target Endpoints & Three-Tier Thresholds (`M10.01`–`M10.03`)

> [!IMPORTANT]
> Thresholds follow three strictly separated tiers restored from the project commitment draft:
> - **Proposed Acceptance (`PROPOSED_ACCEPTANCE`)**: Catalog API `p95 <= 2,000 ms`, Recommendation API `p95 <= 3,000 ms`, valid request success rate `>= 99%`.
> - **Proposed Target (`PROPOSED_TARGET`)**: Catalog API `p95 <= 1,000 ms`, Recommendation API `p95 <= 1,000 ms`.
> - **Proposed Stretch (`PROPOSED_STRETCH`)**: Catalog API `p95 <= 300 ms`, Recommendation API `p95 <= 500 ms` — aspirational goals **never** enforced as mandatory release/defense gates.

| Endpoint Group | Endpoint & Method | Test Profile | Proposed Acceptance (`p95` / Rule) | Proposed Target (`p95`) | Proposed Stretch (`p95`) | Success Rate (`M10.03`) |
|---|---|---|---|---|---|---|
| **Health (`FIN4-09`)** | `GET /api/v1/health` | `N=200`, `C=10` (warm) | `p95 <= 500 ms` | `p95 <= 200 ms` | `p95 <= 80 ms` | `100%` `200 OK` |
| **Catalog List (`M10.01`)** | `GET /api/v1/movies?page=1&limit=20` | `N=200`, `C=10` (warm) | **`<= 2,000 ms`** | **`<= 1,000 ms`** | `<= 300 ms` *(stretch)* | **`>= 99.0%`** |
| **Movie Detail (`M10.01`)** | `GET /api/v1/movies/{id}` | `N=200`, `C=10` (warm) | **`<= 2,000 ms`** | **`<= 1,000 ms`** | `<= 300 ms` *(stretch)* | **`>= 99.0%`** |
| **Auth Login (`M10.01`)** | `POST /api/v1/auth/login` *(valid creds, distinct accounts for rate-limit safety)* | `N=50`, `C=5` (warm) | **`<= 2,000 ms`** *(incl. bcrypt verify)* | **`<= 1,000 ms`** | `<= 400 ms` *(stretch)* | **`>= 99.0%`** |
| **Personalized RecSys (`M10.02` Warm)** | `GET /api/v1/recommendations` (authenticated warm profile) | `N=200`, `C=10` (warm) | **`<= 3,000 ms`** | **`<= 1,000 ms`** | `<= 500 ms` *(stretch)* | **`>= 99.0%`** |
| **Personalized RecSys (`M10.02` Cold)** | `GET /api/v1/recommendations` (first call post worker restart) | `N=5` sequential restarts | Report **all 5 values, median & max** (`max <= 3,000 ms`) | Median `<= 1,500 ms` | Median `<= 1,000 ms` | `0` HTTP `5xx` |
| **Mixed Concurrency (`M10.03`)** | Mixed read catalog + movie detail + recsys (`k6` or `Locust`) | `60s` @ `C=20` VUs | Catalog `<= 2,000 ms` / RecSys `<= 3,000 ms` | `<= 1,000 ms` | `<= 500 ms` | **`>= 99.0%` HTTP non-5xx** |

---

## 4. Mandatory Telemetry Context & Safety Guardrails

1. Every run report MUST record **environment** (`VPS vCPU/RAM`, PostgreSQL version, Nginx TLS, Uvicorn `--workers`), **request count (`N`)**, **concurrency (`C`)**, **cache state (`cold` vs `warm`)**, **dataset size** (seeded movie & interaction count), and raw `k6`/`locust` files.
2. **Never run destructive stress tests (`C > 50`)** during live user-study windows (`FIN-05`) or immediately before defense without pre-announced isolation windows.
3. Rate-limit testing (`P0-07`) is measured functionally (confirming `429` triggers at threshold), **not** counted as a latency failure in steady-state `M10` percentiles.
