from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.models.template import Template as TemplateModel
from app.schemas.schemas import (
    TemplateCreateRequest,
    TemplateUpdateRequest,
    TemplateResponse,
    TemplateListItem,
    PaginatedResponse,
)
from app.services.template_service import TemplateService
from app.api.auth import get_current_user

router = APIRouter()


@router.post("", response_model=TemplateResponse, status_code=201)
async def create_template(
    data: TemplateCreateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    template = await TemplateService.create(db, data, creator_id=current_user.id)
    return template


@router.get("", response_model=PaginatedResponse)
async def list_templates(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    items, total = await TemplateService.list_all(
        db, page=page, page_size=page_size, keyword=keyword
    )
    list_items = []
    for t in items:
        creator_name = "系统"
        if t.creator_id:
            creator_result = await db.execute(
                select(User.full_name).where(User.id == t.creator_id)
            )
            name = creator_result.scalar_one_or_none()
            if name:
                creator_name = name
        list_items.append(
            TemplateListItem(
                id=t.id,
                name=t.name,
                description=t.description or "",
                column_count=len(t.columns_def) if t.columns_def else 0,
                is_builtin=t.is_builtin,
                creator_name=creator_name,
                created_at=t.created_at,
            )
        )
    return PaginatedResponse(
        items=list_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/builtin", response_model=list[TemplateResponse])
async def list_builtin_templates(
    db: AsyncSession = Depends(get_db),
):
    templates = await TemplateService.list_builtin(db)
    return [TemplateResponse.model_validate(t) for t in templates]


@router.get("/{template_id}", response_model=TemplateResponse)
async def get_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
):
    template = await TemplateService.get_by_id(db, template_id)
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    return template


@router.put("/{template_id}", response_model=TemplateResponse)
async def update_template(
    template_id: int,
    data: TemplateUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    template = await TemplateService.update(db, template_id, data)
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")
    return template


@router.delete("/{template_id}", status_code=204)
async def delete_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        await TemplateService.delete(db, template_id)
    except Exception as e:
        raise HTTPException(status_code=403, detail=str(e))


@router.post("/{template_id}/duplicate", response_model=TemplateResponse, status_code=201)
async def duplicate_template(
    template_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        new_template = await TemplateService.duplicate(db, template_id, creator_id=current_user.id)
        return new_template
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))
