"""User model for authentication and authorization."""
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    """User account model."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)

    # Subscription and credits
    subscription_tier: Mapped[str] = mapped_column(String(50), default="free")  # free, basic, pro, enterprise
    test_credits: Mapped[int] = mapped_column(Integer, default=5)

    # YouTube integration
    youtube_channel_id: Mapped[str] = mapped_column(String(255), nullable=True)
    youtube_access_token: Mapped[str] = mapped_column(String(500), nullable=True)
    youtube_refresh_token: Mapped[str] = mapped_column(String(500), nullable=True)

    # Brand kit
    brand_kit: Mapped[dict] = mapped_column(JSON, default=dict)  # fonts, colors, logos

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login: Mapped[datetime] = mapped_column(DateTime, nullable=True)

    # Relationships
    thumbnail_tests = relationship("ThumbnailTest", back_populates="user", cascade="all, delete-orphan")
    title_tests = relationship("TitleTest", back_populates="user", cascade="all, delete-orphan")
    templates = relationship("Template", back_populates="user", cascade="all, delete-orphan")
    elements = relationship("Element", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"
