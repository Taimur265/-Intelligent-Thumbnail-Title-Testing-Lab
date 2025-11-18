"""Application configuration settings."""
from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "Thumbnail Testing Lab"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_PREFIX: str = "/api/v1"

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/thumbnail_lab"
    DATABASE_POOL_SIZE: int = 10

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # AWS S3
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    AWS_REGION: str = "us-east-1"
    S3_BUCKET_NAME: str = "thumbnail-lab-images"

    # AI Services
    ANTHROPIC_API_KEY: Optional[str] = None

    # YouTube API
    YOUTUBE_API_KEY: Optional[str] = None
    YOUTUBE_CLIENT_ID: Optional[str] = None
    YOUTUBE_CLIENT_SECRET: Optional[str] = None

    # Image Processing
    MAX_IMAGE_SIZE_MB: int = 10
    THUMBNAIL_WIDTH: int = 1280
    THUMBNAIL_HEIGHT: int = 720
    SUPPORTED_IMAGE_FORMATS: List[str] = ["image/jpeg", "image/png", "image/webp"]

    # A/B Testing
    MIN_IMPRESSIONS_FOR_SIGNIFICANCE: int = 1000
    CONFIDENCE_LEVEL: float = 0.95
    DEFAULT_TEST_DURATION_DAYS: int = 7

    # ML Model
    CTR_MODEL_PATH: str = "ml/models/ctr_predictor.pkl"
    ELEMENT_DETECTOR_PATH: str = "ml/models/element_detector.pt"

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "https://thumbnail-lab.com"
    ]

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
