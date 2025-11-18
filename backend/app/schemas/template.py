from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class TemplateCreate(BaseModel):
    name: str
    description: Optional[str] = None
    element_config: Dict[str, Any]
    text_config: Optional[Dict[str, Any]] = None
    color_scheme: Optional[Dict[str, Any]] = None
    brand_kit_id: Optional[int] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    style: Optional[str] = None
    is_public: bool = False


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    element_config: Optional[Dict[str, Any]] = None
    text_config: Optional[Dict[str, Any]] = None
    color_scheme: Optional[Dict[str, Any]] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    style: Optional[str] = None
    is_public: Optional[bool] = None


class TemplateResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    name: str
    description: Optional[str] = None
    preview_url: Optional[str] = None
    element_config: Dict[str, Any]
    text_config: Optional[Dict[str, Any]] = None
    color_scheme: Optional[Dict[str, Any]] = None
    brand_kit_id: Optional[int] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    style: Optional[str] = None
    usage_count: int
    avg_ctr: Optional[float] = None
    rating: Optional[float] = None
    is_public: bool
    is_featured: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class BrandKitCreate(BaseModel):
    name: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    logo_position: str = "bottom-right"
    logo_size: int = 50
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    accent_color: Optional[str] = None
    text_color: str = "#FFFFFF"
    background_color: Optional[str] = None
    primary_font: Optional[str] = None
    secondary_font: Optional[str] = None
    is_default: bool = False


class BrandKitResponse(BaseModel):
    id: int
    user_id: int
    name: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    logo_position: str
    logo_size: int
    primary_color: Optional[str] = None
    secondary_color: Optional[str] = None
    accent_color: Optional[str] = None
    text_color: str
    background_color: Optional[str] = None
    primary_font: Optional[str] = None
    secondary_font: Optional[str] = None
    is_default: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
