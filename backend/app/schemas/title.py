"""Title schemas for API validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel

from app.models.thumbnail import TestStatus, TestType


class TitleVariantCreate(BaseModel):
    """Schema for creating a title variant."""
    name: str
    title_text: str
    is_control: bool = False


class TitleVariantResponse(BaseModel):
    """Schema for title variant response."""
    id: int
    test_id: int
    name: str
    title_text: str
    character_count: int
    keywords: list
    emotion_scores: dict
    readability_score: Optional[float] = None
    seo_score: Optional[float] = None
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


class TitleTestCreate(BaseModel):
    """Schema for creating a title test."""
    name: str
    description: Optional[str] = None
    video_id: Optional[str] = None
    test_type: TestType = TestType.AB
    rotation_interval_hours: int = 24
    variants: List[TitleVariantCreate] = []


class TitleTestResponse(BaseModel):
    """Schema for title test response."""
    id: int
    user_id: int
    name: str
    description: Optional[str] = None
    video_id: Optional[str] = None
    test_type: TestType
    status: TestStatus
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    rotation_interval_hours: int
    winner_variant_id: Optional[int] = None
    statistical_significance: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    variants: List[TitleVariantResponse] = []

    class Config:
        from_attributes = True


class TitleGenerationRequest(BaseModel):
    """Schema for AI title generation request."""
    topic: str
    keywords: List[str] = []
    style: str = "engaging"  # engaging, informative, clickbait, professional
    num_variants: int = 5
    max_length: int = 100
    target_emotion: Optional[str] = None  # curiosity, urgency, excitement


class TitleGenerationResponse(BaseModel):
    """Schema for AI title generation response."""
    titles: List[dict]  # [{"text": "...", "emotion_scores": {...}, "keywords": [...]}]


class TitleAnalysisResponse(BaseModel):
    """Schema for title analysis response."""
    character_count: int
    keywords: List[str]
    emotion_scores: dict
    readability_score: float
    seo_score: float
    suggestions: List[str]
    predicted_ctr: float
