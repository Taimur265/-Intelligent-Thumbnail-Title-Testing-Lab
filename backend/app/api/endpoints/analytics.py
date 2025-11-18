from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.services.analytics_service import analytics_service
from app.services.youtube_service import youtube_service

router = APIRouter()


@router.get("/summary")
async def get_analytics_summary(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get summary of all tests and performance"""
    summary = await analytics_service.get_test_summary(current_user.id, db)
    return summary


@router.get("/trends")
async def get_ctr_trends(
    days: int = 30,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get CTR trends over time"""
    trends = await analytics_service.get_channel_ctr_trends(
        current_user.id, db, days
    )
    return trends


@router.get("/elements")
async def get_element_performance(
    element_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get performance metrics for thumbnail elements"""
    performance = await analytics_service.get_element_performance(
        current_user.id, db, element_type
    )
    return {"elements": performance}


@router.get("/test/{test_id}")
async def get_test_analytics(
    test_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get detailed analytics for a specific test"""
    results = await analytics_service.get_test_results(test_id, db)

    if not results:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Test not found"
        )

    return results


@router.get("/export/{test_id}")
async def export_test_report(
    test_id: int,
    format: str = "json",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Export test report in specified format"""
    report = await analytics_service.export_test_report(test_id, db, format)
    return report


@router.get("/youtube/video/{video_id}")
async def get_youtube_video_analytics(
    video_id: str,
    days: int = 7,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get YouTube analytics for a specific video"""
    if not current_user.youtube_access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="YouTube account not connected"
        )

    from datetime import datetime, timedelta
    start_date = datetime.now() - timedelta(days=days)
    end_date = datetime.now()

    analytics = await youtube_service.get_video_analytics(
        video_id,
        current_user.youtube_access_token,
        current_user.youtube_refresh_token,
        start_date,
        end_date
    )

    ctr_data = await youtube_service.get_impressions_and_ctr(
        video_id,
        current_user.youtube_access_token,
        current_user.youtube_refresh_token,
        start_date,
        end_date
    )

    return {
        "video_id": video_id,
        "analytics": analytics,
        "ctr_data": ctr_data
    }


@router.get("/youtube/videos")
async def list_youtube_videos(
    max_results: int = 50,
    current_user: User = Depends(get_current_user)
):
    """List user's YouTube videos"""
    if not current_user.youtube_access_token:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="YouTube account not connected"
        )

    videos = await youtube_service.list_videos(
        current_user.youtube_access_token,
        current_user.youtube_refresh_token,
        max_results
    )

    return {"videos": videos}


@router.get("/competitors")
async def get_competitor_analysis(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get competitor thumbnail analysis"""
    from sqlalchemy import select
    from app.models.prediction import CompetitorThumbnail

    query = select(CompetitorThumbnail).where(
        CompetitorThumbnail.user_id == current_user.id
    ).order_by(CompetitorThumbnail.analyzed_at.desc()).limit(50)

    result = await db.execute(query)
    competitors = result.scalars().all()

    return {
        "competitors": [
            {
                "id": c.id,
                "channel_name": c.competitor_channel_name,
                "video_title": c.video_title,
                "thumbnail_url": c.thumbnail_url,
                "views": c.views,
                "style": c.style_classification,
                "strengths": c.strengths,
                "analyzed_at": c.analyzed_at
            }
            for c in competitors
        ]
    }
