"""Title test routes."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.title import TitleTest, TitleVariant
from app.models.thumbnail import TestStatus
from app.schemas.title import (
    TitleTestCreate, TitleTestResponse,
    TitleVariantCreate, TitleVariantResponse,
    TitleGenerationRequest, TitleGenerationResponse,
    TitleAnalysisResponse
)
from app.services.title_generator import TitleGenerator
from app.services.title_analyzer import TitleAnalyzer

router = APIRouter(prefix="/titles", tags=["Titles"])

title_generator = TitleGenerator()
title_analyzer = TitleAnalyzer()


@router.post("/generate", response_model=TitleGenerationResponse)
async def generate_titles(
    request: TitleGenerationRequest,
    user_id: int = Depends(get_current_user_id)
):
    """Generate AI title variants."""
    titles = await title_generator.generate(
        topic=request.topic,
        keywords=request.keywords,
        style=request.style,
        num_variants=request.num_variants,
        max_length=request.max_length,
        target_emotion=request.target_emotion
    )
    return TitleGenerationResponse(titles=titles)


@router.post("/analyze", response_model=TitleAnalysisResponse)
async def analyze_title(
    title_text: str,
    user_id: int = Depends(get_current_user_id)
):
    """Analyze a title for quality and optimization."""
    analysis = await title_analyzer.analyze(title_text)
    return analysis


@router.get("/tests", response_model=List[TitleTestResponse])
async def list_tests(
    status_filter: TestStatus = None,
    skip: int = 0,
    limit: int = 20,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """List all title tests for user."""
    query = select(TitleTest).where(
        TitleTest.user_id == user_id
    ).options(selectinload(TitleTest.variants))

    if status_filter:
        query = query.where(TitleTest.status == status_filter)

    query = query.order_by(TitleTest.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    tests = result.scalars().all()

    return tests


@router.post("/tests", response_model=TitleTestResponse, status_code=status.HTTP_201_CREATED)
async def create_test(
    test_data: TitleTestCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Create a new title test."""
    # Create test
    test = TitleTest(
        user_id=user_id,
        name=test_data.name,
        description=test_data.description,
        video_id=test_data.video_id,
        test_type=test_data.test_type,
        rotation_interval_hours=test_data.rotation_interval_hours
    )
    db.add(test)
    await db.flush()

    # Create variants
    for variant_data in test_data.variants:
        # Analyze title
        analysis = await title_analyzer.analyze(variant_data.title_text)

        variant = TitleVariant(
            test_id=test.id,
            name=variant_data.name,
            title_text=variant_data.title_text,
            character_count=len(variant_data.title_text),
            keywords=analysis.get("keywords", []),
            emotion_scores=analysis.get("emotion_scores", {}),
            readability_score=analysis.get("readability_score"),
            seo_score=analysis.get("seo_score"),
            predicted_ctr=analysis.get("predicted_ctr"),
            is_control=variant_data.is_control
        )
        db.add(variant)

    await db.commit()
    await db.refresh(test)

    # Load variants relationship
    result = await db.execute(
        select(TitleTest)
        .where(TitleTest.id == test.id)
        .options(selectinload(TitleTest.variants))
    )
    test = result.scalar_one()

    return test


@router.get("/tests/{test_id}", response_model=TitleTestResponse)
async def get_test(
    test_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get a title test by ID."""
    result = await db.execute(
        select(TitleTest)
        .where(TitleTest.id == test_id, TitleTest.user_id == user_id)
        .options(selectinload(TitleTest.variants))
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    return test


@router.post("/tests/{test_id}/start", response_model=TitleTestResponse)
async def start_test(
    test_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Start a title test."""
    result = await db.execute(
        select(TitleTest)
        .where(TitleTest.id == test_id, TitleTest.user_id == user_id)
        .options(selectinload(TitleTest.variants))
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    if test.status != TestStatus.DRAFT:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Test can only be started from draft status"
        )

    from datetime import datetime
    test.status = TestStatus.ACTIVE
    test.start_date = datetime.utcnow()

    await db.commit()
    await db.refresh(test)

    return test


@router.post("/tests/{test_id}/variants", response_model=TitleVariantResponse)
async def add_variant(
    test_id: int,
    variant_data: TitleVariantCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Add a variant to a test."""
    result = await db.execute(
        select(TitleTest)
        .where(TitleTest.id == test_id, TitleTest.user_id == user_id)
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Analyze title
    analysis = await title_analyzer.analyze(variant_data.title_text)

    variant = TitleVariant(
        test_id=test_id,
        name=variant_data.name,
        title_text=variant_data.title_text,
        character_count=len(variant_data.title_text),
        keywords=analysis.get("keywords", []),
        emotion_scores=analysis.get("emotion_scores", {}),
        readability_score=analysis.get("readability_score"),
        seo_score=analysis.get("seo_score"),
        predicted_ctr=analysis.get("predicted_ctr"),
        is_control=variant_data.is_control
    )
    db.add(variant)
    await db.commit()
    await db.refresh(variant)

    return variant


@router.delete("/tests/{test_id}")
async def delete_test(
    test_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Delete a title test."""
    result = await db.execute(
        select(TitleTest)
        .where(TitleTest.id == test_id, TitleTest.user_id == user_id)
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    await db.delete(test)
    await db.commit()

    return {"message": "Test deleted successfully"}
