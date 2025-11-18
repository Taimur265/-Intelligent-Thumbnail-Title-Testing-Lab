from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.title import TitleTest, TitleVariant
from app.schemas.title import (
    TitleGenerationRequest, TitleGenerationResponse,
    TitleAnalysisRequest, TitleAnalysisResponse,
    TitleTestCreate, TitleTestResponse, TitleVariantCreate
)
from app.services.ai_service import ai_service

router = APIRouter()


@router.post("/generate", response_model=TitleGenerationResponse)
async def generate_titles(
    request: TitleGenerationRequest,
    current_user: User = Depends(get_current_user)
):
    """Generate title variants using AI"""
    import time
    start_time = time.time()

    variants = await ai_service.generate_titles(
        topic=request.topic,
        keywords=request.keywords,
        style=request.style,
        target_length=request.target_length,
        num_variants=request.num_variants,
        include_emoji=request.include_emoji
    )

    generation_time = time.time() - start_time

    return TitleGenerationResponse(
        variants=variants,
        generation_time=round(generation_time, 2)
    )


@router.post("/analyze", response_model=TitleAnalysisResponse)
async def analyze_title(
    request: TitleAnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    """Analyze a title for SEO and engagement"""
    analysis = await ai_service.analyze_title(request.title)
    return TitleAnalysisResponse(**analysis)


@router.post("/tests", response_model=TitleTestResponse)
async def create_title_test(
    test_data: TitleTestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new title A/B test"""
    test = TitleTest(
        user_id=current_user.id,
        name=test_data.name,
        video_id=test_data.video_id,
        original_title=test_data.original_title,
        test_type=test_data.test_type,
        duration_hours=test_data.duration_hours,
        auto_select_winner=test_data.auto_select_winner,
        min_impressions=test_data.min_impressions,
        confidence_threshold=test_data.confidence_threshold
    )
    db.add(test)
    await db.flush()
    await db.refresh(test)

    return test


@router.get("/tests", response_model=List[TitleTestResponse])
async def list_title_tests(
    status: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all title tests for current user"""
    query = select(TitleTest).where(TitleTest.user_id == current_user.id)

    if status:
        query = query.where(TitleTest.status == status)

    query = query.order_by(TitleTest.created_at.desc())

    result = await db.execute(query)
    tests = result.scalars().all()

    return tests


@router.get("/tests/{test_id}", response_model=TitleTestResponse)
async def get_title_test(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific title test"""
    result = await db.execute(
        select(TitleTest).where(
            TitleTest.id == test_id,
            TitleTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    return test


@router.post("/tests/{test_id}/variants")
async def add_title_variant(
    test_id: int,
    variant_data: TitleVariantCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a variant to a title test"""
    # Verify test ownership
    result = await db.execute(
        select(TitleTest).where(
            TitleTest.id == test_id,
            TitleTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Analyze title
    analysis = await ai_service.analyze_title(variant_data.title_text)

    variant = TitleVariant(
        test_id=test_id,
        variant_name=variant_data.variant_name,
        title_text=variant_data.title_text,
        character_count=len(variant_data.title_text),
        keywords=analysis.get('keywords'),
        emotion_scores=analysis.get('emotion_scores'),
        readability_score=analysis.get('readability_score'),
        seo_score=analysis.get('seo_score'),
        is_control=variant_data.is_control
    )
    db.add(variant)
    await db.flush()
    await db.refresh(variant)

    return {
        "id": variant.id,
        "variant_name": variant.variant_name,
        "title_text": variant.title_text,
        "character_count": variant.character_count,
        "analysis": analysis
    }


@router.get("/saved")
async def list_saved_titles(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List successful/saved titles"""
    query = select(TitleVariant).join(TitleTest).where(
        TitleTest.user_id == current_user.id,
        TitleVariant.is_winner == True
    ).order_by(TitleVariant.actual_ctr.desc())

    result = await db.execute(query)
    variants = result.scalars().all()

    return [
        {
            "id": v.id,
            "title": v.title_text,
            "ctr": v.actual_ctr,
            "impressions": v.impressions,
            "keywords": v.keywords
        }
        for v in variants
    ]
