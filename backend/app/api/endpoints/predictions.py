from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.prediction import CompetitorThumbnail
from app.schemas.thumbnail import CTRPredictionRequest, CTRPredictionResponse
from app.services.prediction_service import prediction_service
from app.services.image_service import image_service
from app.services.ai_service import ai_service
from app.services.storage_service import storage_service

router = APIRouter()


@router.post("/ctr", response_model=CTRPredictionResponse)
async def predict_ctr(
    request: CTRPredictionRequest,
    current_user: User = Depends(get_current_user)
):
    """Predict CTR for a thumbnail"""
    prediction = await prediction_service.predict_ctr(
        request.image_data,
        request.category
    )

    return CTRPredictionResponse(
        predicted_ctr=prediction["predicted_ctr"],
        confidence=prediction["confidence"],
        element_scores=prediction["element_scores"],
        improvement_suggestions=prediction["improvement_suggestions"],
        strengths=prediction["strengths"],
        weaknesses=prediction["weaknesses"]
    )


@router.post("/batch")
async def batch_predict_ctr(
    images: List[str],
    category: str = None,
    current_user: User = Depends(get_current_user)
):
    """Predict CTR for multiple thumbnails"""
    results = await prediction_service.batch_predict(images)

    return {
        "predictions": [
            {
                "index": i,
                "predicted_ctr": r["predicted_ctr"],
                "confidence": r["confidence"],
                "element_scores": r["element_scores"]
            }
            for i, r in enumerate(results)
        ]
    }


@router.post("/suggestions")
async def get_improvement_suggestions(
    image_data: str,
    category: str = None,
    current_user: User = Depends(get_current_user)
):
    """Get AI-powered improvement suggestions"""
    analysis = image_service.analyze_composition(image_data)
    suggestions = await ai_service.get_improvement_suggestions(analysis, category)

    return {
        "analysis": analysis,
        "suggestions": suggestions
    }


@router.post("/compare")
async def compare_thumbnails(
    images: List[str],
    current_user: User = Depends(get_current_user)
):
    """Compare multiple thumbnails and rank them"""
    if len(images) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Need at least 2 images to compare"
        )

    predictions = await prediction_service.batch_predict(images)

    # Sort by predicted CTR
    ranked = sorted(
        enumerate(predictions),
        key=lambda x: x[1]["predicted_ctr"],
        reverse=True
    )

    return {
        "ranking": [
            {
                "rank": i + 1,
                "original_index": idx,
                "predicted_ctr": pred["predicted_ctr"],
                "confidence": pred["confidence"],
                "strengths": pred["strengths"],
                "weaknesses": pred["weaknesses"]
            }
            for i, (idx, pred) in enumerate(ranked)
        ],
        "winner": {
            "index": ranked[0][0],
            "predicted_ctr": ranked[0][1]["predicted_ctr"]
        }
    }


@router.post("/analyze-competitor")
async def analyze_competitor_thumbnail(
    thumbnail_url: str,
    competitor_channel_name: str = None,
    video_title: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Analyze a competitor's thumbnail"""
    import httpx
    import base64

    # Fetch the thumbnail image
    async with httpx.AsyncClient() as client:
        response = await client.get(thumbnail_url)
        if response.status_code != 200:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Could not fetch thumbnail image"
            )
        image_data = base64.b64encode(response.content).decode()

    # Analyze composition
    analysis = image_service.analyze_composition(image_data)

    # Get prediction
    prediction = await prediction_service.predict_ctr(image_data)

    # Store competitor thumbnail
    competitor = CompetitorThumbnail(
        user_id=current_user.id,
        competitor_channel_id="unknown",
        competitor_channel_name=competitor_channel_name,
        video_id="unknown",
        video_title=video_title,
        thumbnail_url=thumbnail_url,
        elements=analysis,
        color_palette=analysis.get("colors"),
        style_classification=_classify_style(analysis),
        estimated_ctr=prediction["predicted_ctr"],
        strengths=prediction["strengths"],
        weaknesses=prediction["weaknesses"]
    )
    db.add(competitor)
    await db.flush()
    await db.refresh(competitor)

    return {
        "id": competitor.id,
        "analysis": analysis,
        "prediction": prediction,
        "style": competitor.style_classification,
        "takeaways": _generate_takeaways(analysis, prediction)
    }


def _classify_style(analysis: dict) -> str:
    """Classify thumbnail style based on analysis"""
    saturation = analysis.get("saturation", 0.5)
    contrast = analysis.get("contrast", 0.3)
    complexity = analysis.get("complexity", 0.3)
    face_count = analysis.get("face_count", 0)

    if saturation > 0.7 and contrast > 0.5:
        return "bold"
    elif saturation < 0.4 and complexity < 0.3:
        return "minimalist"
    elif face_count > 0 and complexity < 0.4:
        return "personality-focused"
    elif complexity > 0.5:
        return "detailed"
    else:
        return "balanced"


def _generate_takeaways(analysis: dict, prediction: dict) -> List[str]:
    """Generate actionable takeaways from competitor analysis"""
    takeaways = []

    if prediction["predicted_ctr"] > 5:
        if analysis.get("face_count", 0) > 0:
            takeaways.append("Face presence contributes to high predicted CTR")
        if analysis.get("saturation", 0) > 0.6:
            takeaways.append("Vibrant colors help this thumbnail stand out")
        if analysis.get("contrast", 0) > 0.5:
            takeaways.append("High contrast makes elements easily visible")

    for strength in prediction.get("strengths", []):
        takeaways.append(f"Strength to emulate: {strength}")

    return takeaways[:5]


@router.get("/history")
async def get_prediction_history(
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get user's prediction history"""
    # This would typically query a predictions log table
    # For now, return competitor analyses
    result = await db.execute(
        select(CompetitorThumbnail).where(
            CompetitorThumbnail.user_id == current_user.id
        ).order_by(CompetitorThumbnail.analyzed_at.desc()).limit(limit)
    )
    items = result.scalars().all()

    return {
        "history": [
            {
                "id": item.id,
                "thumbnail_url": item.thumbnail_url,
                "estimated_ctr": item.estimated_ctr,
                "style": item.style_classification,
                "analyzed_at": item.analyzed_at
            }
            for item in items
        ]
    }
