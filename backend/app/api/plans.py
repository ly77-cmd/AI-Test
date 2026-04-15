from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models.plan import TestPlan, plan_test_cases, PlanStatus
from app.models.testcase import TestCaseSet
from app.models.user import User
from app.schemas.schemas import (
    TestPlanCreate,
    TestPlanUpdate,
    TestPlanResponse,
    PaginatedResponse,
    PlanTestCaseAssign,
    PlanProgressResponse,
)
from app.api.auth import get_current_user, get_current_active_user
from app.services.plan_service import PlanService

router = APIRouter()


@router.post("/", response_model=TestPlanResponse, status_code=201)
async def create_plan(
    data: TestPlanCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plan = TestPlan(**data.model_dump(), creator_id=current_user.id)
    db.add(plan)
    await db.commit()
    await db.refresh(plan)
    return plan


@router.get("/", response_model=PaginatedResponse)
async def list_plans(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
):
    query = select(TestPlan)
    count_query = select(func.count(TestPlan.id))
    if status:
        query = query.where(TestPlan.status == status)
        count_query = count_query.where(TestPlan.status == status)
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    query = (
        query.offset((page - 1) * page_size)
        .limit(page_size)
        .order_by(TestPlan.created_at.desc())
    )
    result = await db.execute(query)
    items = result.scalars().all()
    return PaginatedResponse(
        items=[TestPlanResponse.model_validate(p) for p in items],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/{plan_id}", response_model=TestPlanResponse)
async def get_plan(plan_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(TestPlan).where(TestPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Test plan not found")
    return plan


@router.put("/{plan_id}", response_model=TestPlanResponse)
async def update_plan(
    plan_id: int,
    data: TestPlanUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(TestPlan).where(TestPlan.id == plan_id))
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Test plan not found")
    if plan.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(plan, key, value)
    await db.commit()
    await db.refresh(plan)
    return plan


@router.delete("/{plan_id}", status_code=204)
async def delete_plan(
    plan_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(TestPlan).where(TestPlan.id == plan_id))
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Test plan not found")
    if plan.creator_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    delete_stmt = plan_test_cases.delete().where(plan_test_cases.c.plan_id == plan_id)
    await db.execute(delete_stmt)
    await db.delete(plan)
    await db.commit()


@router.put("/{plan_id}/cases", response_model=TestPlanResponse)
async def set_plan_cases(
    plan_id: int,
    data: PlanTestCaseAssign,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    result = await db.execute(select(TestPlan).where(TestPlan.id == plan_id))
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Test plan not found")

    delete_stmt = plan_test_cases.delete().where(plan_test_cases.c.plan_id == plan_id)
    await db.execute(delete_stmt)

    for idx, set_id in enumerate(data.testcase_set_ids):
        exists_result = await db.execute(
            select(TestCaseSet).where(TestCaseSet.id == set_id)
        )
        if not exists_result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail=f"TestCaseSet {set_id} not found")
        insert_stmt = plan_test_cases.insert().values(
            plan_id=plan_id,
            testcase_set_id=set_id,
            order_index=idx,
        )
        await db.execute(insert_stmt)

    await db.commit()
    await db.refresh(plan)
    return plan


@router.get("/{plan_id}/cases", response_model=list[dict])
async def get_plan_cases(
    plan_id: int,
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(TestPlan)
        .options(selectinload(TestPlan.test_case_sets))
        .where(TestPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Test plan not found")
    cases_list = []
    for tcs in plan.test_case_sets:
        cases_list.append({
            "id": tcs.id,
            "name": tcs.name,
            "template_id": tcs.template_id,
            "row_count": len(tcs.data_rows) if tcs.data_rows else 0,
            "version": tcs.version,
        })
    return cases_list


@router.get("/{plan_id}/progress", response_model=PlanProgressResponse)
async def get_plan_progress(
    plan_id: int,
    db: AsyncSession = Depends(get_db),
):
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(TestPlan)
        .options(selectinload(TestPlan.test_case_sets))
        .where(TestPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Test plan not found")

    total_sets = len(plan.test_case_sets)
    total_cases = sum(len(s.data_rows) if s.data_rows else 0 for s in plan.test_case_sets)

    executed_cases = 0
    passed_cases = 0
    failed_cases = 0
    blocked_cases = 0
    not_run_cases = total_cases

    execution_rate = round((executed_cases / total_cases * 100), 1) if total_cases > 0 else 0.0
    pass_rate = round((passed_cases / executed_cases * 100), 1) if executed_cases > 0 else 0.0

    return PlanProgressResponse(
        plan_id=plan.id,
        plan_name=plan.name,
        total_sets=total_sets,
        total_cases=total_cases,
        executed_cases=executed_cases,
        passed_cases=passed_cases,
        failed_cases=failed_cases,
        blocked_cases=blocked_cases,
        not_run_cases=not_run_cases,
        execution_rate=execution_rate,
        pass_rate=pass_rate,
    )
