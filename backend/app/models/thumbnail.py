from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class ThumbnailTest(Base):
    __tablename__ = "thumbnail_tests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Test configuration
    name = Column(String(255), nullable=False)
    video_id = Column(String(50), nullable=True)  # YouTube video ID
    video_title = Column(String(500), nullable=True)
    test_type = Column(String(50), default="ab")  # ab, multivariate

    # Status and timing
    status = Column(String(50), default="draft")  # draft, active, paused, completed
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    duration_hours = Column(Integer, default=48)

    # Results
    winner_variant_id = Column(Integer, ForeignKey("thumbnail_variants.id"), nullable=True)
    statistical_significance = Column(Float, nullable=True)
    min_impressions_reached = Column(Boolean, default=False)

    # Settings
    auto_select_winner = Column(Boolean, default=True)
    min_impressions = Column(Integer, default=1000)
    confidence_threshold = Column(Float, default=0.95)

    # Segment testing
    test_segments = Column(JSON, nullable=True)  # geography, device type, etc.

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="thumbnail_tests")
    variants = relationship("ThumbnailVariant", back_populates="test",
                          foreign_keys="ThumbnailVariant.test_id")
    winner = relationship("ThumbnailVariant", foreign_keys=[winner_variant_id],
                         post_update=True)


class ThumbnailVariant(Base):
    __tablename__ = "thumbnail_variants"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("thumbnail_tests.id"), nullable=False)

    # Variant identification
    variant_name = Column(String(10), default="A")  # A, B, C, D

    # Image data
    image_url = Column(String(500), nullable=False)
    image_key = Column(String(255), nullable=True)  # S3 key
    thumbnail_data = Column(Text, nullable=True)  # Base64 for quick preview

    # Elements used (for ML training)
    elements = Column(JSON, nullable=True)  # faces, text, colors, objects
    text_overlay = Column(JSON, nullable=True)  # text content, position, style
    face_data = Column(JSON, nullable=True)  # face positions, expressions
    color_palette = Column(JSON, nullable=True)  # dominant colors

    # Predictions
    predicted_ctr = Column(Float, nullable=True)
    prediction_confidence = Column(Float, nullable=True)
    improvement_suggestions = Column(JSON, nullable=True)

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
    test = relationship("ThumbnailTest", back_populates="variants",
                       foreign_keys=[test_id])

    @property
    def calculated_ctr(self):
        if self.impressions > 0:
            return (self.clicks / self.impressions) * 100
        return 0.0


class ElementLibrary(Base):
    __tablename__ = "element_library"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # None for system elements

    # Element info
    element_type = Column(String(50), nullable=False)  # face_crop, text_style, background, icon
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # Element data
    image_url = Column(String(500), nullable=True)
    configuration = Column(JSON, nullable=True)  # style settings, position, etc.

    # Performance metrics
    performance_score = Column(Float, default=0.0)
    usage_count = Column(Integer, default=0)
    avg_ctr_improvement = Column(Float, default=0.0)

    # Categorization
    tags = Column(JSON, nullable=True)
    category = Column(String(100), nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
