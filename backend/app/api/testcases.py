from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_user
from app.database import get_db
from app.models.template import Template
from app.models.testcase import TestCase, TestCaseSet
from app.models.user import User
from app.schemas.schemas import (
    PaginatedResponse,
    TestCaseCreate,
    TestCaseResponse,
    TestCaseSetCreate,
    TestCaseSetDataUpdate,
    TestCaseSetListItem,
    TestCaseSetResponse,
    TestCaseSetUpdate,
    TestCaseSetVersionResponse,
    TestCaseUpdate,
)
from app.services.export_service import ExportService
from app.services.testcase_service import TestCaseSetService

router = APIRouter()
sets_router = APIRouter(prefix="/sets")


@sets_router.post("", response_model=TestCaseSetResponse, status_code=201)
async def create_test_case_set(
    data: TestCaseSetCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await TestCaseSetService.create(db, data, current_user.id)


@sets_router.get("", response_model=PaginatedResponse)
async def list_test_case_sets(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    template_id: Optional[int] = None,
    keyword: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    items, total = await TestCaseSetService.list_all(
        db,
        page=page,
        page_size=page_size,
        template_id=template_id,
        keyword=keyword,
    )

    list_items: list[TestCaseSetListItem] = []
    for item in items:
        template_name = None
        if item.template_id:
            template_result = await db.execute(
                select(Template.name).where(Template.id == item.template_id)
            )
            template_name = template_result.scalar_one_or_none()

        list_items.append(
            TestCaseSetListItem(
                id=item.id,
                name=item.name,
                template_id=item.template_id,
                template_name=template_name,
                row_count=len(item.data_rows) if item.data_rows else 0,
                version=item.version,
                creator_name=None,
                created_at=item.created_at,
                updated_at=item.updated_at,
            )
        )

    return PaginatedResponse(
        items=list_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
    )


@sets_router.get("/{set_id}", response_model=TestCaseSetResponse)
async def get_test_case_set(set_id: int, db: AsyncSession = Depends(get_db)):
    test_set = await TestCaseSetService.get_by_id(db, set_id)
    if not test_set:
        raise HTTPException(status_code=404, detail="Test case set not found")
    return test_set


@sets_router.put("/{set_id}", response_model=TestCaseSetResponse)
async def update_test_case_set(
    set_id: int,
    data: TestCaseSetUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    del current_user
    test_set = await TestCaseSetService.update_info(db, set_id, data)
    if not test_set:
        raise HTTPException(status_code=404, detail="Test case set not found")
    return test_set


@sets_router.put("/{set_id}/data", response_model=TestCaseSetResponse)
async def save_test_case_data(
    set_id: int,
    data: TestCaseSetDataUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    test_set = await TestCaseSetService.save_data(db, set_id, data, current_user.id)
    if not test_set:
        raise HTTPException(status_code=404, detail="Test case set not found")
    return test_set


@sets_router.delete("/{set_id}", status_code=204)
async def delete_test_case_set(
    set_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    del current_user
    success = await TestCaseSetService.delete(db, set_id)
    if not success:
        raise HTTPException(status_code=404, detail="Test case set not found")


@sets_router.post("/{set_id}/version", response_model=TestCaseSetVersionResponse)
async def create_version_snapshot(
    set_id: int,
    comment: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    snapshot = await TestCaseSetService.create_version_snapshot(
        db, set_id, comment or "", current_user.id
    )
    if not snapshot:
        raise HTTPException(status_code=404, detail="Test case set not found")
    return snapshot


@sets_router.get("/{set_id}/history", response_model=list[TestCaseSetVersionResponse])
async def get_version_history(set_id: int, db: AsyncSession = Depends(get_db)):
    versions = await TestCaseSetService.get_version_history(db, set_id)
    return [TestCaseSetVersionResponse.model_validate(version) for version in versions]


@sets_router.post("/{set_id}/restore", response_model=TestCaseSetResponse)
async def restore_to_version(
    set_id: int,
    version: int = Query(..., ge=1),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    test_set = await TestCaseSetService.restore_version(db, set_id, version, current_user.id)
    if not test_set:
        raise HTTPException(status_code=404, detail="Test case set or version not found")
    return test_set


@sets_router.post("/batch-delete", status_code=204)
async def batch_delete_test_case_sets(
    ids: list[int],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    del current_user
    for set_id in ids:
        success = await TestCaseSetService.delete(db, set_id)
        if not success:
            raise HTTPException(status_code=404, detail=f"Test case set {set_id} not found")


@sets_router.post("/{set_id}/copy", response_model=TestCaseSetResponse)
async def copy_test_case_set(
    set_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    original = await TestCaseSetService.get_by_id(db, set_id)
    if not original:
        raise HTTPException(status_code=404, detail="Test case set not found")

    return await TestCaseSetService.create(
        db,
        TestCaseSetCreate(
            name=f"{original.name} (Copy)",
            template_id=original.template_id,
            data_rows=original.data_rows,
        ),
        current_user.id,
    )


@sets_router.get("/export/{format}")
async def export_test_case_sets(
    format: str,
    ids: str = Query(..., description="Comma-separated IDs"),
    db: AsyncSession = Depends(get_db),
):
    id_list = [int(item) for item in ids.split(",") if item.strip()]
    items = []
    for set_id in id_list:
        item = await TestCaseSetService.get_by_id(db, set_id)
        if item:
            items.append(item)

    if not items:
        raise HTTPException(status_code=404, detail="No test case sets found")

    rows = [
        {
            "id": item.id,
            "name": item.name,
            "template_id": item.template_id,
            "row_count": len(item.data_rows) if item.data_rows else 0,
            "version": item.version,
            "created_at": item.created_at.isoformat() if item.created_at else "",
        }
        for item in items
    ]
    columns = [
        {"name": "ID", "field": "id", "width": 60},
        {"name": "Name", "field": "name", "width": 200},
        {"name": "Template ID", "field": "template_id", "width": 80},
        {"name": "Row Count", "field": "row_count", "width": 80},
        {"name": "Version", "field": "version", "width": 60},
        {"name": "Created At", "field": "created_at", "width": 180},
    ]

    service = ExportService()
    exporters = {
        "excel": service.export_to_excel,
        "csv": service.export_to_csv,
        "word": service.export_to_word,
        "html": service.export_to_html,
    }
    if format not in exporters:
        raise HTTPException(status_code=400, detail=f"Unsupported format: {format}")

    result = await exporters[format](rows, columns, "testcase_sets_export")
    payload = (
        result.encode("utf-8")
        if isinstance(result, str)
        else result.getvalue()
        if hasattr(result, "getvalue")
        else result
    )

    content_type_map = {
        "excel": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "word": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "csv": "text/csv; charset=utf-8",
        "html": "text/html; charset=utf-8",
    }
    extension_map = {"excel": ".xlsx", "word": ".docx", "csv": ".csv", "html": ".html"}
    return StreamingResponse(
        iter([payload]),
        media_type=content_type_map[format],
        headers={
            "Content-Disposition": (
                f'attachment; filename="testcase_sets_export{extension_map[format]}"'
            )
        },
    )


router.include_router(sets_router)


@router.post("/", response_model=TestCaseResponse, status_code=201)
async def create_testcase(
    data: TestCaseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    testcase = TestCase(**data.model_dump(), creator_id=current_user.id)
    db.add(testcase)
    await db.commit()
    await db.refresh(testcase)
    return testcase


@router.get("/", response_model=PaginatedResponse)
async def list_testcases(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    priority: Optional[str] = None,
    status: Optional[str] = None,
    tag: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(TestCase)
    count_query = select(func.count(TestCase.id))
    if priority:
        query = query.where(TestCase.priority == priority)
        count_query = count_query.where(TestCase.priority == priority)
    if status:
        query = query.where(TestCase.status == status)
        count_query = count_query.where(TestCase.status == status)
    if tag:
        query = query.where(TestCase.tags.contains(tag))
        count_query = count_query.where(TestCase.tags.contains(tag))

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    query = (
        query.offset((page - 1) * page_size)
        .limit(page_size)
        .order_by(TestCase.created_at.desc())
    )
    result = await db.execute(query)
    items = result.scalars().all()

    return PaginatedResponse(
        items=[TestCaseResponse.model_validate(item) for item in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/{testcase_id}", response_model=TestCaseResponse)
async def get_testcase(testcase_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(TestCase).where(TestCase.id == testcase_id))
    testcase = result.scalar_one_or_none()
    if not testcase:
        raise HTTPException(status_code=404, detail="Test case not found")
    return testcase


@router.put("/{testcase_id}", response_model=TestCaseResponse)
async def update_testcase(
    testcase_id: int,
    data: TestCaseUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    del current_user
    result = await db.execute(select(TestCase).where(TestCase.id == testcase_id))
    testcase = result.scalar_one_or_none()
    if not testcase:
        raise HTTPException(status_code=404, detail="Test case not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(testcase, key, value)

    await db.commit()
    await db.refresh(testcase)
    return testcase


@router.delete("/{testcase_id}", status_code=204)
async def delete_testcase(
    testcase_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(TestCase).where(TestCase.id == testcase_id))
    testcase = result.scalar_one_or_none()
    if not testcase:
        raise HTTPException(status_code=404, detail="Test case not found")
    if testcase.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")

    await db.delete(testcase)
    await db.commit()
