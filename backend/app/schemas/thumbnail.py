from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ThumbnailVariantCreate(BaseModel):
    variant_name: str = "A"
    image_data: str  # Base64 encoded image
    elements: Optional[Dict[str, Any]] = None
    text_overlay: Optional[Dict[str, Any]] = None
    is_control: bool = False


class ThumbnailVariantResponse(BaseModel):
    id: int
    variant_name: str
    image_url: str
    elements: Optional[Dict[str, Any]] = None
    predicted_ctr: Optional[float] = None
    prediction_confidence: Optional[float] = None
    impressions: int
    clicks: int
    actual_ctr: Optional[float] = None
    is_winner: bool
    is_control: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ThumbnailTestCreate(BaseModel):
    name: str
    video_id: Optional[str] = None
    video_title: Optional[str] = None
    test_type: str = "ab"
    duration_hours: int = 48
    auto_select_winner: bool = True
    min_impressions: int = 1000
    confidence_threshold: float = 0.95


class ThumbnailTestUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    duration_hours: Optional[int] = None
    auto_select_winner: Optional[bool] = None
    min_impressions: Optional[int] = None
    confidence_threshold: Optional[float] = None


class ThumbnailTestResponse(BaseModel):
    id: int
    name: str
    video_id: Optional[str] = None
    video_title: Optional[str] = None
    test_type: str
    status: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    duration_hours: int
    winner_variant_id: Optional[int] = None
    statistical_significance: Optional[float] = None
    min_impressions_reached: bool
    auto_select_winner: bool
    min_impressions: int
    confidence_threshold: float
    variants: List[ThumbnailVariantResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CTRPredictionRequest(BaseModel):
    image_data: str  # Base64 encoded image
    category: Optional[str] = None


class CTRPredictionResponse(BaseModel):
    predicted_ctr: float
    confidence: float
    element_scores: Dict[str, float]
    improvement_suggestions: List[str]
    strengths: List[str]
    weaknesses: List[str]


class ThumbnailGenerationRequest(BaseModel):
    video_url: Optional[str] = None
    video_frames: Optional[List[str]] = None  # Base64 encoded frames
    style: str = "bold"  # bold, minimalist, colorful, dramatic
    include_text: bool = True
    text_content: Optional[str] = None
    num_variants: int = 4


class ThumbnailGenerationResponse(BaseModel):
    variants: List[Dict[str, Any]]
    generation_time: float


class ElementSuggestion(BaseModel):
    element_type: str
    suggestion: str
    priority: str  # high, medium, low
    expected_improvement: float
