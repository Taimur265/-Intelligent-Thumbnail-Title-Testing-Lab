"""Element schemas for API validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

from app.models.element import ElementType


class ElementCreate(BaseModel):
    """Schema for creating an element."""
    name: str
    element_type: ElementType
    image_url: Optional[str] = None
    config: dict = {}
    tags: List[str] = []
    is_public: bool = False


class ElementResponse(BaseModel):
    """Schema for element response."""
    id: int
    user_id: int
    name: str
    element_type: ElementType
    image_url: Optional[str] = None
    preview_url: Optional[str] = None
    config: dict
    usage_count: int
    performance_score: Optional[float] = None
    tags: list
    is_public: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ElementUpdate(BaseModel):
    """Schema for updating an element."""
    name: Optional[str] = None
    config: Optional[dict] = None
    tags: Optional[List[str]] = None
    is_public: Optional[bool] = None
