# Recommendation & Research Scope Decision — MovSug Finalization (FIN-02 v1.1)

| Field | Value |
|---|---|
| **Document Status** | **`OWNER_APPROVED`** (`DEC-07` & `DEC-08` approved `2026-12-02`; `supervisor_approval: PENDING`) |
| **Date** | `2026-12-02` (UTC+7) |
| **Reference Audit Commit** | `ee6b7f7ec32ac22a2b25674fc1d392ee6d5315c0` |
| **Evidentiary Basis** | [FIN-01 RECOMMENDATION_EVIDENCE_AUDIT.md](../FIN-01/RECOMMENDATION_EVIDENCE_AUDIT.md) |

---

## 1. Core Recommendation Scope Decision (`DEC-07`)

### 1.1 Production Default (`MUST`)
**Approved Production Default**: **`TF-IDF v1.1 + Cosine Similarity`** (`RECOMMENDATION_STRATEGY=tfidf_v1_1`, `MMR_ENABLED=false`).

**Mandatory Production Capabilities**:
1. Weighted user preference profile (`5★=5.0, 4★=3.0, 3★=1.0`, favorite `3.0`, watch `1.0–3.0` with inverse-linear time decay).
2. **R1** seen-item exclusion (favorited, rated, substantially watched `>= 80%` or `is_completed`).
3. **R2** negative-feedback precedence (`1–2★` ratings suppress favorite/watch positive signals).
4. **R3** deterministic cold-start fallback (`release_date DESC NULLS LAST, id ASC`).
5. Playable candidate-pool filtering (`RECOMMEND_ONLY_UPLOADED_MOVIES`).
6. **Grounded user-facing explanations** (`MUST`, `P0-11`).
7. Correct behavior with sparse and empty interaction histories.

### 1.2 Preserved Supporting Capabilities (`SHOULD`)
- **Admin Recsys Explainer** (`/api/v1/admin/recommendations/explain/{user_id}` — updated in `P0-11` for true overlap grounding).
- **Existing Human-in-the-Loop TMDB Enrichment Workflow** (live-verified at `d7af693`).
- **Existing Offline Evaluation Framework & TEC** (`backend/app/recommendation_evaluation/` + `test_center/`).

### 1.3 Preserved Optional Research Extensions (`COULD`)
Existing code **MUST NOT be deleted**, and remains optional/non-default:
- **MMR Diversity Re-ranking (`MMR_ENABLED`)**: Preserved for diversity experiments (`ILD@10` `0.571865 → 0.867696`).
- **Semantic Embeddings (`semantic_en`, `semantic_multi`)**: Preserved behind feature flag with safe TF-IDF fallback.
- **Existing TMDB Enrichment Research Infrastructure**: Preserved; **no additional live TMDB experiments are authorized (`DEC-07`)**.

### 1.4 Explicitly Out of Scope (`WON'T`)
- New hybrid (collaborative filtering / deep learning) recommendation engine.
- Large-scale live TMDB enrichment across the 9,742-movie MovieLens catalog.

---

## 2. Controlled Real-User Study Scope Decision (`DEC-08`)

- **Approved Target Sample**: **15 real target users** belonging to the intended movie-streaming user population (not only classmates for a Level 5 claim).
- **Design & Acceptance Targets**: Predefined eligibility criteria, informed consent, anonymous IDs, scripted tasks (`>= 90%` task completion target), task duration, observed errors, standard 10-item `SUS` questionnaire (`>= 80` target), recommendation relevance & explanation usefulness feedback, defect/improvement register, and **at least one implemented improvement cycle with quantitative before-and-after comparison**.
- **Schedule Split**: Study protocol & criteria finalized in **FIN-03** (`USER_STUDY_PROTOCOL.md`); recruitment, execution, improvement cycle, and analysis executed in **FIN-05**. Sample target `15` is a planned target, NOT an achieved baseline.

---

## 3. Epistemic Classification & Prohibited Claims

| Evidence Category | Verified Scope (`ee6b7f7`) | Key Verified Facts | Mandatory Reporting Guardrail |
|---|---|---|---|
| **Executed Offline Experiments** *(imported historical artifacts)* | MovieLens `ml-latest-small` (`9,742` movies, `587` test users, split SHA-256 `48cc8f10...`) | `TF-IDF v1.0 → v1.1`: `NDCG@10` `0.003738 → 0.007153` (`p=0.000359`). `MMR`: `ILD@10` `0.572 → 0.868`, `NDCG@10` `p>=0.073`. `Semantic`: `0.004930` / `0.002921` < `TF-IDF v1.1`. | **DO NOT** claim statistically significant MMR ranking improvement; **DO NOT** claim Semantic outperforms TF-IDF. |
| **Mock & Simulated Enrichment** | Phase 8A (`16` mocked), Phase 8B `B2` (`10` movies, `NOT ENOUGH EVIDENCE`), Phase 8C (`200` simulated, `INSUFFICIENT EVIDENCE`, `A==B`) | No live TMDB lift demonstrated on MovieLens ranking. | **DO NOT** claim mocked TMDB enrichment proves live recommendation-quality improvement. |
| **Live-Verified Metadata** | Phase 8D.6 `run_002` (`36/40 LIVE_VERIFIED`, `74/100` HTTP via 4G WAN) + `d7af693` (`Interstellar` `#157336`) | Phase 8E verified `18/37` (48.6%) authentic VI titles, `19/37` (51.4%) EN fallback, `12/37` (32.4%) authentic VI overviews. | Accurate pilot/workflow proof; **DO NOT** extrapolate to full 9,742-movie live coverage. |
| **Unverified Live Runtime & User Study** | Production VPS recommendations & 15-user study | `0` real-user evaluations at `ee6b7f7`; MovieLens (1996–2018) vs TMDB (2026) temporal mismatch documented. | Explicitly disclose as open until FIN-05 execution completes. |
