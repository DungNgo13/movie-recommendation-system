# Recommendation Evaluation Protocol (`F07`, `F08`, `TC6`) — FIN-03

- **Document ID**: `FIN03-DOC-11`
- **Owner Decision Reference**: `DEC-07` (`TF-IDF v1.1 + Cosine Similarity` default, grounded explanations `MUST`, zero extra live TMDB runs)
- **Canonical Metrics Governed**: `M03`, `M04` (`M04.01`–`M04.03`), `M05`, `M10.02` (offline vs HTTP boundary)

---

## 1. Strict Four-Layer Evaluation Separation

To prevent misleading claims (`G4`, `G7`), recommendation evidence is divided into four isolated layers that must **never** be conflated:

1. **Layer A — Offline Reproducible Benchmark (`ml-latest-small`)**: Large-scale historical ranking evaluation (`9,742` movies, `610` users, `587` evaluated test users, temporally ordered holdout).
2. **Layer B — Controlled Qualitative Scenarios (`5` Synthetic Personas + Unit Invariants `M03`, `M05`)**: Deterministic verification of recommendation logic, negative-rating exclusion, cold-start behavior, and **grounded EN/VI explanations (`P0-11`)**.
3. **Layer C — Live HTTP Recommendation Serving Latency (`M10.02`)**: End-to-end HTTP `GET /api/v1/recommendations` latency (warm & cold) over PostgreSQL + FastAPI on `https://tltn.laetus.io.vn` — strictly separated from offline vector-scoring runtime (`39.66 ms`).
4. **Layer D — Real-User Empirical Perception (`M08.05`, `M08.06`)**: Human relevance & explanation usefulness ratings from `N >= 15` external users during `FIN-05` (`KPI-01`, `KPI-03`).

---

## 2. Immutable Baseline Reference (`ee6b7f7`, Verified — Do Not Alter)

- **Raw Dataset**: MovieLens `ml-latest-small` (`SHA-256: d830d1e560efffd547d0360da5042a5d97884e5cd99dfd145ec9ecc0efbbaa86`)
- **Fixed Holdout Split**: `587` eligible test users (`SHA-256: 48cc8f10cce949d0add60ad6320bf75668370d1753e5456d6fbd69479f931d67`)
- **Verified Offline Baseline Numbers (`ee6b7f7`)**:
  - `TF-IDF v1.0`: `NDCG@10 = 0.003738`
  - **`TF-IDF v1.1` (Production Default)**: `NDCG@10 = 0.007153` (`p = 0.000359` vs `v1.0`, statistically significant improvement), `Precision@10 = 0.004600`, `Recall@10 = 0.006896`, `HitRate@10 = 0.040886`, `MAP@10 = 0.002975`, `ILD@10 = 0.571865`, offline scoring `p95 = 39.66 ms`.
  - `MMR (l0.3_p100)` *(optional)*: `ILD@10 = 0.867696`, `NDCG@10 = 0.009401` (`p = 0.1386` vs TF-IDF — **not statistically significant**, must be reported honestly as diversity gain without proven significance on accuracy).
  - `Semantic-EN`: `NDCG@10 = 0.004930`; `Semantic-Multi`: `NDCG@10 = 0.002921` (underperformed TF-IDF v1.1 on sparse MovieLens metadata; retained solely for diagnostic comparison).
- **Frozen TMDB Pilot Audit (`Phase 8D.6 run_002` & `Phase 8E`)**:
  - `36/40 LIVE_VERIFIED`, `74/100` HTTP attempts via 4G WAN (`0` retries), `18/37` authentic Vietnamese titles (`19/37` EN fallback), `12/37` authentic Vietnamese overviews (`32.4%`).
  - **Prohibition (`DEC-07`)**: **Zero new live TMDB API runs** (`no scaling to 9,742 movies`).

---

## 3. Required FIN-05 Offline Additions (No Live TMDB Calls)

1. **Popularity Baseline Comparison (`FIN-05`)**: Implement and evaluate a non-personalized popularity recommender on the **exact same `587`-user holdout split (`48cc8f...`)** using identical metrics (`NDCG@10`, `P@10`, `R@10`, `HR@10`, `ILD@10`) to quantify personalization lift vs global popularity cleanly.
2. **Temporal Mismatch & Sparsity Disclosure**: Thesis/evaluation chapters must explain explicitly why absolute `NDCG@10` sits near `~0.007` (strict temporal future holdout across `9,742` movies with sparse content metadata and evolving taste profiles) rather than hiding low raw numbers or tuning on test splits (`G4`).
3. **Five Controlled Qualitative Scenarios (`M03`, `M05`, `P0-11`)**: Execute reproducible unit/fixture tests covering:
   - **Scenario S1**: Multi-movie consistent genre/director fan (e.g., Sci-Fi/Nolan) -> verify top picks & grounded token overlap.
   - **Scenario S2 (`R2` Integer Suppression Rule)**: Mixed profile with positive ratings (`3, 4, 5` stars — specifically `>= 4`) AND explicit integer negative ratings (`1` or `2` stars) plus favorite/watch signals on those disliked movies -> verify explicit `1` or `2` star ratings (`r.rating in (1, 2)`) take precedence and suppress positive interaction weights (`favorite`, `watch_history`) for the same movie, and never surface in explanation strings (`user_profile.py` + `DEF-11` guard). Supported rating scale remains strictly integer `1`–`5`.
   - **Scenario S3**: Zero-history cold-start guest/new user -> verify deterministic popularity/published fallback & honest EN/VI explanation text.
   - **Scenario S4**: Single-interaction minimal user (1 favorite only) -> verify graceful narrow-signal recommendations.
   - **Scenario S5**: Sparse/zero-overlap catalog edge case -> verify neutral fallback phrasing without invented actor/genre claims.
