"""Title test and variant models."""
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Integer, Float, ForeignKey, JSON, Text, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.thumbnail import TestStatus, TestType


class TitleTest(Base):
    """A/B test for video titles."""
    __tablename__ = "title_tests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), index=True)

    # Test configuration
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, nullable=True)
    video_id: Mapped[str] = mapped_column(String(100), nullable=True)

    test_type: Mapped[TestType] = mapped_column(Enum(TestType), default=TestType.AB)
    status: Mapped[TestStatus] = mapped_column(Enum(TestStatus), default=TestStatus.DRAFT)

    # Test schedule
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    end_date: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    rotation_interval_hours: Mapped[int] = mapped_column(Integer, default=24)

    # Results
    winner_variant_id: Mapped[int] = mapped_column(Integer, nullable=True)
    statistical_significance: Mapped[float] = mapped_column(Float, nullable=True)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="title_tests")
    variants = relationship("TitleVariant", back_populates="test", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<TitleTest(id={self.id}, name={self.name})>"


class TitleVariant(Base):
    """A single variant in a title test."""
    __tablename__ = "title_variants"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    test_id: Mapped[int] = mapped_column(Integer, ForeignKey("title_tests.id"), index=True)

    # Title content
    name: Mapped[str] = mapped_column(String(100))
    title_text: Mapped[str] = mapped_column(String(500))
    character_count: Mapped[int] = mapped_column(Integer)

    # Analysis
    keywords: Mapped[list] = mapped_column(JSON, default=list)
    emotion_scores: Mapped[dict] = mapped_column(JSON, default=dict)
    # Structure: {"curiosity": 0.8, "urgency": 0.5, "excitement": 0.7}

    readability_score: Mapped[float] = mapped_column(Float, nullable=True)
    seo_score: Mapped[float] = mapped_column(Float, nullable=True)

    # Predictions
    predicted_ctr: Mapped[float] = mapped_column(Float, nullable=True)
    prediction_confidence: Mapped[float] = mapped_column(Float, nullable=True)

    # Actual performance
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    actual_ctr: Mapped[float] = mapped_column(Float, nullable=True)

    # Winner flag
    is_winner: Mapped[bool] = mapped_column(Boolean, default=False)
    is_control: Mapped[bool] = mapped_column(Boolean, default=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # Relationships
    test = relationship("TitleTest", back_populates="variants")

    def __repr__(self):
        return f"<TitleVariant(id={self.id}, title={self.title_text[:50]})>"
