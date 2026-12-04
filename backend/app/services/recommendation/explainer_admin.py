"""
Admin Recommendation Explainer Service

Produces a transparent diagnostic payload showing how the recommendation engine
scored movies for a specific user, strictly grounding metadata overlap claims in
effective positive user profile movies (respecting R2 suppression).
"""

from datetime import datetime, timezone
from uuid import UUID

import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session

from .engine import _mmr_config, get_user_excluded_movie_ids
from .explainer import compute_grounded_overlap
from .user_profile import (
    DECAY_RATE,
    RATING_WEIGHTS,
    WEIGHT_FAVORITE,
    WEIGHT_WATCH_MIN,
    _watch_weight,
    compute_effective_user_interactions,
)
from .vectorizer import get_movie_vectors
from ...models.movie import Movie
from ...models.user import User


def _days_since(dt: datetime | None) -> float:
    """Return how many days ago `dt` was. Returns 0.0 if dt is None."""
    if dt is None:
        return 0.0
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return max(0.0, (now - dt).total_seconds() / 86_400.0)


def _format_watch_breakdown(progress: int | None, watched_at: datetime | None) -> str:
    """Human-readable string explaining the two-factor watch weight formula."""
    pct = max(0, min(100, progress or 0))
    base = WEIGHT_WATCH_MIN + (pct / 100.0) * 2.0
    days = _days_since(watched_at)
    decay = 1.0 / (1.0 + days * DECAY_RATE)
    raw = base * decay
    return (
        f"base={base:.2f} (progress {pct}%)"
        f" × decay={decay:.2f} ({days:.1f} days ago)"
        f" = {raw:.2f}"
        + (" [capped at 3.0]" if raw > 3.0 else "")
    )


def _get_contributing_factors(
    movie: Movie,
    positive_profile_movies: list[tuple[Movie, float, dict]],
    positive_context_entries: list[dict],
) -> tuple[list[str], dict]:
    """
    Generate strictly grounded explanation factors comparing *movie* only against
    effective positive profile movies (`weight > 0`, R2-compliant).
    Never labels raw candidate metadata or R2-suppressed movies as matched.
    """
    overlap = compute_grounded_overlap(movie, positive_profile_movies)
    factors: list[str] = []

    if overlap["matched_genres"]:
        factors.append(f"Shared genres: {', '.join(overlap['matched_genres'])}")
    if overlap["matched_directors"]:
        factors.append(f"Shared director: {', '.join(overlap['matched_directors'])}")
    if overlap["matched_cast"]:
        factors.append(f"Shared cast: {', '.join(overlap['matched_cast'][:3])}")
    if overlap["matched_keywords"]:
        factors.append(f"Shared keywords: {', '.join(overlap['matched_keywords'][:5])}")

    if overlap["explanation_type"] == "profile_similarity_only":
        factors.append(
            "No direct genre/director/cast/keyword overlap; similarity driven by TF-IDF text/overview tokens."
        )

    # Top positive-weight in-pool interactions that shaped the preference vector
    sorted_interactions = sorted(
        positive_context_entries,
        key=lambda x: x["calculated_weight"],
        reverse=True,
    )
    for interaction in sorted_interactions[:3]:
        sig = interaction["signal_type"]
        w = interaction["calculated_weight"]
        t = interaction["movie_title"]
        if sig == "rating":
            factors.append(
                f"Profile influenced by your {interaction['raw_value']}★ rating of '{t}' (weight={w:.2f})"
            )
        elif sig == "favorite":
            factors.append(f"Profile influenced by your favorite: '{t}' (weight={w:.2f})")
        else:
            factors.append(
                f"Profile influenced by: '{t}' (watched {interaction['raw_value']}%, weight={w:.2f})"
            )

    return factors, overlap


