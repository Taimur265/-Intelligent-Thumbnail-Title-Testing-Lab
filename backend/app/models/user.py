from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    username = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)

    # Subscription and credits
    subscription_tier = Column(String(50), default="free")  # free, pro, agency
    credits_remaining = Column(Integer, default=10)
    credits_used = Column(Integer, default=0)

    # YouTube integration
    youtube_channel_id = Column(String(100), nullable=True)
    youtube_access_token = Column(Text, nullable=True)
    youtube_refresh_token = Column(Text, nullable=True)
    youtube_token_expiry = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)

    # Relationships
    thumbnail_tests = relationship("ThumbnailTest", back_populates="user")
    title_tests = relationship("TitleTest", back_populates="user")
    templates = relationship("Template", back_populates="user")
    brand_kits = relationship("BrandKit", back_populates="user")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"
