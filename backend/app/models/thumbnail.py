"""Thumbnail test and variant models."""
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Integer, Float, ForeignKey, JSON, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.core.database import Base


class TestStatus(str, enum.Enum):
    """Test status enumeration."""
    DRAFT = "draft"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class TestType(str, enum.Enum):
    """Test type enumeration."""
    AB = "ab"
    MULTIVARIATE = "multivariate"


class ThumbnailTest(Base):
    """A/B test for thumbnails."""
    __tablename__ = "thumbnail_tests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), index=True)

    # Test configuration
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, nullable=True)
    video_id: Mapped[str] = mapped_column(String(100), nullable=True)  # YouTube video ID
    video_title: Mapped[str] = mapped_column(String(500), nullable=True)

    test_type: Mapped[TestType] = mapped_column(Enum(TestType), default=TestType.AB)
    status: Mapped[TestStatus] = mapped_column(Enum(TestStatus), default=TestStatus.DRAFT)

    # Test schedule
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    end_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    rotation_interval_hours: Mapped[int] = mapped_column(Integer, default=24)

    # Results
    winner_variant_id: Mapped[int] = mapped_column(Integer, nullable=True)
    statistical_significance: Mapped[float] = mapped_column(Float, nullable=True)
    confidence_level: Mapped[float] = mapped_column(Float, nullable=True)

    # Segmentation
    segments: Mapped[dict] = mapped_column(JSON, default=dict)  # geography, device, etc.

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="thumbnail_tests")
    variants = relationship("ThumbnailVariant", back_populates="test", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<ThumbnailTest(id={self.id}, name={self.name}, status={self.status})>"


class ThumbnailVariant(Base):
    """A single variant in a thumbnail test."""
    __tablename__ = "thumbnail_variants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    test_id: Mapped[int] = mapped_column(Integer, ForeignKey("thumbnail_tests.id"), index=True)

    # Variant identification
    name: Mapped[str] = mapped_column(String(100))  # e.g., "Variant A", "Variant B"
    position: Mapped[int] = mapped_column(Integer, default=0)  # Order in test

    # Image data
    image_url: Mapped[str] = mapped_column(String(500))
    thumbnail_url: Mapped[str] = mapped_column(String(500), nullable=True)  # Smaller preview

    # Elements breakdown
    elements: Mapped[dict] = mapped_column(JSON, default=dict)
    # Structure: {
    #   "faces": [{"bbox": [...], "expression": "...", "size": "..."}],
    #   "text": [{"content": "...", "position": "...", "style": "..."}],
    #   "colors": {"dominant": [...], "palette": [...]},
    #   "objects": [...],
    #   "background": {"type": "...", "color": "..."}
    # }

    # Predictions
    predicted_ctr: Mapped[float] = mapped_column(Float, nullable=True)
    prediction_confidence: Mapped[float] = mapped_column(Float, nullable=True)
    improvement_suggestions: Mapped[dict] = mapped_column(JSON, default=list)

    # Actual performance
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    actual_ctr: Mapped[float] = mapped_column(Float, nullable=True)

    # Winner flag
    is_winner: Mapped[bool] = mapped_column(Boolean, default=False)
    is_control: Mapped[bool] = mapped_column(Boolean, default=False)  # Original thumbnail

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    test = relationship("ThumbnailTest", back_populates="variants")

    @property
    def calculated_ctr(self) -> float:
        """Calculate CTR from impressions and clicks."""
        if self.impressions == 0:
            return 0.0
        return (self.clicks / self.impressions) * 100

    def __repr__(self):
        return f"<ThumbnailVariant(id={self.id}, name={self.name}, ctr={self.actual_ctr})>"
