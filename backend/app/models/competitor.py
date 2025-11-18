"""Competitor thumbnail analysis model."""
from datetime import datetime
from sqlalchemy import String, DateTime, Integer, Float, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class CompetitorThumbnail(Base):
    """Analyzed competitor thumbnail."""
    __tablename__ = "competitor_thumbnails"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Competitor info
    channel_id: Mapped[str] = mapped_column(String(100), index=True)
    channel_name: Mapped[str] = mapped_column(String(255))
    video_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    video_title: Mapped[str] = mapped_column(String(500))

    # Thumbnail
    thumbnail_url: Mapped[str] = mapped_column(String(500))

    # Performance (if available)
    view_count: Mapped[int] = mapped_column(Integer, nullable=True)
    like_count: Mapped[int] = mapped_column(Integer, nullable=True)
    comment_count: Mapped[int] = mapped_column(Integer, nullable=True)
    estimated_ctr: Mapped[float] = mapped_column(Float, nullable=True)

    # Extracted elements
    elements: Mapped[dict] = mapped_column(JSON, default=dict)
    # Same structure as ThumbnailVariant elements

    # Style classification
    style_classification: Mapped[str] = mapped_column(String(100), nullable=True)
    # "bold_text", "face_focused", "minimalist", "colorful", etc.

    style_scores: Mapped[dict] = mapped_column(JSON, default=dict)
    # {"bold_text": 0.8, "face_focused": 0.9, "bright_colors": 0.7}

    # Content category
    category: Mapped[str] = mapped_column(String(100), nullable=True)

    # Analysis notes
    notes: Mapped[str] = mapped_column(Text, nullable=True)

    # Timestamps
    analyzed_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    video_published_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    def __repr__(self):
        return f"<CompetitorThumbnail(id={self.id}, channel={self.channel_name})>"
