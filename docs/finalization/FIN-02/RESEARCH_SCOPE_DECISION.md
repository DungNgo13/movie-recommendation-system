# Recommendation & Research Scope Decision — MovSug Finalization (FIN-02)

| Field | Value |
|---|---|
| **Document Status** | `READY_FOR_OWNER_REVIEW` |
| **Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Evidentiary Basis** | [FIN-01 RECOMMENDATION_EVIDENCE_AUDIT.md](../FIN-01/RECOMMENDATION_EVIDENCE_AUDIT.md) |

---

## 1. Core Architectural Scope Decision

### 1.1 Production Default Algorithm (`MUST`)
**Proposed Default**: **`TF-IDF v1.1 + Cosine Similarity`** (`RECOMMENDATION_STRATEGY=tfidf_v1_1`, `MMR_ENABLED=false`).

**Mandatory Production Capabilities**:
1. **Weighted User Preference Profile**: Ratings (`5★=5.0, 4★=3.0, 3★=1.0`), Favorites (`3.0`), Watch Progress (`1.0–3.0` scaled by progress and inverse-linear time decay), `max()` aggregation without double-counting, L2 normalization.
2. **R1 Seen-Item Exclusion**: Exclude favorited, explicitly rated, and substantially watched (`>= 80%` or `is_completed=True`) movies.
3. **R2 Negative Feedback Precedence**: Explicit `1–2★` ratings suppress positive watch/favorite weights on the same movie.
4. **Candidate Pool Filtering**: `RECOMMEND_ONLY_UPLOADED_MOVIES=true` ensures recommendations resolve to playable uploaded catalog movies.
5. **R3 Deterministic Cold-Start**: Order by `release_date DESC NULLS LAST, id ASC`.
6. **Grounded Explanations (`P0-11` target)**: Explanations must surface verified intersections between the user's positive history and the recommended movie's content attributes.

### 1.2 Recommended Supporting Capabilities (`SHOULD`)
- **Admin Recsys Explainer** (`GET /api/v1/admin/recommendations/explain/{user_id}`): Preserved and updated in FIN-04 so `"Matched genres"` / `"Matched cast"` reflect true user-profile overlap rather than raw item tags.
- **Human-in-the-Loop TMDB Metadata Enrichment + Provenance**: Preserved as implemented (`d7af693`).
- **Test & Evaluation Center (`test_center/`)**: Preserved and updated in FIN-06 so `Phase8DCollector` reflects recovery `run_002` accurately.

### 1.3 Optional Research Extensions (`COULD` — Preserved in Code, Non-Default)
Existing extension code **MUST NOT be removed**, but remains explicitly optional/disabled by default:
- **MMR Diversity Re-ranking (`MMR_ENABLED`)**: Improves intra-list diversity (`ILD@10` from `0.571865` to `0.768555` at $\lambda=0.5, \text{pool}=100$, and `0.867696` at $\lambda=0.3, \text{pool}=100$). However, observed `NDCG@10` increases (`0.007153 → 0.009091 / 0.009401`) are **NOT statistically significant** (`p=0.108` / `p=0.139`, `N=587`). Therefore, MMR **must not** be claimed as a statistically significant relevance improvement; it is presented strictly as a configurable diversity–relevance trade-off.
- **Semantic Embeddings (`semantic_en`, `semantic_multi`)**: Preserved behind `RECOMMENDATION_STRATEGY` with automatic fallback to `tfidf_v1_1`. Presented in thesis as a negative/diagnostic finding: on sparse MovieLens metadata, `semantic_en` (`NDCG@10=0.004930`) and `semantic_multi` (`0.002921`) underperformed `tfidf_v1_1` (`0.007153`).
- **Existing Cloudflare R2 Upload Infrastructure**: Preserved and unit-tested; not required for live runtime demonstration unless separately verified.
- **Additional Small-Scale TMDB Enrichment Experiments**: Optional only with explicit authorization; never automatically executed.

### 1.4 Explicitly Out of Scope (`WON'T`)
- New hybrid (CF + Content / Deep Learning) recommender.
- Large-scale live TMDB enrichment of the full 9,742-movie MovieLens catalog (~19,468 requests / ~81 minutes at 4 RPS).
- Commercial multi-node recommendation serving infrastructure.

---

## 2. Strict Evidence Classification (For Thesis & Commitment Accuracy)

To prevent misleading claims in graduation deliverables, all recommendation and metadata claims MUST use the exact epistemic labels below:

| Evidence Category | Actual Scope in Repository (`ee6b7f7`) | Key Verified Facts | Permitted Claim Scope |
|---|---|---|---|
| **Executed Offline Experiments** (`IMPORTED` artifacts from prior runs) | MovieLens `ml-latest-small` (`9,742` movies, `610` total / `587` test users, split SHA-256 `48cc8f10...`) | `TF-IDF v1.0 → v1.1`: `NDCG@10` `0.003738 → 0.007153` (`p=0.000359`, significant). `MMR` increases `ILD@10` (`0.572 → 0.868`), `NDCG@10` diff not significant (`p>=0.073`). `Semantic` (`0.00493`/`0.00292`) < `TF-IDF v1.1` on sparse data. | Valid reproducible offline ranking, diversity, and significance evidence on MovieLens `ml-latest-small`. |
| **Mock & Simulated Enrichment** | Phase 8A (`16` movies, mocked TMDB), Phase 8B `B1`/`B2` (`10` movies, `0.10%`, `NOT ENOUGH EVIDENCE`), Phase 8C (`200` simulated rows, `mock_catalog_enriched=0`, `INSUFFICIENT EVIDENCE`) | Phase 8C 6-cell comparison yielded identical `NDCG@10` (`A==B=0.007153`, `C==D=0.004930`, `E==F=0.002921`). | Valid software verification of staging/ablation harness; **cannot** claim empirical proof of live TMDB enrichment lift on MovieLens. |
| **Live-Verified Metadata** | Phase 8D.6 `run_002` (`36/40 LIVE_VERIFIED`, `1 REVIEW_REQUIRED` `ML#284`, `3 MISSING_EXTERNAL_ID`, `74/100` attempts via 4G WAN) + `d7af693` (`Interstellar` `#157336` end-to-end admin workflow) | Phase 8E audit established **18/37 (48.6%)** authentic `vi-VN` titles, **19/37 (51.4%)** English fallbacks, **12/37 (32.4%)** authentic `vi-VN` overviews. | Proves real TMDB integration, rate limiting, identity matching, and authentic-vs-fallback Vietnamese coverage on a 40-movie pilot & live admin test. |
| **Unverified Production Runtime & User Evaluation** | Live production server recommendations, real-user satisfaction, real-user click/watch conversion | **0 real-user evaluations** exist as of `ee6b7f7`. Historical MovieLens ratings (1996–2018) vs 2026 TMDB metadata create a documented **temporal mismatch**. | Must be explicitly disclosed as open until FIN-05 executes a controlled user study on the live/local web app. |
