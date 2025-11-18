from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class TitleGenerationRequest(BaseModel):
    topic: str
    keywords: Optional[List[str]] = None
    style: str = "engaging"  # engaging, clickbait, informative, question
    target_length: int = 60
    num_variants: int = 5
    include_emoji: bool = False


class TitleVariantGenerated(BaseModel):
    title: str
    character_count: int
    emotion_scores: Dict[str, float]
    keywords: List[str]
    predicted_ctr: Optional[float] = None


class TitleGenerationResponse(BaseModel):
    variants: List[TitleVariantGenerated]
    generation_time: float


class TitleAnalysisRequest(BaseModel):
    title: str


class TitleAnalysisResponse(BaseModel):
    character_count: int
    word_count: int
    emotion_scores: Dict[str, float]
    keywords: List[str]
    readability_score: float
    seo_score: float
    suggestions: List[str]


class TitleVariantCreate(BaseModel):
    variant_name: str = "A"
    title_text: str
    is_control: bool = False


class TitleVariantResponse(BaseModel):
    id: int
    variant_name: str
    title_text: str
    character_count: Optional[int] = None
    keywords: Optional[List[str]] = None
    emotion_scores: Optional[Dict[str, float]] = None
    predicted_ctr: Optional[float] = None
    impressions: int
    clicks: int
    actual_ctr: Optional[float] = None
    is_winner: bool
    is_control: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TitleTestCreate(BaseModel):
    name: str
    video_id: Optional[str] = None
    original_title: Optional[str] = None
    test_type: str = "ab"
    duration_hours: int = 48
    auto_select_winner: bool = True
    min_impressions: int = 1000
    confidence_threshold: float = 0.95


class TitleTestResponse(BaseModel):
    id: int
    name: str
    video_id: Optional[str] = None
    original_title: Optional[str] = None
    test_type: str
    status: str
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    duration_hours: int
    winner_variant_id: Optional[int] = None
    statistical_significance: Optional[float] = None
    auto_select_winner: bool
    min_impressions: int
    confidence_threshold: float
    variants: List[TitleVariantResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
