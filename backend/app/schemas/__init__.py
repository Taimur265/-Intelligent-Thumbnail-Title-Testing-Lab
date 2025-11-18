# Pydantic schemas for API validation
from app.schemas.user import UserCreate, UserLogin, UserResponse, UserUpdate, Token
from app.schemas.thumbnail import (
    ThumbnailTestCreate, ThumbnailTestResponse, ThumbnailTestUpdate,
    ThumbnailVariantCreate, ThumbnailVariantResponse,
    CTRPredictionRequest, CTRPredictionResponse
)
from app.schemas.title import (
    TitleTestCreate, TitleTestResponse,
    TitleVariantCreate, TitleVariantResponse,
    TitleGenerationRequest, TitleAnalysisResponse
)
from app.schemas.template import TemplateCreate, TemplateResponse
from app.schemas.element import ElementCreate, ElementResponse

__all__ = [
    "UserCreate", "UserLogin", "UserResponse", "UserUpdate", "Token",
    "ThumbnailTestCreate", "ThumbnailTestResponse", "ThumbnailTestUpdate",
    "ThumbnailVariantCreate", "ThumbnailVariantResponse",
    "CTRPredictionRequest", "CTRPredictionResponse",
    "TitleTestCreate", "TitleTestResponse",
    "TitleVariantCreate", "TitleVariantResponse",
    "TitleGenerationRequest", "TitleAnalysisResponse",
    "TemplateCreate", "TemplateResponse",
    "ElementCreate", "ElementResponse",
]
