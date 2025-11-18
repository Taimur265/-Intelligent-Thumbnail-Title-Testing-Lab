from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import base64
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.thumbnail import ThumbnailVariant, ElementLibrary
from app.schemas.thumbnail import (
    ThumbnailVariantCreate, ThumbnailVariantResponse,
    ThumbnailGenerationRequest, ThumbnailGenerationResponse
)
from app.services.image_service import image_service
from app.services.storage_service import storage_service

router = APIRouter()


@router.post("/upload")
async def upload_thumbnail(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload a thumbnail image"""
    # Read file
    contents = await file.read()
    image_data = base64.b64encode(contents).decode()

    # Upload to storage
    result = await storage_service.upload_image(
        image_data,
        folder=f"thumbnails/{current_user.id}"
    )

    # Analyze composition
    analysis = image_service.analyze_composition(image_data)

    return {
        "url": result["url"],
        "key": result["key"],
        "analysis": analysis
    }


@router.post("/process/detect-faces")
async def detect_faces(
    image_data: str,
    current_user: User = Depends(get_current_user)
):
    """Detect faces in thumbnail image"""
    faces = image_service.detect_faces(image_data)
    return {"faces": faces, "count": len(faces)}


@router.post("/process/crop-face")
async def crop_face(
    image_data: str,
    face_index: int = 0,
    padding: float = 0.3,
    current_user: User = Depends(get_current_user)
):
    """Crop face from thumbnail"""
    result = image_service.crop_face(image_data, face_index, padding)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No face found at specified index"
        )
    return {"cropped_image": result}


@router.post("/process/add-text")
async def add_text_overlay(
    image_data: str,
    text: str,
    position: str = "bottom",
    font_size: int = 48,
    font_color: str = "#FFFFFF",
    stroke_color: str = "#000000",
    stroke_width: int = 2,
    current_user: User = Depends(get_current_user)
):
    """Add text overlay to thumbnail"""
    result = image_service.add_text_overlay(
        image_data, text, position, font_size,
        font_color, stroke_color, stroke_width
    )
    return {"processed_image": result}


@router.post("/process/color-grade")
async def apply_color_grade(
    image_data: str,
    preset: str = "vibrant",
    current_user: User = Depends(get_current_user)
):
    """Apply color grading preset to thumbnail"""
    result = image_service.apply_color_grade(image_data, preset)
    return {"processed_image": result}


@router.post("/process/remove-background")
async def remove_background(
    image_data: str,
    current_user: User = Depends(get_current_user)
):
    """Remove background from thumbnail"""
    result = image_service.remove_background(image_data)
    return {"processed_image": result}


@router.post("/process/resize-youtube")
async def resize_for_youtube(
    image_data: str,
    current_user: User = Depends(get_current_user)
):
    """Resize image to YouTube thumbnail dimensions"""
    result = image_service.resize_for_youtube(image_data)
    return {"processed_image": result}


@router.post("/analyze")
async def analyze_thumbnail(
    image_data: str,
    current_user: User = Depends(get_current_user)
):
    """Analyze thumbnail composition"""
    analysis = image_service.analyze_composition(image_data)
    return analysis


@router.get("/elements", response_model=List[dict])
async def list_elements(
    element_type: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List available elements from library"""
    query = select(ElementLibrary).where(
        (ElementLibrary.user_id == current_user.id) |
        (ElementLibrary.user_id == None)  # System elements
    )

    if element_type:
        query = query.where(ElementLibrary.element_type == element_type)

    query = query.order_by(ElementLibrary.performance_score.desc())

    result = await db.execute(query)
    elements = result.scalars().all()

    return [
        {
            "id": e.id,
            "type": e.element_type,
            "name": e.name,
            "image_url": e.image_url,
            "configuration": e.configuration,
            "performance_score": e.performance_score,
            "usage_count": e.usage_count
        }
        for e in elements
    ]


@router.post("/elements")
async def create_element(
    element_type: str,
    name: str,
    image_data: str = None,
    configuration: dict = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new element in library"""
    image_url = None
    if image_data:
        result = await storage_service.upload_image(
            image_data,
            folder=f"elements/{current_user.id}"
        )
        image_url = result["url"]

    element = ElementLibrary(
        user_id=current_user.id,
        element_type=element_type,
        name=name,
        image_url=image_url,
        configuration=configuration
    )
    db.add(element)
    await db.flush()
    await db.refresh(element)

    return {
        "id": element.id,
        "type": element.element_type,
        "name": element.name,
        "image_url": element.image_url
    }


@router.post("/generate", response_model=ThumbnailGenerationResponse)
async def generate_thumbnails(
    request: ThumbnailGenerationRequest,
    current_user: User = Depends(get_current_user)
):
    """Generate AI thumbnail variants"""
    import time
    start_time = time.time()

    variants = []

    # For now, apply different presets to generate variants
    presets = ["vibrant", "dramatic", "warm", "cool"]

    for i in range(min(request.num_variants, len(presets))):
        if request.video_frames and len(request.video_frames) > i:
            base_image = request.video_frames[i]
        elif request.video_frames:
            base_image = request.video_frames[0]
        else:
            continue

        # Apply color grade
        processed = image_service.apply_color_grade(base_image, presets[i])

        # Add text if requested
        if request.include_text and request.text_content:
            processed = image_service.add_text_overlay(
                processed,
                request.text_content,
                position="bottom",
                font_size=48
            )

        # Resize for YouTube
        processed = image_service.resize_for_youtube(processed)

        variants.append({
            "variant_name": chr(65 + i),  # A, B, C, D
            "image_data": processed,
            "style": presets[i],
            "analysis": image_service.analyze_composition(processed)
        })

    generation_time = time.time() - start_time

    return ThumbnailGenerationResponse(
        variants=variants,
        generation_time=round(generation_time, 2)
    )
