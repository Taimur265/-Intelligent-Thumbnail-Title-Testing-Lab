from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.template import Template, BrandKit
from app.schemas.template import (
    TemplateCreate, TemplateUpdate, TemplateResponse,
    BrandKitCreate, BrandKitResponse
)
from app.services.storage_service import storage_service

router = APIRouter()


@router.get("/", response_model=List[TemplateResponse])
async def list_templates(
    category: str = None,
    style: str = None,
    include_public: bool = True,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List available templates"""
    if include_public:
        query = select(Template).where(
            or_(
                Template.user_id == current_user.id,
                Template.is_public == True
            )
        )
    else:
        query = select(Template).where(Template.user_id == current_user.id)

    if category:
        query = query.where(Template.category == category)
    if style:
        query = query.where(Template.style == style)

    query = query.order_by(Template.usage_count.desc())

    result = await db.execute(query)
    templates = result.scalars().all()

    return templates


@router.post("/", response_model=TemplateResponse)
async def create_template(
    template_data: TemplateCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new template"""
    template = Template(
        user_id=current_user.id,
        name=template_data.name,
        description=template_data.description,
        element_config=template_data.element_config,
        text_config=template_data.text_config,
        color_scheme=template_data.color_scheme,
        brand_kit_id=template_data.brand_kit_id,
        category=template_data.category,
        tags=template_data.tags,
        style=template_data.style,
        is_public=template_data.is_public
    )
    db.add(template)
    await db.flush()
    await db.refresh(template)

    return template


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific template"""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            or_(
                Template.user_id == current_user.id,
                Template.is_public == True
            )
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
    update_data: TemplateUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a template"""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            Template.user_id == current_user.id
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    for field, value in update_data.dict(exclude_unset=True).items():
        setattr(template, field, value)

    await db.flush()
    await db.refresh(template)

    return template


@router.delete("/{template_id}")
async def delete_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a template"""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            Template.user_id == current_user.id
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    await db.delete(template)
    await db.flush()

    return {"success": True, "message": "Template deleted"}


@router.post("/{template_id}/use")
async def use_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Record template usage and get configuration"""
    result = await db.execute(
        select(Template).where(
            Template.id == template_id,
            or_(
                Template.user_id == current_user.id,
                Template.is_public == True
            )
        )
    )
    template = result.scalar_one_or_none()

    if not template:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Template not found"
        )

    # Increment usage
    template.usage_count += 1
    await db.flush()

    return {
        "element_config": template.element_config,
        "text_config": template.text_config,
        "color_scheme": template.color_scheme
    }


# Brand Kit endpoints
@router.get("/brand-kits/", response_model=List[BrandKitResponse])
async def list_brand_kits(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List user's brand kits"""
    result = await db.execute(
        select(BrandKit).where(BrandKit.user_id == current_user.id)
    )
    brand_kits = result.scalars().all()

    return brand_kits


@router.post("/brand-kits/", response_model=BrandKitResponse)
async def create_brand_kit(
    brand_kit_data: BrandKitCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new brand kit"""
    # If set as default, unset other defaults
    if brand_kit_data.is_default:
        await db.execute(
            select(BrandKit).where(
                BrandKit.user_id == current_user.id,
                BrandKit.is_default == True
            )
        )
        # Would need to update existing defaults here

    brand_kit = BrandKit(
        user_id=current_user.id,
        **brand_kit_data.dict()
    )
    db.add(brand_kit)
    await db.flush()
    await db.refresh(brand_kit)

    return brand_kit


@router.get("/brand-kits/{kit_id}", response_model=BrandKitResponse)
async def get_brand_kit(
    kit_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific brand kit"""
    result = await db.execute(
        select(BrandKit).where(
            BrandKit.id == kit_id,
            BrandKit.user_id == current_user.id
        )
    )
    brand_kit = result.scalar_one_or_none()

    if not brand_kit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand kit not found"
        )

    return brand_kit


@router.delete("/brand-kits/{kit_id}")
async def delete_brand_kit(
    kit_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a brand kit"""
    result = await db.execute(
        select(BrandKit).where(
            BrandKit.id == kit_id,
            BrandKit.user_id == current_user.id
        )
    )
    brand_kit = result.scalar_one_or_none()

    if not brand_kit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Brand kit not found"
        )

    await db.delete(brand_kit)
    await db.flush()

    return {"success": True, "message": "Brand kit deleted"}


@router.get("/community")
async def browse_community_templates(
    category: str = None,
    style: str = None,
    sort_by: str = "usage_count",
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Browse community-shared templates"""
    query = select(Template).where(Template.is_public == True)

    if category:
        query = query.where(Template.category == category)
    if style:
        query = query.where(Template.style == style)

    if sort_by == "usage_count":
        query = query.order_by(Template.usage_count.desc())
    elif sort_by == "rating":
        query = query.order_by(Template.rating.desc())
    elif sort_by == "recent":
        query = query.order_by(Template.created_at.desc())

    query = query.limit(limit)

    result = await db.execute(query)
    templates = result.scalars().all()

    return {"templates": templates}
