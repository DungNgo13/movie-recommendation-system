"""
Personalized Recommendation Engine

Uses cosine similarity between the user's preference vector and all movie
vectors to produce a ranked list of recommendations.

Handles cold-start by falling back to recently added movies.

Optional MMR (Maximum Marginal Relevance) re-ranking can be enabled via
environment variables to promote diversity in recommendation lists.
"""

import os
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sqlalchemy.orm import Session
from uuid import UUID

from .user_profile import (
    _get_watch_records,
    build_user_profile,
    compute_effective_user_interactions,
)
from .vectorizer import get_movie_vectors, _candidate_query
from ..favorite_service import get_user_favorite_ids
from ..rating_service import get_user_ratings
from .explainer import build_cold_start_explanation, build_grounded_user_explanation
from ...models.movie import Movie

# ─── Configuration ────────────────────────────────────────────────────────────
# Minimum watch progress percent to consider a movie "consumed" for exclusion.
# Users who watched < 80% (previewed/abandoned) can still see the movie recommended.
WATCH_EXCLUSION_PROGRESS_THRESHOLD = 80


def _mmr_config() -> tuple[bool, float, int]:
    """
    Read MMR configuration from environment variables.

    Returns:
        (enabled, lambda_param, candidate_pool_size)
    """
    enabled_raw = os.getenv("MMR_ENABLED", "false").strip().lower()
    enabled = enabled_raw in ("true", "1", "yes")
    lambda_param = float(os.getenv("MMR_LAMBDA", "0.5"))
    pool_size = int(os.getenv("MMR_CANDIDATE_POOL_SIZE", "100"))
    return enabled, lambda_param, pool_size


def get_user_excluded_movie_ids(
    db: Session,
    user_id: UUID,
    exclude_favorited: bool = True,
    exclude_rated: bool = True,
    exclude_watched: bool = True,
    watched_progress_threshold: int = WATCH_EXCLUSION_PROGRESS_THRESHOLD,
) -> set[str]:
    """
    Collect IDs of movies that should be excluded from recommendations (TF-IDF v1.1 - R1 Fix).

    Excludes:
      - Favorited movies (explicit user interest).
      - Explicitly rated movies (user has already watched and evaluated).
      - Substantially watched movies (progress >= watched_progress_threshold or is_completed=True).
        Movies merely clicked or previewed (< threshold) are NOT excluded.
    """
    exclude_ids: set[str] = set()

    if exclude_favorited:
        fav_ids = get_user_favorite_ids(db, user_id)
        exclude_ids.update(str(mid) for mid in fav_ids)

    if exclude_rated:
        ratings = get_user_ratings(db, user_id)
        exclude_ids.update(str(r.movie_id) for r in ratings)

    if exclude_watched:
        watch_records = _get_watch_records(db, user_id)
        for rec in watch_records:
            pct = rec.progress_percent or 0
            if getattr(rec, "is_completed", False) or pct >= watched_progress_threshold:
                exclude_ids.add(str(rec.movie_id))

    return exclude_ids


