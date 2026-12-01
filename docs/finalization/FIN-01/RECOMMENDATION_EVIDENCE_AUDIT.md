# Recommendation Research Evidence Audit — MovSug Finalization (FIN-01)

| Field | Value |
|---|---|
| **Audit Date** | 2026-12-01 (UTC+7) |
| **Reference Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Dataset Used** | MovieLens `ml-latest-small` (9,742 movies, 610 total users, 587 test users with ≥1 relevant test item at rating ≥ 4.0) |
| **Raw Dataset SHA-256** | `d830d1e560efffd547d0360da5042a5d97884e5cd99dfd145ec9ecc0efbbaa86` |
| **Split SHA-256** | `48cc8f10cce949d0add60ad6320bf75668370d1753e5456d6fbd69479f931d67` |

---

## 1. Inventory & Reproducibility Matrix

| Experiment / Phase | Artifact Location | Evidence Type | Ground Truth & Split | Candidate Pool | Statistical Tests | Checksums | Reproducibility / Validity Notes |
|---|---|---|---|---|---|---|---|
| **TF-IDF v1.0 Baseline** | `backend/reports/experiments/baseline_tfidf_v1_0/` | `IMPORTED` (offline eval run `2026-10-25`, commit `eb7cbbd`) | Chronological 70/15/15 per-user split; test relevant `rating >= 4.0`; `exclude_seen=none` | Full MovieLens 9,742 catalog | — (baseline) | Config, Raw, Split SHA-256 present | Intentionally includes R1 leakage (seen train items not excluded) and R2 (1–2★ ignored) |
| **TF-IDF v1.0 Diagnostic** | `backend/reports/experiments/diagnostic_tfidf_v1_0_train_excluded/` | `IMPORTED` (`2026-10-25`, commit `eb7cbbd`) | Same chronological split; `exclude_seen=train` | Full 9,742 catalog | — | Config, Raw, Split SHA-256 present | Isolates R1 impact (`NDCG@10` jumps `0.003738 → 0.007153`) |
| **TF-IDF v1.1 Controlled Ablation** | `backend/reports/experiments/tfidf_v1_1_controlled_ablation/` | `IMPORTED` (`2026-10-25`) | Same chronological split; 5 variants (`A`..`E`) | Full 9,742 catalog | Paired t-test, Wilcoxon, 95% bootstrap CI (`N=587`) | Dataset + Split SHA-256 present | **R1 statistically significant** (`p=0.000359` on `NDCG@10`). R2 variants `C` vs `A` and `D` vs `B` had identical scores on this cohort |
| **MMR Controlled Ablation** | `backend/reports/experiments/mmr_controlled_ablation/` | `IMPORTED` (`2026-10-29`) | Same chronological split; 11 variants ($\lambda \in \{0.3, 0.5, 0.7, 0.9, 1.0\} \times \text{pool} \in \{50, 100\}$) | Top-50 / Top-100 TF-IDF pool | Paired t-test, Wilcoxon, Win/Tie/Loss (`N=587`) | Dataset + Split SHA-256 present | Increases diversity (`ILD@10`: `0.571865 → 0.867696` at $\lambda=0.3, p=100$); `NDCG@10` lift (`0.007153 → 0.009401`) is **not statistically significant** (`p=0.1386`) |
| **Phase 8A Enrichment Benchmark** | `backend/reports/phase8a_enrichment/` | `IMPORTED` (`mocked_controlled_verification`, `2026-11-04`) | 16 local/mock catalog movies (not MovieLens user eval) | 16 movies | N/A (completeness & approval audit) | Schema validated by TEC | **Mock TMDB transport** (`mocked_controlled_verification`); completeness `26.56% → 84.90%`, approval rate `86.67%` |
| **Phase 8B Semantic Embeddings** | `backend/reports/phase8b_embeddings/` | `IMPORTED` (`2026-11-04`, commit `8f3e707`) | Same MovieLens split (`N=587`); `B1` full 9,742; `B2` 10-movie subset (`N=33`) | `A`: 9,742 orig; `B1`: 10 enriched + 9,732 orig; `B2`: 10 movies | Paired t-test, Wilcoxon, Cohen's d, 95% CI, Win/Tie/Loss | Dataset, Split, Embedding `.npz` manifests | `semantic_en` (`NDCG@10=0.004930`) & `semantic_multi` (`0.002921`) **underperformed** `tfidf_v1_1` (`0.007153`) on sparse original metadata. `B2` explicitly flagged `NOT ENOUGH EVIDENCE` (only 10/9,742 = 0.10% movies enriched) |
| **Phase 8C Research Eval** | `backend/reports/phase8c_research/` | `IMPORTED` (`2026-11-06`, commit `4c8eeb5`) | Same split + `links.csv` checksum (`97ad18e4...`); 6-cell matrix `A`–`F` | 9,742 catalog; 200 simulated enriched (`mock_tmdb_catalog`, 2.05%) | Paired statistical comparisons (`N=587`) | Dataset, Split, Links, Snapshot SHA-256 | **Mock/simulated enrichment only** (`mock_catalog_enriched=0`, `simulated_enriched=200`). Cells `A==B` (`0.007153`), `C==D` (`0.004930`), `E==F` (`0.002921`). Flagged `INSUFFICIENT EVIDENCE`. Explicitly documents temporal validity gap |
| **Phase 8D Pilot (`run_001`)** | `backend/reports/phase8d_pilot/` | `EXECUTED_HISTORICAL` (`2026-11-10`, **FAILED**) | 40-movie stratified manifest (`seed=8042`) | 37 with TMDB ID, 3 without | N/A | Manifest SHA-256 `d23fc802...` | `0/40` verified; `74/74` HTTP attempts failed with TLS handshake reset (`WinError 10054`) |
| **Phase 8D.6 Recovery (`run_002`)** | `backend/reports/phase8d_pilot_run_002/` | `EXECUTED_HISTORICAL` (`2026-11-20`, `PARTIALLY_VERIFIED`) | Same 40-movie manifest (`seed=8042`) | 37 queried via router 4G WAN | N/A | Manifest SHA-256 `d23fc802...` | `36/40 LIVE_VERIFIED`, `1 REVIEW_REQUIRED` (`ML#284`), `3 MISSING_EXTERNAL_ID`; `74/100` HTTP attempts (`0` retries, `0` API errors); `0` DB writes |
| **Phase 8E Quality Audit** | `docs/audit/PHASE8E_*.md` | `IMPORTED` (offline audit `2026-11-20`) | Audit of `run_002` snapshot (`36` verified / `37` queried) | 40-movie pilot | N/A | Audited against `run_002` JSONs | **Authentic vs Fallback split**: `18/37 (48.6%)` authentic VI titles, `19/37 (51.4%)` EN fallbacks; `12/37 (32.4%)` authentic VI overviews; EN overview/cast/director `36/36 (100%)` on `LIVE_VERIFIED` |

