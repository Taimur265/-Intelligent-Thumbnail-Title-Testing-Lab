"""Template model for saving winning thumbnail designs."""
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Integer, Float, ForeignKey, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Template(Base):
    """Saved thumbnail template."""
    __tablename__ = "templates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), index=True)

    # Template info
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text, nullable=True)
    category: Mapped[str] = mapped_column(String(100), nullable=True)  # gaming, tutorial, vlog, etc.

    # Preview
    preview_url: Mapped[str] = mapped_column(String(500))
    thumbnail_url: Mapped[str] = mapped_column(String(500), nullable=True)

    # Template configuration
    elements_config: Mapped[dict] = mapped_column(JSON, default=dict)
    # Structure: {
    #   "layers": [
    #     {"type": "background", "config": {...}},
    #     {"type": "image", "position": {...}, "config": {...}},
    #     {"type": "text", "content": "{{title}}", "position": {...}, "style": {...}},
    #     {"type": "face", "position": {...}, "config": {...}}
    #   ],
    #   "dimensions": {"width": 1280, "height": 720},
    #   "placeholders": ["{{title}}", "{{face}}"]
    # }

    # Brand kit reference
    uses_brand_kit: Mapped[bool] = mapped_column(Boolean, default=False)

    # Performance
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_ctr: Mapped[float] = mapped_column(Float, nullable=True)

    # Community sharing
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    likes: Mapped[int] = mapped_column(Integer, default=0)

    # Tags for searchability
    tags: Mapped[list] = mapped_column(JSON, default=list)
    style_tags: Mapped[list] = mapped_column(JSON, default=list)  # ["bold", "minimalist", "colorful"]

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="templates")

    def __repr__(self):
        return f"<Template(id={self.id}, name={self.name})>"