def get_recommendations(
    db: Session,
    user_id: UUID,
    top_n: int = 10,
    exclude_interacted: bool = True,
    exclude_rated: bool = True,
    exclude_watched: bool = True,
    watched_progress_threshold: int = WATCH_EXCLUSION_PROGRESS_THRESHOLD,
    suppress_negative: bool = True,
) -> list[dict]:
    """
    Generate personalized movie recommendations for a user.

    The candidate pool is determined by the RECOMMEND_ONLY_UPLOADED_MOVIES
    environment flag (see vectorizer.py).  When enabled, only movies with
    uploaded media are considered.

    Args:
        db: Database session
        user_id: Current user UUID
        top_n: Number of recommendations to return
        exclude_interacted: Master toggle to exclude seen movies
        exclude_rated: Exclude movies the user has rated (R1 fix)
        exclude_watched: Exclude movies the user watched >= threshold (R1 fix)
        watched_progress_threshold: Progress % for watch exclusion (default 80%)
        suppress_negative: Suppress positive signals from 1-2 star movies (R2 fix)

    Returns:
        List of dicts: { id, title, poster_url, release_year, score, reason }
    """
    # Build exclusion set (R1 Fix)
    exclude_ids: set[str] = set()
    if exclude_interacted:
        exclude_ids = get_user_excluded_movie_ids(
            db=db,
            user_id=user_id,
            exclude_favorited=True,
            exclude_rated=exclude_rated,
            exclude_watched=exclude_watched,
            watched_progress_threshold=watched_progress_threshold,
        )

    mmr_enabled, mmr_lambda, mmr_pool_size = _mmr_config()

    # ── Optional Semantic Embedding Strategy (Phase 8B) ───────────────────
    # Default strategy is "tfidf_v1_1". When RECOMMENDATION_STRATEGY is set to
    # a semantic model ("semantic_en" or "semantic_multi"), attempt to use
    # precomputed embedding artifacts; if missing, stale, or incompatible,
    # fall back safely to TF-IDF v1.1 without raising errors.
    from .semantic_engine import get_recommendation_strategy, try_get_semantic_recommendations

    strategy = get_recommendation_strategy()
    if strategy != "tfidf_v1_1":
        sem_movies, sem_info = try_get_semantic_recommendations(
            db=db,
            user_id=user_id,
            strategy=strategy,
            top_n=top_n,
            exclude_ids=exclude_ids,
            suppress_negative=suppress_negative,
            mmr_enabled=mmr_enabled,
            mmr_lambda=mmr_lambda,
            mmr_pool_size=mmr_pool_size,
        )
        if not sem_info.get("fallback", False):
            if sem_info.get("is_cold_start", False):
                return _cold_start_fallback(db, top_n, exclude_ids=exclude_ids)
            if sem_movies is not None:
                from ...schemas.movie import normalize_url
                _, pool_ids_sem = get_movie_vectors(db)
                interactions = compute_effective_user_interactions(
                    db,
                    user_id,
                    suppress_negative=suppress_negative,
                    valid_movie_ids=set(pool_ids_sem) if pool_ids_sem else None,
                )
                all_movies = db.query(Movie).all()
                movie_map_sem: dict[str, Movie] = {str(m.id): m for m in all_movies}
                positive_profile_movies = [
                    (movie_map_sem[mid], w, {})
                    for mid, w in interactions["movie_weights"].items()
                    if mid in movie_map_sem and w > 0
                ]
                top_scored_map = dict(sem_info.get("top_scored", []))
                sem_results = []
                for movie in sem_movies:
                    mid = str(movie.id)
                    score = float(top_scored_map.get(mid, 0.0))
                    release_year = movie.release_date.year if movie.release_date else None
                    reason_text, explanation_obj = build_grounded_user_explanation(
                        movie,
                        positive_profile_movies,
                        interactions["effective_summary"],
                        score,
                    )
                    sem_results.append({
                        "id": mid,
                        "title": movie.title,
                        "title_vi": getattr(movie, "title_vi", None),
                        "poster_url": normalize_url(movie.poster_path),
                        "release_year": release_year,
                        "age_rating": getattr(movie, "age_rating", None),
                        "score": round(score, 4),
                        "reason": reason_text,
                        "explanation": explanation_obj,
                    })
                return sem_results

    # ── TF-IDF v1.1 Production Baseline / Safe Fallback ───────────────────
    # Build user profile vector
    user_vector = build_user_profile(db, user_id, suppress_negative=suppress_negative)

    if user_vector is None:
        # Cold start → return deterministic recent movies as fallback (R3 fix)
        return _cold_start_fallback(db, top_n, exclude_ids=exclude_ids)

    # Get all movie vectors
    matrix, movie_ids = get_movie_vectors(db)
    if matrix is None:
        return []

    # Compute cosine similarity: user_vector vs all movie vectors
    scores = cosine_similarity(user_vector.reshape(1, -1), matrix).flatten()

    # Effective positive interactions matching the user vector (for grounded explanations)
    interactions = compute_effective_user_interactions(
        db,
        user_id,
        suppress_negative=suppress_negative,
        valid_movie_ids=set(movie_ids),
    )

    # Rank movies by score (descending), excluding seen items
    scored_movies: list[tuple[str, float]] = []
    for i, mid in enumerate(movie_ids):
        if mid not in exclude_ids:
            scored_movies.append((mid, float(scores[i])))

    scored_movies.sort(key=lambda x: x[1], reverse=True)

    # ── Optional MMR Re-ranking ───────────────────────────────────────
    if mmr_enabled and len(scored_movies) > 0:
        from ...recommendation_evaluation.mmr import mmr_rerank

        pool_size = min(mmr_pool_size, len(scored_movies))
        pool = scored_movies[:pool_size]
        pool_ids = [mid for mid, _ in pool]
        pool_scores = [s for _, s in pool]

        # Build item vectors for candidates in the pool
        id_to_idx = {mid: i for i, mid in enumerate(movie_ids)}
        item_vectors: dict[str, np.ndarray] = {}
        for mid in pool_ids:
            if mid in id_to_idx:
                idx = id_to_idx[mid]
                item_vectors[mid] = matrix[idx].toarray().flatten()

        top_movies = mmr_rerank(
            candidate_ids=pool_ids,
            candidate_scores=pool_scores,
            item_vectors=item_vectors,
            select_n=top_n,
            lambda_param=mmr_lambda,
        )
    else:
        top_movies = scored_movies[:top_n]

    # Pre-load all movies into a dict for fast lookup (avoids UUID/SQLite issues)
    all_movies = db.query(Movie).all()
    movie_map: dict[str, Movie] = {str(m.id): m for m in all_movies}
    positive_profile_movies = [
        (movie_map[mid], w, {})
        for mid, w in interactions["movie_weights"].items()
        if mid in movie_map and w > 0
    ]

    # Fetch movie details and build response
    from ...schemas.movie import normalize_url
    results = []
    for mid, score in top_movies:
        movie = movie_map.get(mid)
        if movie is None:
            continue

        release_year = None
        if movie.release_date:
            release_year = movie.release_date.year

        reason_text, explanation_obj = build_grounded_user_explanation(
            movie,
            positive_profile_movies,
            interactions["effective_summary"],
            score,
        )
        results.append({
            "id": str(movie.id),
            "title": movie.title,
            "title_vi": getattr(movie, "title_vi", None),
            "poster_url": normalize_url(movie.poster_path),
            "release_year": release_year,
            "age_rating": getattr(movie, "age_rating", None),
            "score": round(score, 4),
            "reason": reason_text,
            "explanation": explanation_obj,
        })

    return results


