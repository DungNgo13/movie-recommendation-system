from pydantic import BaseModel, Field
from typing import List, Literal, Optional


class RecommendationExplanationSchema(BaseModel):
    explanation_type: Literal[
        "grounded_metadata_overlap",
        "profile_similarity_only",
        "cold_start_recent",
    ]
    is_cold_start: bool
    dominant_signal: Optional[Literal["rating", "favorite", "watch"]] = None
    matched_genres: List[str] = Field(default_factory=list)
    matched_directors: List[str] = Field(default_factory=list)
    matched_cast: List[str] = Field(default_factory=list)
    matched_keywords: List[str] = Field(default_factory=list)
    reference_movies: List[str] = Field(default_factory=list)
    reference_movies_vi: List[str] = Field(default_factory=list)
    note: str = ""


class RecommendedMovieSchema(BaseModel):
    id: str
    title: str
    title_vi: Optional[str] = None
    poster_url: Optional[str] = None
    release_year: Optional[int] = None
    age_rating: str | None = None
    score: float
    reason: str
    explanation: Optional[RecommendationExplanationSchema] = None