---

## 2. Verified Quantitative Comparison (`K=10`, `N=587` Users)

| Variant / Condition | Metadata Source | P@10 | Recall@10 | NDCG@10 | HitRate@10 | ILD@10 | Catalog Cov@10 |
|---|---|---:|---:|---:|---:|---:|---:|
| `TFIDF-v1.0-as-is` (`A`) | MovieLens orig (title+genres+tags) | 0.003578 | 0.005216 | 0.003738 | 0.034072 | 0.630877 | 0.150688 |
| `TFIDF-v1.1` (`B`/`D`/`E`) | MovieLens orig (`exclude_seen=train`) | 0.004600 | 0.006896 | 0.007153 | 0.040886 | 0.571865 | 0.130979 |
| `MMR (λ=0.5, pool=100)` | MovieLens orig | 0.005451 | — | 0.009091 | 0.052811 | 0.768555 | 0.142168 |
| `MMR (λ=0.3, pool=100)` | MovieLens orig | 0.006644 | — | 0.009401 | 0.059625 | 0.867696 | 0.162698 |
| `semantic_en` (`all-MiniLM`) | MovieLens orig (`A_Original`) | 0.004089 | — | 0.004930 | 0.040886 | 0.311738 | 0.050606 |
| `semantic_multi` | MovieLens orig (`A_Original`) | 0.002726 | — | 0.002921 | 0.027257 | 0.249229 | 0.042702 |
| `B1: tfidf_enriched` | 10 enriched + 9,732 orig | 0.005281 | 0.008131 | 0.007819 | 0.047700 | 0.573277 | 0.130979 |
| `Phase 8C: B_tfidf_enriched` | 200 simulated enriched (`mock_tmdb_catalog`) | 0.004600 | — | 0.007153 | 0.040886 | 0.571865 | 0.130979 |

---

## 3. Critical Scientific Integrity & Methodology Findings

1. **Temporal Validity Mismatch (Documented in Phase 8C)**:
   MovieLens interactions span **1996–2018**, whereas TMDB metadata reflects **2026** snapshots (post-interaction edits to keywords/overviews/popularity/language fields). Therefore, live TMDB-enriched MovieLens evaluation measures metadata-richness sensitivity, not leak-free historical prediction.
2. **Real Live TMDB vs Mock/Simulated Metadata Distinction**:
   - **Live TMDB Verified**: Only **36 `LIVE_VERIFIED`** MovieLens movies in `phase8d_pilot_run_002` (plus 1 live web-app enrichment test on `Interstellar` TMDB `#157336` in `d7af693`).
   - **Mock/Simulated**: Phase 8A (16 movies, mock transport), Phase 8B `B1`/`B2` (10 approved local mock-enriched movies), Phase 8C (200 simulated enrichments from existing MovieLens fields).
   - **Result**: There is currently **no large-scale live-TMDB-enriched MovieLens evaluation** (9,734 eligible movies would require ~19,468 HTTP requests / ~81 minutes at 4 RPS, not authorized or executed).
3. **Vietnamese Fallback Misclassification (Historical vs Current Code)**:
   - Historical `phase8d_pilot_run_002` artifacts logged `has_vi_title = 37/37` even though 19 were identical English fallbacks and logged `en-US` provenance.
   - PR #1 (`582234a`, 2026-11-26) fixed conservative `vi-VN` fallback classification and provenance recording in the application code (`tmdb_localization.py` + `metadata_staging_service.py`), verified by unit tests.
4. **Real-User Experiment Gap (CRITICAL for Graduation Defense)**:
   All metrics above are offline MovieLens evaluations. **Zero real-user A/B tests, SUS usability surveys, or human relevance evaluations** have been conducted on the MovSug web application.
