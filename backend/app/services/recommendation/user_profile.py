"""
User Preference Profile Builder

Constructs a user preference vector by combining the TF-IDF movie vectors
of movies the user has interacted with, weighted by interaction type.
"""

from datetime import datetime, timezone
from uuid import UUID

import numpy as np
from sqlalchemy.orm import Session

from ..favorite_service import get_user_favorite_ids
from ..rating_service import get_user_ratings
from .vectorizer import get_movie_vectors
from ...models.watch_history import WatchHistory

# ─── Weight constants ──────────────────────────────────────────────────────────
WEIGHT_FAVORITE = 3.0   # explicit: user saved the movie
WEIGHT_WATCH_MIN = 1.0  # implicit base: user started the movie (0 % progress)
WEIGHT_WATCH_MAX = 3.0  # implicit cap: prevents watch from outscoring 5-star

# Rating weights: key = rating value (1–5)
RATING_WEIGHTS = {
    1: 0.0,   # disliked → exclude
    2: 0.0,   # disliked → exclude
    3: 1.0,   # neutral
    4: 3.0,   # liked
    5: 5.0,   # loved
}

# Time-decay rate: 0.05 means 20 days ≈ half-weight, 40 days ≈ one-third weight.
DECAY_RATE = 0.05


def _watch_weight(progress_percent: int | None, watched_at: datetime | None) -> float:
    """Compute the watch-event weight from progress scaling and time decay."""
    pct = max(0, min(100, progress_percent or 0))
    base = WEIGHT_WATCH_MIN + (pct / 100.0) * 2.0

    if watched_at is not None:
        now = datetime.now(timezone.utc)
        if watched_at.tzinfo is None:
            watched_at = watched_at.replace(tzinfo=timezone.utc)
        days_since = max(0.0, (now - watched_at).total_seconds() / 86_400.0)
        decay = 1.0 / (1.0 + days_since * DECAY_RATE)
    else:
        decay = 1.0

    raw = base * decay
    return min(raw, WEIGHT_WATCH_MAX)


def _get_watch_records(db: Session, user_id: UUID) -> list[WatchHistory]:
    """Return full WatchHistory rows for the user."""
    return (
        db.query(WatchHistory)
        .filter(WatchHistory.user_id == user_id)
        .all()
    )


def compute_effective_user_interactions(
    db: Session,
    user_id: UUID,
    *,
    suppress_negative: bool = True,
    valid_movie_ids: set[str] | None = None,
) -> dict:
    """
    Single source of truth for computing effective per-movie positive weights
    across ratings, favorites, and watch history under rule R2.

    Both ``build_user_profile()`` and explanation builders reuse this result
    so explanations strictly reflect the real active preference profile.
    """
    ratings = get_user_ratings(db, user_id)
    fav_ids = get_user_favorite_ids(db, user_id)
    watch_records = _get_watch_records(db, user_id)

    movie_weights: dict[str, float] = {}
    disliked_movie_ids: set[str] = set()
    user_ratings_map: dict[str, int] = {}
    dominant_signal_by_movie: dict[str, tuple[str, float, object]] = {}

    effective_ratings = 0
    effective_favorites = 0
    effective_watched = 0
    suppressed_count = 0

    def _consider_signal(mid: str, sig_type: str, weight: float, raw_val: object) -> None:
        nonlocal effective_ratings, effective_favorites, effective_watched
        if valid_movie_ids is not None and mid not in valid_movie_ids:
            return
        if weight <= 0:
            return
        prev = movie_weights.get(mid, 0.0)
        movie_weights[mid] = max(prev, weight)
        if sig_type == "rating":
            effective_ratings += 1
        elif sig_type == "favorite":
            effective_favorites += 1
        else:
            effective_watched += 1
        cur_dom = dominant_signal_by_movie.get(mid)
        if cur_dom is None or weight > cur_dom[1]:
            dominant_signal_by_movie[mid] = (sig_type, weight, raw_val)

    # Signal 1: Star ratings (evaluated first so 1-2 star ratings suppress R2 signals)
    for r in ratings:
        mid = str(r.movie_id)
        user_ratings_map[mid] = r.rating
        if r.rating in (1, 2):
            disliked_movie_ids.add(mid)
            continue
        weight = RATING_WEIGHTS.get(r.rating, 0.0)
        if weight > 0:
            _consider_signal(mid, "rating", weight, r.rating)

    # Signal 2: Favorites
    for mid in fav_ids:
        if suppress_negative and mid in disliked_movie_ids:
            if valid_movie_ids is None or mid in valid_movie_ids:
                suppressed_count += 1
            continue
        _consider_signal(mid, "favorite", WEIGHT_FAVORITE, "favorited")

    # Signal 3: Watch history
    for record in watch_records:
        mid = str(record.movie_id)
        if suppress_negative and mid in disliked_movie_ids:
            if valid_movie_ids is None or mid in valid_movie_ids:
                suppressed_count += 1
            continue
        weight = _watch_weight(record.progress_percent, record.watched_at)
        _consider_signal(mid, "watch", weight, record.progress_percent or 0)

    return {
        "ratings": ratings,
        "fav_ids": fav_ids,
        "watch_records": watch_records,
        "disliked_movie_ids": disliked_movie_ids,
        "user_ratings_map": user_ratings_map,
        "movie_weights": movie_weights,
        "dominant_signal_by_movie": dominant_signal_by_movie,
        "effective_summary": {
            "ratings_count": effective_ratings,
            "favorites_count": effective_favorites,
            "watched_count": effective_watched,
            "effective_movie_count": len(movie_weights),
            "raw_ratings_count": len(ratings),
            "raw_favorites_count": len(fav_ids),
            "raw_watched_count": len(watch_records),
            "suppressed_count": suppressed_count,
            "has_profile": len(movie_weights) > 0,
        },
    }


def build_user_profile(
    db: Session,
    user_id: UUID,
    suppress_negative: bool = True,
) -> np.ndarray | None:
    """
    Build an L2-normalized user preference vector from effective positive interactions.
    """
    matrix, movie_ids = get_movie_vectors(db)
    if matrix is None or len(movie_ids) == 0:
        return None

    n_features = matrix.shape[1]
    id_to_idx: dict[str, int] = {mid: i for i, mid in enumerate(movie_ids)}

    interactions = compute_effective_user_interactions(
        db,
        user_id,
        suppress_negative=suppress_negative,
        valid_movie_ids=set(id_to_idx.keys()),
    )
    movie_weights: dict[str, float] = interactions["movie_weights"]

    if not movie_weights:
        return None

    user_vector = np.zeros(n_features, dtype=np.float64)
    total_weight = 0.0

    for mid, weight in movie_weights.items():
        idx = id_to_idx[mid]
        user_vector += weight * matrix[idx].toarray().flatten()
        total_weight += weight

    if total_weight == 0:
        return None

    user_vector /= total_weight

    norm = np.linalg.norm(user_vector)
    if norm > 0:
        user_vector /= norm

    return user_vector


def get_interaction_summary(db: Session, user_id: UUID) -> dict:
    """
    Returns an interaction summary used by the explainer layer, reflecting both
    effective positive counts (after R2 suppression) and raw counts.
    """
    interactions = compute_effective_user_interactions(db, user_id, suppress_negative=True)
    summary = dict(interactions["effective_summary"])
    return summary
