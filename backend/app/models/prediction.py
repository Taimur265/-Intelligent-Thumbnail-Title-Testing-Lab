from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey, JSON
from datetime import datetime
from app.core.database import Base


class PredictionModelData(Base):
    __tablename__ = "prediction_model_data"

    id = Column(Integer, primary_key=True, index=True)

    # Source information
    source_type = Column(String(50), nullable=False)  # user, competitor, public
    channel_id = Column(String(100), nullable=True)
    video_id = Column(String(50), nullable=True)

    # Thumbnail features
    image_url = Column(String(500), nullable=True)
    features = Column(JSON, nullable=False)  # extracted ML features

    # Feature breakdown
    has_face = Column(Boolean, default=False)
    face_count = Column(Integer, default=0)
    face_expression = Column(String(50), nullable=True)  # happy, surprised, etc.
    has_text = Column(Boolean, default=False)
    text_coverage = Column(Float, nullable=True)  # percentage of image
    dominant_colors = Column(JSON, nullable=True)
    contrast_score = Column(Float, nullable=True)
    complexity_score = Column(Float, nullable=True)
    brightness = Column(Float, nullable=True)
    saturation = Column(Float, nullable=True)

    # Performance metrics
    impressions = Column(Integer, nullable=True)
    clicks = Column(Integer, nullable=True)
    ctr = Column(Float, nullable=True)
    views = Column(Integer, nullable=True)

    # Categorization
    category = Column(String(100), nullable=True)  # gaming, music, education, etc.
    tags = Column(JSON, nullable=True)

    # Model training
    used_in_training = Column(Boolean, default=False)
    training_weight = Column(Float, default=1.0)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class CompetitorThumbnail(Base):
    __tablename__ = "competitor_thumbnails"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Competitor info
    competitor_channel_id = Column(String(100), nullable=False)
    competitor_channel_name = Column(String(255), nullable=True)
    video_id = Column(String(50), nullable=False)
    video_title = Column(String(500), nullable=True)

    # Thumbnail data
    thumbnail_url = Column(String(500), nullable=False)
    thumbnail_data = Column(Text, nullable=True)  # base64

    # Extracted elements
    elements = Column(JSON, nullable=True)
    text_content = Column(JSON, nullable=True)
    color_palette = Column(JSON, nullable=True)
    style_classification = Column(String(100), nullable=True)

    # Performance (estimated or public)
    views = Column(Integer, nullable=True)
    estimated_ctr = Column(Float, nullable=True)
    engagement_score = Column(Float, nullable=True)

    # Analysis
    analysis_notes = Column(Text, nullable=True)
    strengths = Column(JSON, nullable=True)
    weaknesses = Column(JSON, nullable=True)

    # Timestamps
    analyzed_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
