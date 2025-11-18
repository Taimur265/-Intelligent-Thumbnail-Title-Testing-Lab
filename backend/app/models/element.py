"""Element library model for reusable thumbnail components."""
from datetime import datetime
from sqlalchemy import String, DateTime, Integer, Float, ForeignKey, JSON, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from app.core.database import Base


class ElementType(str, enum.Enum):
    """Element type enumeration."""
    FACE_CROP = "face_crop"
    TEXT_STYLE = "text_style"
    BACKGROUND = "background"
    ICON = "icon"
    BORDER = "border"
    OVERLAY = "overlay"
    COLOR_GRADE = "color_grade"


class Element(Base):
    """Reusable element for thumbnails."""
    __tablename__ = "elements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), index=True)

    # Element info
    name: Mapped[str] = mapped_column(String(255))
    element_type: Mapped[ElementType] = mapped_column(Enum(ElementType))

    # Storage
    image_url: Mapped[str] = mapped_column(String(500), nullable=True)
    preview_url: Mapped[str] = mapped_column(String(500), nullable=True)

    # Configuration
    config: Mapped[dict] = mapped_column(JSON, default=dict)
    # Structure varies by type:
    # TEXT_STYLE: {"font": "...", "size": 48, "color": "#fff", "stroke": {...}}
    # COLOR_GRADE: {"brightness": 1.2, "contrast": 1.1, "saturation": 1.3}
    # BACKGROUND: {"gradient": [...], "pattern": "..."}

    # Performance tracking
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    performance_score: Mapped[float] = mapped_column(Float, nullable=True)  # Avg CTR when used

    # Metadata
    tags: Mapped[list] = mapped_column(JSON, default=list)
    is_public: Mapped[bool] = mapped_column(default=False)  # Community sharing

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="elements")

    def __repr__(self):
        return f"<Element(id={self.id}, name={self.name}, type={self.element_type})>"
