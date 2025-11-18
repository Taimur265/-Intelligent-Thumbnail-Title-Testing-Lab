from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from datetime import datetime, timedelta
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.thumbnail import ThumbnailTest, ThumbnailVariant
from app.schemas.thumbnail import (
    ThumbnailTestCreate, ThumbnailTestResponse, ThumbnailTestUpdate,
    ThumbnailVariantCreate
)
from app.services.storage_service import storage_service
from app.services.prediction_service import prediction_service
from app.services.analytics_service import analytics_service
from app.services.youtube_service import youtube_service

router = APIRouter()


@router.post("/thumbnail", response_model=ThumbnailTestResponse)
async def create_thumbnail_test(
    test_data: ThumbnailTestCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new thumbnail A/B test"""
    test = ThumbnailTest(
        user_id=current_user.id,
        name=test_data.name,
        video_id=test_data.video_id,
        video_title=test_data.video_title,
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


@router.get("/thumbnail", response_model=List[ThumbnailTestResponse])
async def list_thumbnail_tests(
    status: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all thumbnail tests for current user"""
    query = select(ThumbnailTest).where(ThumbnailTest.user_id == current_user.id)

    if status:
        query = query.where(ThumbnailTest.status == status)

    query = query.order_by(ThumbnailTest.created_at.desc())

    result = await db.execute(query)
    tests = result.scalars().all()

    return tests


@router.get("/thumbnail/{test_id}", response_model=ThumbnailTestResponse)
async def get_thumbnail_test(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific thumbnail test with variants"""
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    return test


@router.patch("/thumbnail/{test_id}", response_model=ThumbnailTestResponse)
async def update_thumbnail_test(
    test_id: int,
    update_data: ThumbnailTestUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a thumbnail test"""
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Update fields
    for field, value in update_data.dict(exclude_unset=True).items():
        setattr(test, field, value)

    await db.flush()
    await db.refresh(test)

    return test


@router.post("/thumbnail/{test_id}/variants")
async def add_thumbnail_variant(
    test_id: int,
    variant_data: ThumbnailVariantCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Add a variant to a thumbnail test"""
    # Verify test ownership
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Upload image
    storage_result = await storage_service.upload_image(
        variant_data.image_data,
        folder=f"tests/{test_id}"
    )

    # Get CTR prediction
    prediction = await prediction_service.predict_ctr(variant_data.image_data)

    variant = ThumbnailVariant(
        test_id=test_id,
        variant_name=variant_data.variant_name,
        image_url=storage_result["url"],
        image_key=storage_result["key"],
        thumbnail_data=variant_data.image_data[:1000],  # Store preview
        elements=variant_data.elements,
        text_overlay=variant_data.text_overlay,
        predicted_ctr=prediction["predicted_ctr"],
        prediction_confidence=prediction["confidence"],
        improvement_suggestions=prediction["improvement_suggestions"],
        is_control=variant_data.is_control
    )
    db.add(variant)
    await db.flush()
    await db.refresh(variant)

    return {
        "id": variant.id,
        "variant_name": variant.variant_name,
        "image_url": variant.image_url,
        "predicted_ctr": variant.predicted_ctr,
        "prediction": prediction
    }


@router.post("/thumbnail/{test_id}/start")
async def start_thumbnail_test(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Start a thumbnail A/B test"""
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    if test.status != "draft":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Test is not in draft status"
        )

    # Check for variants
    variants_result = await db.execute(
        select(ThumbnailVariant).where(ThumbnailVariant.test_id == test_id)
    )
    variants = variants_result.scalars().all()

    if len(variants) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Test needs at least 2 variants"
        )

    # Set first variant as active thumbnail on YouTube
    if test.video_id and current_user.youtube_access_token:
        first_variant = variants[0]
        # Would need to fetch full image data here
        # await youtube_service.update_thumbnail(...)

    test.status = "active"
    test.start_date = datetime.utcnow()
    test.end_date = datetime.utcnow() + timedelta(hours=test.duration_hours)

    await db.flush()

    return {"success": True, "message": "Test started", "end_date": test.end_date}


@router.post("/thumbnail/{test_id}/pause")
async def pause_thumbnail_test(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Pause a running thumbnail test"""
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    test.status = "paused"
    await db.flush()

    return {"success": True, "message": "Test paused"}


@router.post("/thumbnail/{test_id}/end")
async def end_thumbnail_test(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """End a thumbnail test and declare winner"""
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Get test results
    results = await analytics_service.get_test_results(test_id, db)

    # Find winner
    winner = results.get("winner")
    if winner:
        test.winner_variant_id = winner["id"]

        # Update winner variant
        winner_variant = await db.execute(
            select(ThumbnailVariant).where(ThumbnailVariant.id == winner["id"])
        )
        winner_variant = winner_variant.scalar_one()
        winner_variant.is_winner = True

    test.status = "completed"
    test.end_date = datetime.utcnow()
    test.statistical_significance = results["significance"]["confidence"]

    await db.flush()

    return {
        "success": True,
        "winner": winner,
        "significance": results["significance"]
    }


@router.get("/thumbnail/{test_id}/results")
async def get_test_results(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get real-time test results"""
    # Verify ownership
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    return await analytics_service.get_test_results(test_id, db)


@router.delete("/thumbnail/{test_id}")
async def delete_thumbnail_test(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a thumbnail test"""
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == current_user.id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Delete variants first
    await db.execute(
        select(ThumbnailVariant).where(ThumbnailVariant.test_id == test_id)
    )

    await db.delete(test)
    await db.flush()

    return {"success": True, "message": "Test deleted"}
