from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class TitleTest(Base):
    __tablename__ = "title_tests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Test configuration
    name = Column(String(255), nullable=False)
    video_id = Column(String(50), nullable=True)
    original_title = Column(String(500), nullable=True)
    test_type = Column(String(50), default="ab")

    # Status and timing
    status = Column(String(50), default="draft")
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    duration_hours = Column(Integer, default=48)

    # Results
    winner_variant_id = Column(Integer, ForeignKey("title_variants.id"), nullable=True)
    statistical_significance = Column(Float, nullable=True)

    # Settings
    auto_select_winner = Column(Boolean, default=True)
    min_impressions = Column(Integer, default=1000)
    confidence_threshold = Column(Float, default=0.95)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="title_tests")
    variants = relationship("TitleVariant", back_populates="test",
                          foreign_keys="TitleVariant.test_id")


class TitleVariant(Base):
    __tablename__ = "title_variants"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("title_tests.id"), nullable=False)

    # Variant identification
    variant_name = Column(String(10), default="A")

    # Title content
    title_text = Column(String(500), nullable=False)
    character_count = Column(Integer, nullable=True)

    # Analysis
    keywords = Column(JSON, nullable=True)  # extracted keywords
    emotion_scores = Column(JSON, nullable=True)  # curiosity, urgency, etc.
    readability_score = Column(Float, nullable=True)
    seo_score = Column(Float, nullable=True)

    # Predictions
    predicted_ctr = Column(Float, nullable=True)
    prediction_confidence = Column(Float, nullable=True)

    # Actual performance
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)
    actual_ctr = Column(Float, nullable=True)

    # Status
    is_winner = Column(Boolean, default=False)
    is_control = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    test = relationship("TitleTest", back_populates="variants",
                       foreign_keys=[test_id])

    @property
    def calculated_ctr(self):
        if self.impressions > 0:
            return (self.clicks / self.impressions) * 100
        return 0.0
