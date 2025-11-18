"""Prediction model data for ML training."""
from datetime import datetime
from sqlalchemy import String, DateTime, Integer, Float, JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class PredictionData(Base):
    """Historical data for CTR prediction model training."""
    __tablename__ = "prediction_data"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    # Source reference
    variant_id: Mapped[int] = mapped_column(Integer, nullable=True)  # From ThumbnailVariant
    video_id: Mapped[str] = mapped_column(String(100), nullable=True)

    # Features
    features: Mapped[dict] = mapped_column(JSON)
    # Structure: {
    #   "face_count": 1,
    #   "face_size_ratio": 0.35,
    #   "face_position": "center",
    #   "face_expression": "surprise",
    #   "text_count": 2,
    #   "text_size_ratio": 0.15,
    #   "text_position": "top_left",
    #   "dominant_colors": ["#ff0000", "#ffffff"],
    #   "color_contrast": 0.85,
    #   "brightness": 0.7,
    #   "saturation": 0.8,
    #   "object_count": 3,
    #   "object_types": ["product", "arrow"],
    #   "background_type": "solid",
    #   "style_embedding": [...]  # 128-dim vector
    # }

    # Performance metrics
    impressions: Mapped[int] = mapped_column(Integer)
    clicks: Mapped[int] = mapped_column(Integer)
    actual_ctr: Mapped[float] = mapped_column(Float)

    # Context
    channel_category: Mapped[str] = mapped_column(String(100), nullable=True)
    video_category: Mapped[str] = mapped_column(String(100), nullable=True)
    publish_day_of_week: Mapped[int] = mapped_column(Integer, nullable=True)  # 0-6
    publish_hour: Mapped[int] = mapped_column(Integer, nullable=True)  # 0-23

    # Quality flag
    is_validated: Mapped[bool] = mapped_column(default=False)  # Manual review

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    performance_date: Mapped[datetime] = mapped_column(DateTime)

    def __repr__(self):
        return f"<PredictionData(id={self.id}, ctr={self.actual_ctr})>"
