from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Template(Base):
    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)  # None for community templates

    # Template info
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    preview_url = Column(String(500), nullable=True)

    # Template configuration
    element_config = Column(JSON, nullable=False)  # positions, sizes, styles
    text_config = Column(JSON, nullable=True)  # text placeholders and styles
    color_scheme = Column(JSON, nullable=True)

    # Brand kit reference
    brand_kit_id = Column(Integer, ForeignKey("brand_kits.id"), nullable=True)

    # Categorization
    category = Column(String(100), nullable=True)  # gaming, vlog, tutorial, etc.
    tags = Column(JSON, nullable=True)
    style = Column(String(100), nullable=True)  # minimalist, bold, colorful

    # Performance and usage
    usage_count = Column(Integer, default=0)
    avg_ctr = Column(Float, nullable=True)
    rating = Column(Float, nullable=True)

    # Sharing
    is_public = Column(Boolean, default=False)
    is_featured = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="templates")
    brand_kit = relationship("BrandKit")


class BrandKit(Base):
    __tablename__ = "brand_kits"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Brand kit info
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # Brand assets
    logo_url = Column(String(500), nullable=True)
    logo_position = Column(String(50), default="bottom-right")
    logo_size = Column(Integer, default=50)  # percentage of width

    # Colors
    primary_color = Column(String(7), nullable=True)  # hex color
    secondary_color = Column(String(7), nullable=True)
    accent_color = Column(String(7), nullable=True)
    text_color = Column(String(7), default="#FFFFFF")
    background_color = Column(String(7), nullable=True)

    # Typography
    primary_font = Column(String(100), nullable=True)
    secondary_font = Column(String(100), nullable=True)
    font_urls = Column(JSON, nullable=True)  # custom font files

    # Additional assets
    watermark_url = Column(String(500), nullable=True)
    additional_assets = Column(JSON, nullable=True)

    # Usage
    is_default = Column(Boolean, default=False)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="brand_kits")
