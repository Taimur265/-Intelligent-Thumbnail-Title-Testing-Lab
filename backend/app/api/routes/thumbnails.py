"""Thumbnail test routes."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.thumbnail import ThumbnailTest, ThumbnailVariant, TestStatus
from app.schemas.thumbnail import (
    ThumbnailTestCreate, ThumbnailTestResponse, ThumbnailTestUpdate,
    ThumbnailVariantCreate, ThumbnailVariantResponse,
    CTRPredictionRequest, CTRPredictionResponse,
    ThumbnailGenerationRequest
)
from app.services.image_processor import ImageProcessor
from app.services.ctr_predictor import CTRPredictor

router = APIRouter(prefix="/thumbnails", tags=["Thumbnails"])

image_processor = ImageProcessor()
ctr_predictor = CTRPredictor()


@router.post("/upload")
async def upload_thumbnail(
    file: UploadFile = File(...),
    user_id: int = Depends(get_current_user_id)
):
    """Upload a thumbnail image."""
    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Supported: JPEG, PNG, WebP"
        )

    # Process and upload image
    result = await image_processor.upload_image(file, user_id)
    return result


@router.post("/generate")
async def generate_thumbnails(
    request: ThumbnailGenerationRequest,
    user_id: int = Depends(get_current_user_id)
):
    """Generate AI thumbnail variants from video frames."""
    variants = await image_processor.generate_variants(
        video_url=request.video_url,
        video_frames=request.video_frames,
        title=request.title,
        style_preferences=request.style_preferences,
        num_variants=request.num_variants
    )
    return {"variants": variants}


@router.post("/predict", response_model=CTRPredictionResponse)
async def predict_ctr(
    request: CTRPredictionRequest,
    user_id: int = Depends(get_current_user_id)
):
    """Predict CTR for a thumbnail."""
    prediction = await ctr_predictor.predict(
        image_url=request.image_url,
        elements=request.elements,
        channel_category=request.channel_category
    )
    return prediction


@router.get("/tests", response_model=List[ThumbnailTestResponse])
async def list_tests(
    status_filter: TestStatus = None,
    skip: int = 0,
    limit: int = 20,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """List all thumbnail tests for user."""
    query = select(ThumbnailTest).where(
        ThumbnailTest.user_id == user_id
    ).options(selectinload(ThumbnailTest.variants))

    if status_filter:
        query = query.where(ThumbnailTest.status == status_filter)

    query = query.order_by(ThumbnailTest.created_at.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    tests = result.scalars().all()

    return tests


@router.post("/tests", response_model=ThumbnailTestResponse, status_code=status.HTTP_201_CREATED)
async def create_test(
    test_data: ThumbnailTestCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Create a new thumbnail test."""
    # Create test
    test = ThumbnailTest(
        user_id=user_id,
        name=test_data.name,
        description=test_data.description,
        video_id=test_data.video_id,
        video_title=test_data.video_title,
        test_type=test_data.test_type,
        rotation_interval_hours=test_data.rotation_interval_hours,
        segments=test_data.segments
    )
    db.add(test)
    await db.flush()

    # Create variants
    for i, variant_data in enumerate(test_data.variants):
        variant = ThumbnailVariant(
            test_id=test.id,
            name=variant_data.name,
            position=i,
            image_url=variant_data.image_url,
            elements=variant_data.elements,
            is_control=variant_data.is_control
        )
        db.add(variant)

    await db.commit()
    await db.refresh(test)

    # Load variants relationship
    result = await db.execute(
        select(ThumbnailTest)
        .where(ThumbnailTest.id == test.id)
        .options(selectinload(ThumbnailTest.variants))
    )
    test = result.scalar_one()

    return test


@router.get("/tests/{test_id}", response_model=ThumbnailTestResponse)
async def get_test(
    test_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get a thumbnail test by ID."""
    result = await db.execute(
        select(ThumbnailTest)
        .where(ThumbnailTest.id == test_id, ThumbnailTest.user_id == user_id)
        .options(selectinload(ThumbnailTest.variants))
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    return test


@router.patch("/tests/{test_id}", response_model=ThumbnailTestResponse)
async def update_test(
    test_id: int,
    test_data: ThumbnailTestUpdate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Update a thumbnail test."""
    result = await db.execute(
        select(ThumbnailTest)
        .where(ThumbnailTest.id == test_id, ThumbnailTest.user_id == user_id)
        .options(selectinload(ThumbnailTest.variants))
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Update fields
    for field, value in test_data.model_dump(exclude_unset=True).items():
        setattr(test, field, value)

    await db.commit()
    await db.refresh(test)

    return test


@router.post("/tests/{test_id}/start", response_model=ThumbnailTestResponse)
async def start_test(
    test_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Start a thumbnail test."""
    result = await db.execute(
        select(ThumbnailTest)
        .where(ThumbnailTest.id == test_id, ThumbnailTest.user_id == user_id)
        .options(selectinload(ThumbnailTest.variants))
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

    if len(test.variants) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Test requires at least 2 variants"
        )

    from datetime import datetime
    test.status = TestStatus.ACTIVE
    test.start_date = datetime.utcnow()

    await db.commit()
    await db.refresh(test)

    return test


@router.post("/tests/{test_id}/variants", response_model=ThumbnailVariantResponse)
async def add_variant(
    test_id: int,
    variant_data: ThumbnailVariantCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Add a variant to a test."""
    result = await db.execute(
        select(ThumbnailTest)
        .where(ThumbnailTest.id == test_id, ThumbnailTest.user_id == user_id)
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Get position
    result = await db.execute(
        select(ThumbnailVariant)
        .where(ThumbnailVariant.test_id == test_id)
    )
    existing_count = len(result.scalars().all())

    variant = ThumbnailVariant(
        test_id=test_id,
        name=variant_data.name,
        position=existing_count,
        image_url=variant_data.image_url,
        elements=variant_data.elements,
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
    """Delete a thumbnail test."""
    result = await db.execute(
        select(ThumbnailTest)
        .where(ThumbnailTest.id == test_id, ThumbnailTest.user_id == user_id)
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
