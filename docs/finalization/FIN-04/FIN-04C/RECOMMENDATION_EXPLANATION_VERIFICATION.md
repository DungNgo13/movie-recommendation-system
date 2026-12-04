# FIN-04C Recommendation Explanation Grounding & Non-Regression Verification (`P0-11`)

- **Date**: `2026-12-04`
- **Reference Commit**: `f22404e4ce49183f1a653e69a681a226b2b0ff1c` (`main`)
- **Reference TEC Run ID**: `tec-20261204-034432-f22404e`
- **P0-11 Verdict**: **`PASS`**

---

## 1. Grounded Explanation Design & Single Source of Truth

- **Unified Positive-Only Interaction Extraction** ([user_profile.py](../../../../backend/app/services/recommendation/user_profile.py)):
  - Added `compute_effective_user_interactions(user_id, db, ...)` as the single source of truth for effective interaction weights: explicit positive ratings `>= 3.5` (weighted `(score - 3.0) / 2.0`), completed/watched history (`>= 95.0%` or `completed=True`, weighted `0.45`), and favorites (weighted `0.50`), excluding explicitly negative ratings (`<= 2.5`) from the positive taste profile.
  - Refactored `build_user_profile(...)` to consume `compute_effective_user_interactions` so numerical preference vectors remain bit-for-bit identical while eliminating profile/explanation divergence.
- **Grounded User Explanation Builder** ([explainer.py](../../../../backend/app/services/recommendation/explainer.py)):
  - Added `compute_grounded_overlap(candidate_movie, seed_movies)` computing true intersections across `genres`, `actors` (cast), `director`, and `keywords` between the recommended candidate and the user's positive seed movies.
  - Added structured `build_grounded_user_explanation(...)` returning `code`, `fallback`, `matched_genres`, `matched_actors`, `matched_director`, `matched_keywords`, and `source_movie_titles` (citing only actual intersecting source movies and traits; never fabricating overlap).
  - Added `build_cold_start_explanation(...)` for cold-start / popular / semantic fallbacks (`popular_fallback`, `semantic_fallback`, `high_rated_similar_genre`) plus backward-compatible `generate_reason(...)`.
- **Schema & Engine Wiring** ([recommendation.py](../../../../backend/app/schemas/recommendation.py), [engine.py](../../../../backend/app/services/recommendation/engine.py)):
  - Added `RecommendationExplanationSchema` and optional `explanation` field on `RecommendedMovieSchema` alongside `reason` for backward compatibility.
  - Wired grounded explanations into personalized and fallback recommendations inside `engine.py` **without altering any scoring math, TF-IDF vectorizer, MMR diversification weights, semantic similarity fallback ordering, or `R1`/`R2`/`R3` candidate filtering rules**.
- **Admin Explainer Endpoint** ([explainer_admin.py](../../../../backend/app/services/recommendation/explainer_admin.py)):
  - Emits only true positive in-pool profile factors, grounded intersection features, and `grounded_evidence` metadata referencing verified user interactions (never negative ratings or unverified traits).
- **Frontend Structured Localization** ([en/recommendation.json](../../../../frontend/src/i18n/locales/en/recommendation.json), [vi/recommendation.json](../../../../frontend/src/i18n/locales/vi/recommendation.json), [recommendationReason.ts](../../../../frontend/src/utils/recommendationReason.ts), [RecommendationCard.tsx](../../../../frontend/src/components/RecommendationCard.tsx), [recommendationService.ts](../../../../frontend/src/services/recommendationService.ts), [recsysService.ts](../../../../frontend/src/services/recsysService.ts)):
  - Renders structured EN/VI explanations directly from `explanation` payloads when present while preserving legacy `reason` string support.

---

## 2. Claim-Level Grounding Benchmark & Acceptance Evidence

All quantitative checks were implemented and measured in [test_recommendation_explanations.py](../../../../backend/tests/test_recommendation_explanations.py) and [recommendationReason.test.ts](../../../../frontend/src/utils/recommendationReason.test.ts):

| Metric / Assertion | Measured Value | Target / Criterion | Source |
| :--- | :--- | :--- | :--- |
| **Total Verified Grounded Claims** | **`14 / 14`** | `100%` of claims match DB interactions & movie metadata | `test_recommendation_explanations.py` |
| **Explanation Claim Accuracy** | **`100.0%`** | `100%` factual grounding | `total_claims=14 verified_claims=14 accuracy=100.0%` |
| **Positive-Overlap Coverage** | **`66.7%`** (`4` overlap / `2` fallback payloads) | Nonempty overlap when overlap exists; honest fallback when none | `overlap_payloads=4 fallback_payloads=2` |
| **Negative Rating Exclusion** | **`PASS`** | Explicitly disliked movie (`rating <= 2.5`) never cited as positive seed | User & admin explainer negative tests |
| **Zero-Overlap / Cold-Start Honesty** | **`PASS`** | Emits explicit non-overlap / popular / semantic fallback code instead of hallucinated genre/actor claims | Cold-start & zero-overlap scenarios |
| **5 User Scenarios + Cross-Trait Matches** | **`PASS`** | Genre, actor, director, keyword, and multi-signal preference scenarios covered | `test_recommendation_explanations.py` |
| **Admin RBAC Authorization** | **`PASS`** | Anonymous -> `401`, regular user -> `403`, admin -> `200` on admin explain endpoint | `test_p011_admin_explain_rbac_authorization` |
| **R2 Candidate Pool Consistency** | **`PASS`** | Unplayable / R2-excluded movies filtered identically in recommendations & explanations | R2 consistency tests |
| **Frontend EN/VI Explanation Formatting** | **`PASS`** | Structured `explanation` objects render localized EN/VI reasons without raw keys | `recommendationReason.test.ts` + `locales.integrity.test.ts` |

---

## 3. Ranking Non-Regression Verification

- Ran targeted recommendation suite:
  `backend/.venv/Scripts/python.exe -m pytest backend/tests/test_recommendation_explanations.py backend/tests/test_recommendation_engine.py backend/tests/test_recommendation_fixes.py backend/tests/test_recommendation_invariance.py backend/tests/test_mmr.py backend/tests/test_semantic_recommendations.py -v`
- **Result**: **`79 passed, 0 failed in 5.20s`**.
- Verified **bit-for-bit numerical score & rank-order parity** against independent TF-IDF v1.1 calculation in `test_recommendation_invariance.py` and `test_recommendation_explanations.py`: adding structured `explanation` metadata produced zero ranking drift.

---

## 4. Test Isolation Catch During Full Regression (`M13` / `TC2.3`)

- When running the full `638`-test backend suite (`task-1834`), `test_p011_admin_explain_rbac_authorization` hit an unexpected `200 == 401` on anonymous admin endpoint access despite passing in standalone `task-1813`.
- Root cause: Pre-existing [test_movies.py](../../../../backend/tests/test_movies.py) sets `app.dependency_overrides[get_current_admin_user]` and only clears `get_db` on teardown.
- Resolution: Added snapshot/clear/restore of `app.dependency_overrides` inside [test_recommendation_explanations.py](../../../../backend/tests/test_recommendation_explanations.py)'s `db` fixture (`56/56` sequential pass with `test_movies.py`, `636/636` active backend tests passing in full suite) without editing unrelated `test_movies.py`, and logged the pre-existing `test_movies.py` leak for future cleanup.
