"""Thumbnail schemas for API validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

from app.models.thumbnail import TestStatus, TestType


class ThumbnailVariantCreate(BaseModel):
    """Schema for creating a thumbnail variant."""
    name: str
    image_url: str
    elements: dict = {}
    is_control: bool = False


class ThumbnailVariantResponse(BaseModel):
    """Schema for thumbnail variant response."""
    id: int
    test_id: int
    name: str
    position: int
    image_url: str
    thumbnail_url: Optional[str] = None
    elements: dict
    predicted_ctr: Optional[float] = None
    prediction_confidence: Optional[float] = None
    improvement_suggestions: list = []
    impressions: int
    clicks: int
    actual_ctr: Optional[float] = None
    is_winner: bool
    is_control: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ThumbnailTestCreate(BaseModel):
    """Schema for creating a thumbnail test."""
    name: str
    description: Optional[str] = None
    video_id: Optional[str] = None
    video_title: Optional[str] = None
    test_type: TestType = TestType.AB
    rotation_interval_hours: int = 24
    segments: dict = {}
    variants: List[ThumbnailVariantCreate] = []


class ThumbnailTestResponse(BaseModel):
    """Schema for thumbnail test response."""
    id: int
    user_id: int
    name: str
    description: Optional[str] = None
    video_id: Optional[str] = None
    video_title: Optional[str] = None
    test_type: TestType
    status: TestStatus
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    rotation_interval_hours: int
    winner_variant_id: Optional[int] = None
    statistical_significance: Optional[float] = None
    confidence_level: Optional[float] = None
    segments: dict
    created_at: datetime
    updated_at: datetime
    variants: List[ThumbnailVariantResponse] = []

    class Config:
        from_attributes = True


class ThumbnailTestUpdate(BaseModel):
    """Schema for updating a thumbnail test."""
    name: Optional[str] = None
    description: Optional[str] = None
    status: Optional[TestStatus] = None
    end_date: Optional[datetime] = None
    rotation_interval_hours: Optional[int] = None


class CTRPredictionRequest(BaseModel):
    """Schema for CTR prediction request."""
    image_url: str
    elements: Optional[dict] = None
    channel_category: Optional[str] = None


class CTRPredictionResponse(BaseModel):
    """Schema for CTR prediction response."""
    predicted_ctr: float
    confidence: float
    improvement_suggestions: List[dict]
    element_scores: dict
    comparison_to_average: float


class ThumbnailGenerationRequest(BaseModel):
    """Schema for AI thumbnail generation request."""
    video_url: Optional[str] = None
    video_frames: Optional[List[str]] = None  # Base64 encoded frames
    title: Optional[str] = None
    style_preferences: dict = {}
    num_variants: int = 3


class ThumbnailEditRequest(BaseModel):
    """Schema for thumbnail edit operations."""
    operation: str  # "add_text", "crop_face", "change_background", "color_grade"
    params: dict
