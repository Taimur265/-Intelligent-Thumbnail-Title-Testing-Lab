from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    username: str
    is_active: bool
    is_verified: bool
    subscription_tier: str
    credits_remaining: int
    credits_used: int
    youtube_channel_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    user_id: Optional[int] = None


class YouTubeAuthResponse(BaseModel):
    auth_url: str


class YouTubeCallbackResponse(BaseModel):
    success: bool
    channel_id: Optional[str] = None
    message: str
