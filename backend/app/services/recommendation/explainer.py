"""
Grounded Explanation Layer for Recommendations (P0-11).

Computes verified metadata overlaps ONLY against effective positive user profile
movies (never R2-suppressed 1-2 star movies or unverified candidate attributes),
and preserves scientific accuracy between metadata overlap, generic profile
similarity, and deterministic cold-start fallbacks.
"""

from __future__ import annotations

from typing import Any


COLD_START_REASON_TEXT = (
    "Recently released movie — rate or favorite some movies for personalized picks!"
)


def _norm(value: object) -> str:
    if value is None:
        return ""
    return " ".join(str(value).strip().split()).casefold()


def _dedup_list(values: list | None) -> list[tuple[str, str]]:
    """Return [(normalized_key, display_label)] preserving order without case-duplicates."""
    if not values or not isinstance(values, list):
        return []
    seen: set[str] = set()
    out: list[tuple[str, str]] = []
    for item in values:
        label = " ".join(str(item).strip().split())
        key = label.casefold()
        if label and key not in seen:
            seen.add(key)
            out.append((key, label))
    return out


def compute_grounded_overlap(
    candidate_movie,
    positive_profile_movies: list[tuple[Any, float, dict]],
    *,
    dominant_signal: str | None = None,
) -> dict:
    """
    Compute verified shared metadata between *candidate_movie* and the user's
    effective positive profile movies ``[(Movie, weight, meta), ...]`` (weight > 0).
    """
    if not positive_profile_movies:
        return {
            "explanation_type": "cold_start_recent",
            "is_cold_start": True,
            "dominant_signal": None,
            "matched_genres": [],
            "matched_directors": [],
            "matched_cast": [],
            "matched_keywords": [],
            "reference_movies": [],
            "reference_movies_vi": [],
            "note": "No positive user profile exists; deterministic cold-start fallback applied.",
        }

    # Accumulate maximum supporting profile weight per normalized attribute key
    genre_weights: dict[str, float] = {}
    director_weights: dict[str, float] = {}
    cast_weights: dict[str, float] = {}
    keyword_weights: dict[str, float] = {}

    profile_sets: list[tuple[Any, float, dict[str, set[str]]]] = []
    for src_movie, weight, _meta in positive_profile_movies:
        if weight <= 0 or src_movie is None:
            continue
        g_set = {k for k, _ in _dedup_list(getattr(src_movie, "genres", None))}
        c_set = {k for k, _ in _dedup_list(getattr(src_movie, "cast", None))}
        kw_set = {k for k, _ in _dedup_list(getattr(src_movie, "keywords", None))}
        d_raw = getattr(src_movie, "director", None) or ""
        d_key = _norm(d_raw)
        d_set = {d_key} if d_key else set()

        for k in g_set:
            genre_weights[k] = max(genre_weights.get(k, 0.0), weight)
        for k in d_set:
            director_weights[k] = max(director_weights.get(k, 0.0), weight)
        for k in c_set:
            cast_weights[k] = max(cast_weights.get(k, 0.0), weight)
        for k in kw_set:
            keyword_weights[k] = max(keyword_weights.get(k, 0.0), weight)

        profile_sets.append(
            (src_movie, weight, {"g": g_set, "d": d_set, "c": c_set, "k": kw_set})
        )

    cand_genres = _dedup_list(getattr(candidate_movie, "genres", None))
    cand_cast = _dedup_list(getattr(candidate_movie, "cast", None))
    cand_keywords = _dedup_list(getattr(candidate_movie, "keywords", None))
    cand_dir_label = " ".join(str(getattr(candidate_movie, "director", None) or "").strip().split())
    cand_dir_key = cand_dir_label.casefold()

    matched_genres = [
        lbl
        for key, lbl in sorted(
            cand_genres,
            key=lambda kv: (-genre_weights.get(kv[0], 0.0), kv[1].casefold()),
        )
        if key in genre_weights
    ]
    matched_directors = (
        [cand_dir_label] if cand_dir_key and cand_dir_key in director_weights else []
    )
    matched_cast = [
        lbl
        for key, lbl in sorted(
            cand_cast,
            key=lambda kv: (-cast_weights.get(kv[0], 0.0), kv[1].casefold()),
        )
        if key in cast_weights
    ]
    matched_keywords = [
        lbl
        for key, lbl in sorted(
            cand_keywords,
            key=lambda kv: (-keyword_weights.get(kv[0], 0.0), kv[1].casefold()),
        )
        if key in keyword_weights
    ]

    matched_g_keys = {g.casefold() for g in matched_genres}
    matched_d_keys = {d.casefold() for d in matched_directors}
    matched_c_keys = {c.casefold() for c in matched_cast}
    matched_kw_keys = {k.casefold() for k in matched_keywords}

    # Reference movies: positive profile movies sharing at least one verified attribute
    supporting_movies: list[tuple[Any, float]] = []
    for src_movie, weight, sets in profile_sets:
        if (
            (sets["g"] & matched_g_keys)
            or (sets["d"] & matched_d_keys)
            or (sets["c"] & matched_c_keys)
            or (sets["k"] & matched_kw_keys)
        ):
            supporting_movies.append((src_movie, weight))

    supporting_movies.sort(
        key=lambda mw: (-mw[1], (getattr(mw[0], "title", "") or "").casefold())
    )
    ref_titles: list[str] = []
    ref_titles_vi: list[str] = []
    for src_movie, _ in supporting_movies[:2]:
        title = getattr(src_movie, "title", None)
        title_vi = getattr(src_movie, "title_vi", None) or title
        if title and title not in ref_titles:
            ref_titles.append(title)
            ref_titles_vi.append(title_vi or title)

    has_overlap = bool(
        matched_genres or matched_directors or matched_cast or matched_keywords
    )
    return {
        "explanation_type": (
            "grounded_metadata_overlap" if has_overlap else "profile_similarity_only"
        ),
        "is_cold_start": False,
        "dominant_signal": dominant_signal,
        "matched_genres": matched_genres,
        "matched_directors": matched_directors,
        "matched_cast": matched_cast,
        "matched_keywords": matched_keywords,
        "reference_movies": ref_titles,
        "reference_movies_vi": ref_titles_vi,
        "note": (
            "Verified shared metadata against positive profile movies (R2 respected)."
            if has_overlap
            else "No direct genre/director/cast/keyword overlap; ranking reflects TF-IDF profile similarity."
        ),
    }


