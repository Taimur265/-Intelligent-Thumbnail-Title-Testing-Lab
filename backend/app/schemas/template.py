"""Template schemas for API validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class TemplateCreate(BaseModel):
    """Schema for creating a template."""
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    preview_url: str
    elements_config: dict
    uses_brand_kit: bool = False
    is_public: bool = False
    tags: List[str] = []
    style_tags: List[str] = []


class TemplateResponse(BaseModel):
    """Schema for template response."""
    id: int
    user_id: int
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    preview_url: str
    thumbnail_url: Optional[str] = None
    elements_config: dict
    uses_brand_kit: bool
    usage_count: int
    avg_ctr: Optional[float] = None
    is_public: bool
    likes: int
    tags: list
    style_tags: list
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TemplateUpdate(BaseModel):
    """Schema for updating a template."""
    name: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    elements_config: Optional[dict] = None
    is_public: Optional[bool] = None
    tags: Optional[List[str]] = None
    style_tags: Optional[List[str]] = None
