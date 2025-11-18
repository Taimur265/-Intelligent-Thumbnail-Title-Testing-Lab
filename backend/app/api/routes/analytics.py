"""Analytics routes."""
from datetime import datetime, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.thumbnail import ThumbnailTest, ThumbnailVariant, TestStatus
from app.models.title import TitleTest, TitleVariant
from app.models.prediction import PredictionData
from app.models.competitor import CompetitorThumbnail
from app.services.statistics import StatisticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])

stats_service = StatisticsService()


@router.get("/dashboard")
async def get_dashboard(
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get dashboard overview statistics."""
    # Active tests count
    active_thumbnail_tests = await db.execute(
        select(func.count(ThumbnailTest.id)).where(
            ThumbnailTest.user_id == user_id,
            ThumbnailTest.status == TestStatus.ACTIVE
        )
    )
    active_title_tests = await db.execute(
        select(func.count(TitleTest.id)).where(
            TitleTest.user_id == user_id,
            TitleTest.status == TestStatus.ACTIVE
        )
    )

    # Completed tests count
    completed_thumbnail_tests = await db.execute(
        select(func.count(ThumbnailTest.id)).where(
            ThumbnailTest.user_id == user_id,
            ThumbnailTest.status == TestStatus.COMPLETED
        )
    )

    # Total impressions and clicks
    impressions_result = await db.execute(
        select(func.sum(ThumbnailVariant.impressions)).join(ThumbnailTest).where(
            ThumbnailTest.user_id == user_id
        )
    )
    clicks_result = await db.execute(
        select(func.sum(ThumbnailVariant.clicks)).join(ThumbnailTest).where(
            ThumbnailTest.user_id == user_id
        )
    )

    total_impressions = impressions_result.scalar() or 0
    total_clicks = clicks_result.scalar() or 0
    avg_ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0

    return {
        "active_tests": {
            "thumbnails": active_thumbnail_tests.scalar() or 0,
            "titles": active_title_tests.scalar() or 0
        },
        "completed_tests": completed_thumbnail_tests.scalar() or 0,
        "total_impressions": total_impressions,
        "total_clicks": total_clicks,
        "average_ctr": round(avg_ctr, 2)
    }


@router.get("/tests/{test_id}/performance")
async def get_test_performance(
    test_id: int,
    days: int = 7,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get performance data for a specific test over time."""
    # Verify test ownership
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == user_id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    # Get variants with performance
    result = await db.execute(
        select(ThumbnailVariant).where(ThumbnailVariant.test_id == test_id)
    )
    variants = result.scalars().all()

    # Calculate statistics
    variant_data = []
    for variant in variants:
        ctr = (variant.clicks / variant.impressions * 100) if variant.impressions > 0 else 0
        variant_data.append({
            "id": variant.id,
            "name": variant.name,
            "impressions": variant.impressions,
            "clicks": variant.clicks,
            "ctr": round(ctr, 2),
            "predicted_ctr": variant.predicted_ctr,
            "is_winner": variant.is_winner
        })

    # Calculate statistical significance
    significance = await stats_service.calculate_significance(variants)

    return {
        "test_id": test_id,
        "test_name": test.name,
        "status": test.status,
        "variants": variant_data,
        "statistical_significance": significance,
        "winner_id": test.winner_variant_id
    }


@router.get("/elements/performance")
async def get_element_performance(
    element_type: Optional[str] = None,
    limit: int = 20,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get performance data for different thumbnail elements."""
    # This would analyze elements across all tests to find patterns
    # For now, return aggregated data structure

    # Get completed tests with variants
    query = select(ThumbnailVariant).join(ThumbnailTest).where(
        ThumbnailTest.user_id == user_id,
        ThumbnailTest.status == TestStatus.COMPLETED
    )
    result = await db.execute(query)
    variants = result.scalars().all()

    # Aggregate element performance
    element_stats = {
        "faces": {"with_face": {"count": 0, "avg_ctr": 0}, "without_face": {"count": 0, "avg_ctr": 0}},
        "text": {"with_text": {"count": 0, "avg_ctr": 0}, "without_text": {"count": 0, "avg_ctr": 0}},
        "colors": {}
    }

    for variant in variants:
        if variant.impressions < 100:
            continue

        ctr = (variant.clicks / variant.impressions * 100) if variant.impressions > 0 else 0
        elements = variant.elements or {}

        # Face analysis
        has_face = len(elements.get("faces", [])) > 0
        key = "with_face" if has_face else "without_face"
        element_stats["faces"][key]["count"] += 1
        # Running average would be calculated here

        # Text analysis
        has_text = len(elements.get("text", [])) > 0
        key = "with_text" if has_text else "without_text"
        element_stats["text"][key]["count"] += 1

    return element_stats


@router.get("/trends")
async def get_ctr_trends(
    days: int = 30,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get CTR trends over time."""
    start_date = datetime.utcnow() - timedelta(days=days)

    # Get completed tests in date range
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.user_id == user_id,
            ThumbnailTest.created_at >= start_date
        ).order_by(ThumbnailTest.created_at)
    )
    tests = result.scalars().all()

    trends = []
    for test in tests:
        if test.winner_variant_id:
            # Get winner CTR
            result = await db.execute(
                select(ThumbnailVariant).where(
                    ThumbnailVariant.id == test.winner_variant_id
                )
            )
            winner = result.scalar_one_or_none()
            if winner and winner.impressions > 0:
                ctr = winner.clicks / winner.impressions * 100
                trends.append({
                    "date": test.created_at.isoformat(),
                    "test_name": test.name,
                    "winner_ctr": round(ctr, 2)
                })

    return {"trends": trends}


@router.get("/competitors")
async def get_competitor_analysis(
    channel_id: Optional[str] = None,
    limit: int = 20,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get competitor thumbnail analysis."""
    query = select(CompetitorThumbnail)

    if channel_id:
        query = query.where(CompetitorThumbnail.channel_id == channel_id)

    query = query.order_by(CompetitorThumbnail.view_count.desc()).limit(limit)
    result = await db.execute(query)
    thumbnails = result.scalars().all()

    return {
        "competitors": [
            {
                "id": t.id,
                "channel_name": t.channel_name,
                "video_title": t.video_title,
                "thumbnail_url": t.thumbnail_url,
                "view_count": t.view_count,
                "style_classification": t.style_classification,
                "elements": t.elements
            }
            for t in thumbnails
        ]
    }


@router.get("/export/{test_id}")
async def export_test_report(
    test_id: int,
    format: str = "json",
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Export test results as a report."""
    # Get test with variants
    result = await db.execute(
        select(ThumbnailTest).where(
            ThumbnailTest.id == test_id,
            ThumbnailTest.user_id == user_id
        )
    )
    test = result.scalar_one_or_none()

    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    result = await db.execute(
        select(ThumbnailVariant).where(ThumbnailVariant.test_id == test_id)
    )
    variants = result.scalars().all()

    report = {
        "test": {
            "id": test.id,
            "name": test.name,
            "status": test.status,
            "start_date": test.start_date.isoformat() if test.start_date else None,
            "end_date": test.end_date.isoformat() if test.end_date else None,
            "statistical_significance": test.statistical_significance
        },
        "variants": [
            {
                "name": v.name,
                "impressions": v.impressions,
                "clicks": v.clicks,
                "ctr": round((v.clicks / v.impressions * 100), 2) if v.impressions > 0 else 0,
                "predicted_ctr": v.predicted_ctr,
                "is_winner": v.is_winner
            }
            for v in variants
        ],
        "generated_at": datetime.utcnow().isoformat()
    }

    return report