def explain_recommendations(
    db: Session,
    user_id: UUID,
    top_n: int = 10,
) -> dict:
    """
    Run the recommendation pipeline and return a diagnostic payload with verified
    grounded evidence matching `build_user_profile` and R1/R2/R3 rules.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        return {"error": f"User {user_id} not found."}

    user_email = user.email

    interactions = compute_effective_user_interactions(db, user_id, suppress_negative=True)
    ratings = interactions["ratings"]
    fav_ids = set(interactions["fav_ids"])
    watch_records = interactions["watch_records"]
    disliked_movie_ids = interactions["disliked_movie_ids"]
    user_ratings_map = interactions["user_ratings_map"]
    raw_movie_weights = interactions["movie_weights"]

    all_movies = db.query(Movie).all()
    movie_map: dict[str, Movie] = {str(m.id): m for m in all_movies}

    signal_log: list[dict] = []

    for r in ratings:
        mid = str(r.movie_id)
        if r.rating in (1, 2):
            w = 0.0
            breakdown_note = (
                f"Rating {r.rating}/5 → weight 0.0 "
                "[disliked — suppresses positive signals from watch/favorite]"
            )
        else:
            w = RATING_WEIGHTS.get(r.rating, 0.0)
            breakdown_note = (
                f"Rating {r.rating}/5 → weight {w:.1f}"
                + (" [excluded — neutral/unweighted]" if w == 0 else "")
            )
        title = movie_map[mid].title if mid in movie_map else mid
        signal_log.append({
            "movie_id": mid,
            "movie_title": title,
            "signal_type": "rating",
            "raw_value": r.rating,
            "calculated_weight": round(w, 4),
            "weight_breakdown": breakdown_note,
        })

    for mid in fav_ids:
        title = movie_map[mid].title if mid in movie_map else mid
        if mid in disliked_movie_ids:
            w = 0.0
            breakdown_note = f"Favorite → weight 0.0 [suppressed by explicit {user_ratings_map[mid]}★ rating]"
        else:
            w = WEIGHT_FAVORITE
            breakdown_note = f"Favorite → fixed weight {w:.1f}"
        signal_log.append({
            "movie_id": mid,
            "movie_title": title,
            "signal_type": "favorite",
            "raw_value": "favorited",
            "calculated_weight": round(w, 4),
            "weight_breakdown": breakdown_note,
        })

    for rec in watch_records:
        mid = str(rec.movie_id)
        title = movie_map[mid].title if mid in movie_map else mid
        if mid in disliked_movie_ids:
            w = 0.0
            breakdown_note = (
                f"Watch progress {rec.progress_percent or 0}% → weight 0.0 "
                f"[suppressed by explicit {user_ratings_map[mid]}★ rating]"
            )
        else:
            w = _watch_weight(rec.progress_percent, rec.watched_at)
            breakdown_note = _format_watch_breakdown(rec.progress_percent, rec.watched_at)
        signal_log.append({
            "movie_id": mid,
            "movie_title": title,
            "signal_type": "watch",
            "raw_value": rec.progress_percent or 0,
            "calculated_weight": round(w, 4),
            "weight_breakdown": breakdown_note,
        })

    signal_log.sort(key=lambda x: x["calculated_weight"], reverse=True)

    is_cold_start = len(raw_movie_weights) == 0
    if is_cold_start:
        cold_reason = (
            "All user interactions were negative/suppressed (1-2 star ratings); no positive profile built."
            if signal_log
            else "User has no ratings, favorites, or watch history yet."
        )
        return {
            "user_id": str(user_id),
            "user_email": user_email,
            "algorithm_version": "TF-IDF + Cosine Similarity + Weighted User Profile v2",
            "is_cold_start": True,
            "cold_start_reason": cold_reason,
            "user_context": signal_log,
            "top_recommendations": [],
        }

    matrix, movie_ids = get_movie_vectors(db)
    if matrix is None:
        return {"error": "Movie vector matrix is empty. Add some movies first."}

    id_to_idx: dict[str, int] = {mid: i for i, mid in enumerate(movie_ids)}
    n_features = matrix.shape[1]

    for entry in signal_log:
        entry["in_candidate_pool"] = entry["movie_id"] in id_to_idx

    pool_interactions = compute_effective_user_interactions(
        db,
        user_id,
        suppress_negative=True,
        valid_movie_ids=set(id_to_idx.keys()),
    )
    pool_weights: dict[str, float] = pool_interactions["movie_weights"]

    user_vector = np.zeros(n_features, dtype=np.float64)
    total_weight = 0.0
    for mid, w in pool_weights.items():
        user_vector += w * matrix[id_to_idx[mid]].toarray().flatten()
        total_weight += w

    if total_weight == 0:
        return {
            "user_id": str(user_id),
            "user_email": user_email,
            "algorithm_version": "TF-IDF + Cosine Similarity + Weighted User Profile v2",
            "is_cold_start": True,
            "cold_start_reason": "No positive interactions matched the active recommendation candidate pool.",
            "user_context": signal_log,
            "top_recommendations": [],
        }

    user_vector /= total_weight
    norm = np.linalg.norm(user_vector)
    if norm > 0:
        user_vector /= norm

    scores = cosine_similarity(user_vector.reshape(1, -1), matrix).flatten()
    exclude_ids = get_user_excluded_movie_ids(db, user_id)

    scored: list[tuple[str, float]] = [
        (mid, float(scores[i]))
        for i, mid in enumerate(movie_ids)
        if mid not in exclude_ids
    ]
    scored.sort(key=lambda x: x[1], reverse=True)

    mmr_enabled, mmr_lambda, mmr_pool_size = _mmr_config()
    mmr_info: dict | None = None
    if mmr_enabled and len(scored) > 0:
        from ...recommendation_evaluation.mmr import mmr_rerank

        pool_size = min(mmr_pool_size, len(scored))
        pool = scored[:pool_size]
        pool_ids = [mid for mid, _ in pool]
        pool_scores = [s for _, s in pool]

        item_vectors: dict[str, np.ndarray] = {}
        for mid in pool_ids:
            if mid in id_to_idx:
                idx = id_to_idx[mid]
                item_vectors[mid] = matrix[idx].toarray().flatten()

        top_scored = mmr_rerank(
            candidate_ids=pool_ids,
            candidate_scores=pool_scores,
            item_vectors=item_vectors,
            select_n=top_n,
            lambda_param=mmr_lambda,
        )
        mmr_info = {
            "enabled": True,
            "lambda": mmr_lambda,
            "candidate_pool_size": pool_size,
            "note": (
                "Scores below are MMR objective values, not raw cosine similarity. "
                "MMR balances relevance and diversity via: "
                "MMR(i) = λ×Relevance(i) − (1−λ)×max_sim(i, selected)."
            ),
        }
    else:
        top_scored = scored[:top_n]

    from ...schemas.movie import normalize_url

    positive_profile_movies = [
        (movie_map[mid], w, {})
        for mid, w in pool_weights.items()
        if mid in movie_map and w > 0
    ]
    positive_context_entries = [
        entry
        for entry in signal_log
        if entry["calculated_weight"] > 0 and entry.get("in_candidate_pool", False)
    ]

    recommendations_out: list[dict] = []
    for rank, (mid, score) in enumerate(top_scored, start=1):
        movie = movie_map.get(mid)
        if movie is None:
            continue

        factors, grounded_evidence = _get_contributing_factors(
            movie=movie,
            positive_profile_movies=positive_profile_movies,
            positive_context_entries=positive_context_entries,
        )

        recommendations_out.append({
            "rank": rank,
            "movie_id": str(movie.id),
            "movie_title": movie.title,
            "genres": movie.genres or [],
            "cast": movie.cast or [],
            "keywords": movie.keywords or [],
            "director": movie.director,
            "release_year": movie.release_date.year if movie.release_date else None,
            "poster_url": normalize_url(movie.poster_path),
            "total_score": round(score, 6),
            "score_interpretation": (
                "Very strong match" if score >= 0.5 else
                "Strong match" if score >= 0.3 else
                "Good match" if score >= 0.15 else
                "Weak match"
            ),
            "contributing_factors": factors,
            "grounded_evidence": grounded_evidence,
        })

    from .semantic_engine import get_recommendation_strategy
    configured_strategy = get_recommendation_strategy()

    payload = {
        "user_id": str(user_id),
        "user_email": user_email,
        "algorithm_version": "TF-IDF + Cosine Similarity + Weighted User Profile v2",
        "configured_strategy": configured_strategy,
        "active_strategy": "tfidf_v1_1",
        "is_cold_start": False,
        "algorithm_summary": (
            "1) Build a text profile for each movie (title×2, overview, genres, "
            "cast, keywords×2, director). "
            "2) Fit a TF-IDF vectorizer on all profiles → sparse feature matrix. "
            "3) Compute a weighted average of movie vectors for movies this user "
            "interacted with (weight = explicit rating OR implicit watch progress × time decay). "
            "4) L2-normalise the user vector. "
            "5) Rank all movies by cosine similarity to the user vector."
        ),
        "user_context": signal_log,
        "weight_summary": {
            "total_signals": len(signal_log),
            "unique_movies_in_profile": len(pool_weights),
            "highest_weight_movie": positive_context_entries[0]["movie_title"] if positive_context_entries else None,
            "highest_weight_value": positive_context_entries[0]["calculated_weight"] if positive_context_entries else None,
        },
        "top_recommendations": recommendations_out,
    }
    if mmr_info is not None:
        payload["mmr_reranking"] = mmr_info
    return payload