def _dominant_signal(interaction_summary: dict) -> str | None:
    ratings_count = interaction_summary.get("ratings_count", 0)
    favorites_count = interaction_summary.get("favorites_count", 0)
    watched_count = interaction_summary.get("watched_count", 0)

    if ratings_count > 0 and ratings_count >= favorites_count:
        return "rating"
    if favorites_count > 0:
        return "favorite"
    if watched_count > 0:
        return "watch"
    return None


def generate_reason(interaction_summary: dict, score: float) -> str:
    """
    Generate a concise profile-level similarity explanation without claiming
    unverified attribute overlaps.
    """
    if "has_profile" in interaction_summary and not interaction_summary["has_profile"]:
        return "Recommended for you"

    sig = _dominant_signal(interaction_summary)
    if sig == "rating":
        source = "Based on your ratings"
    elif sig == "favorite":
        source = "Based on your favorites"
    elif sig == "watch":
        source = "Similar to movies you watched"
    else:
        return "Recommended for you"

    if score >= 0.5:
        confidence = "Strong match"
    elif score >= 0.2:
        confidence = "Good match"
    else:
        confidence = "You might like this"

    return f"{source} · {confidence}"


def build_cold_start_explanation() -> tuple[str, dict]:
    """Return canonical R3 cold-start reason text and structured explanation payload."""
    return COLD_START_REASON_TEXT, {
        "explanation_type": "cold_start_recent",
        "is_cold_start": True,
        "dominant_signal": None,
        "matched_genres": [],
        "matched_directors": [],
        "matched_cast": [],
        "matched_keywords": [],
        "reference_movies": [],
        "reference_movies_vi": [],
        "note": "Deterministic cold-start fallback ordered by release date (no positive user profile).",
    }


def build_grounded_user_explanation(
    candidate_movie,
    positive_profile_movies: list[tuple[Any, float, dict]],
    effective_summary: dict,
    score: float,
) -> tuple[str, dict]:
    """
    Build user-facing `(reason_text, explanation_dict)` grounded strictly in the
    user's effective positive profile movies.
    """
    dom = _dominant_signal(effective_summary)
    overlap = compute_grounded_overlap(
        candidate_movie,
        positive_profile_movies,
        dominant_signal=dom,
    )

    if overlap["is_cold_start"]:
        return build_cold_start_explanation()

    if overlap["explanation_type"] == "grounded_metadata_overlap":
        segments: list[str] = []
        if overlap["matched_genres"]:
            segments.append(f"Shared genres: {', '.join(overlap['matched_genres'][:3])}")
        if overlap["matched_directors"]:
            segments.append(f"Shared director: {', '.join(overlap['matched_directors'][:1])}")
        if overlap["matched_cast"]:
            segments.append(f"Shared cast: {', '.join(overlap['matched_cast'][:2])}")
        if overlap["matched_keywords"] and len(segments) < 2:
            segments.append(f"Shared themes: {', '.join(overlap['matched_keywords'][:3])}")
        reason_text = " · ".join(segments)
        return reason_text, overlap

    return generate_reason(effective_summary, score), overlap
