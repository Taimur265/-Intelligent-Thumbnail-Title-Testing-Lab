"""Template routes."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models.template import Template
from app.schemas.template import TemplateCreate, TemplateResponse, TemplateUpdate

router = APIRouter(prefix="/templates", tags=["Templates"])


@router.get("", response_model=List[TemplateResponse])
async def list_templates(
    include_public: bool = True,
    category: str = None,
    skip: int = 0,
    limit: int = 20,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """List templates (user's and optionally public)."""
    if include_public:
        query = select(Template).where(
            or_(Template.user_id == user_id, Template.is_public == True)
        )
    else:
        query = select(Template).where(Template.user_id == user_id)

    if category:
        query = query.where(Template.category == category)

    query = query.order_by(Template.usage_count.desc()).offset(skip).limit(limit)
    result = await db.execute(query)
    templates = result.scalars().all()

    return templates


@router.post("", response_model=TemplateResponse, status_code=status.HTTP_201_CREATED)
async def create_template(
    template_data: TemplateCreate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Create a new template."""
    template = Template(
        user_id=user_id,
        name=template_data.name,
        description=template_data.description,
        category=template_data.category,
        preview_url=template_data.preview_url,
        elements_config=template_data.elements_config,
        uses_brand_kit=template_data.uses_brand_kit,
        is_public=template_data.is_public,
        tags=template_data.tags,
        style_tags=template_data.style_tags
    )
    db.add(template)
    await db.commit()
    await db.refresh(template)

    return template


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Get a template by ID."""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            or_(Template.user_id == user_id, Template.is_public == True)
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    return template


@router.patch("/{template_id}", response_model=TemplateResponse)
async def update_template(
    template_id: int,
    template_data: TemplateUpdate,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Update a template."""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            Template.user_id == user_id
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    for field, value in template_data.model_dump(exclude_unset=True).items():
        setattr(template, field, value)

    await db.commit()
    await db.refresh(template)

    return template


@router.post("/{template_id}/apply")
async def apply_template(
    template_id: int,
    placeholders: dict,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Apply a template to create a new thumbnail."""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            or_(Template.user_id == user_id, Template.is_public == True)
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    # Increment usage count
    template.usage_count += 1
    await db.commit()

    # TODO: Apply template with placeholders and generate image
    return {
        "message": "Template applied",
        "template_id": template_id,
        "config": template.elements_config,
        "placeholders": placeholders
    }


@router.post("/{template_id}/like")
async def like_template(
    template_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Like a public template."""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            Template.is_public == True
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    template.likes += 1
    await db.commit()

    return {"likes": template.likes}


@router.delete("/{template_id}")
async def delete_template(
    template_id: int,
    user_id: int = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db)
):
    """Delete a template."""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            Template.user_id == user_id
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    await db.delete(template)
    await db.commit()

    return {"message": "Template deleted successfully"}
