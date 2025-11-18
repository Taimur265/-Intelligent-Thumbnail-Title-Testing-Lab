from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime
from app.core.database import get_db
from app.core.security import (
    get_password_hash, verify_password, create_access_token, get_current_user
)
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse, Token
from app.services.youtube_service import youtube_service

router = APIRouter()


@router.post("/register", response_model=UserResponse)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user"""
    # Check if email exists
    result = await db.execute(select(User).where(User.email == user_data.email))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Check if username exists
    result = await db.execute(select(User).where(User.username == user_data.username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )

    # Create user
    user = User(
        email=user_data.email,
        username=user_data.username,
        hashed_password=get_password_hash(user_data.password)
    )
    db.add(user)
    await db.flush()
    await db.refresh(user)

    return user


@router.post("/login", response_model=Token)
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login and get access token"""
    result = await db.execute(select(User).where(User.email == user_data.email))
    user = result.scalar_one_or_none()

    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled"
        )

    # Update last login
    user.last_login = datetime.utcnow()
    await db.flush()

    # Create token
    access_token = create_access_token(data={"sub": str(user.id)})

    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user profile"""
    return current_user


@router.get("/youtube/auth-url")
async def get_youtube_auth_url():
    """Get YouTube OAuth authorization URL"""
    auth_url = youtube_service.get_auth_url()
    return {"auth_url": auth_url}


@router.get("/youtube/callback")
async def youtube_callback(
    code: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Handle YouTube OAuth callback"""
    try:
        token_data = await youtube_service.exchange_code(code)

        # Update user with YouTube credentials
        current_user.youtube_access_token = token_data['access_token']
        current_user.youtube_refresh_token = token_data['refresh_token']
        if token_data.get('token_expiry'):
            current_user.youtube_token_expiry = datetime.fromisoformat(
                token_data['token_expiry'].replace('Z', '+00:00')
            )

        channel_info = token_data.get('channel_info', {})
        if channel_info:
            current_user.youtube_channel_id = channel_info.get('channel_id')

        await db.flush()

        return {
            "success": True,
            "channel_id": channel_info.get('channel_id'),
            "channel_name": channel_info.get('channel_name'),
            "message": "YouTube account connected successfully"
        }

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to connect YouTube account: {str(e)}"
        )


@router.post("/youtube/disconnect")
async def disconnect_youtube(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Disconnect YouTube account"""
    current_user.youtube_access_token = None
    current_user.youtube_refresh_token = None
    current_user.youtube_token_expiry = None
    current_user.youtube_channel_id = None
    await db.flush()

    return {"success": True, "message": "YouTube account disconnected"}
