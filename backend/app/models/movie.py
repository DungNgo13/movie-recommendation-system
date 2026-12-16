import uuid
from sqlalchemy import Column, String, Text, Date, Integer, Boolean, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID, JSON
from ..database import Base

class Movie(Base):
    __tablename__ = "movies"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(255), index=True, nullable=False)
    overview = Column(Text, nullable=True)
    release_date = Column(Date, nullable=True)
    genres = Column(JSON, nullable=True)       # list of genre strings, e.g. ["Action", "Drama"]
    cast = Column(JSON, nullable=True)         # list of actor names (top-billed), e.g. ["Tom Hanks"]
    keywords = Column(JSON, nullable=True)     # list of thematic tags,  e.g. ["heist", "based on true story"]
    director = Column(String(100), nullable=True)
    poster_path = Column(String(255), nullable=True)
    backdrop_path = Column(String(255), nullable=True)
    video_source_path = Column(String(255), nullable=True)
    video_original_filename = Column(String(255), nullable=True)
    processing_status = Column(String(50), default="no_video")
    processing_progress = Column(Integer, default=0, nullable=True)
    processing_step = Column(String(100), nullable=True)
    hls_playlist_path = Column(String(255), nullable=True)
    processing_error = Column(Text, nullable=True)
    # Comma-separated list of successfully encoded quality labels, e.g. "360p,720p,1080p"
    available_qualities = Column(String(100), nullable=True)

    # ── Source-video storage backend ─────────────────────────────────────────
    # "local" → video_source_path on disk (existing flow, default for all rows)
    # "r2"    → private Cloudflare R2 object identified by source_object_key
    source_storage = Column(String(10), default="local", nullable=False, server_default="local")
    source_object_key = Column(String(512), nullable=True)

    # ── Vietnamese display metadata (display-only, not used by AI/recommendation) ─
    title_vi = Column(String(255), nullable=True)
    overview_vi = Column(Text, nullable=True)
    keyword_labels_vi = Column(JSON, nullable=True)  # {"forest": "rừng", "nature": "thiên nhiên"}

    # ── Source & license tracking ────────────────────────────────────────────
    source_name = Column(String(100), nullable=True)       # e.g. "Library of Congress", "TMDB"
    source_url = Column(String(500), nullable=True)         # URL to the original source page
    license_type = Column(String(100), nullable=True)       # e.g. "CC BY 4.0", "Public Domain"
    license_url = Column(String(500), nullable=True)        # URL to the full license text
    attribution = Column(Text, nullable=True)               # Required attribution text
    is_public_domain = Column(Boolean, default=False, nullable=False, server_default="false")
    media_rights_status = Column(
        String(30), default="unknown", nullable=False, server_default="unknown",
    )
    # Allowed values: safe_to_use, attribution_required, non_commercial_only, unknown, blocked

    # ── Phase 8A: External Identity & Metadata Provenance Concurrency ────────
    tmdb_id = Column(Integer, nullable=True, unique=True, index=True)
    imdb_id = Column(String(20), nullable=True, index=True)
    original_title = Column(String(255), nullable=True)
    original_language = Column(String(16), nullable=True)
    metadata_version = Column(Integer, default=1, nullable=False, server_default="1")

    # ── Content classification & warning (FIN-04G) ───────────────────────────
    age_rating = Column(String(16), nullable=True)
    content_warning = Column(String(500), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "age_rating IS NULL OR age_rating IN ('GENERAL', 'PG16', 'PG18')",
            name="ck_movies_age_rating",
        ),
    )