def _cold_start_fallback(
    db: Session,
    top_n: int,
    exclude_ids: set[str] | None = None,
) -> list[dict]:
    """
    Fallback for cold-start users: return the most recent movies
    from the candidate pool (respects RECOMMEND_ONLY_UPLOADED_MOVIES
    and caller-supplied ``exclude_ids``).

    TF-IDF v1.1 (R3 Fix):
      - Enforces user exclusion rules before LIMIT so excluded items never leak
        or consume Top-N slots (DEF-FIN05A-CS02).
      - Handles NULL release dates consistently across SQLite and PostgreSQL (NULLS LAST).
      - Deterministic tie-breaking on Movie.id ASC.
      - Accurate reason label ('Recently released movie').
    """
    query = _candidate_query(db)
    if exclude_ids:
        excluded_uuids: list[UUID] = []
        for raw_id in exclude_ids:
            try:
                excluded_uuids.append(raw_id if isinstance(raw_id, UUID) else UUID(str(raw_id)))
            except ValueError:
                continue
        if excluded_uuids:
            query = query.filter(Movie.id.notin_(excluded_uuids))

    movies = (
        query.order_by(Movie.release_date.desc().nulls_last(), Movie.id.asc())
        .limit(top_n)
        .all()
    )
    from ...schemas.movie import normalize_url
    reason_text, cold_explanation = build_cold_start_explanation()
    results = []
    for movie in movies:
        release_year = None
        if movie.release_date:
            release_year = movie.release_date.year
        results.append({
            "id": str(movie.id),
            "title": movie.title,
            "title_vi": getattr(movie, "title_vi", None),
            "poster_url": normalize_url(movie.poster_path),
            "release_year": release_year,
            "age_rating": getattr(movie, "age_rating", None),
            "score": 0.0,
            "reason": reason_text,
            "explanation": dict(cold_explanation),
        })
    return results

