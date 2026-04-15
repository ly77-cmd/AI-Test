from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.plan import TestPlan
from app.schemas.schemas import TestPlanCreate, TestPlanUpdate


class PlanService:
    @staticmethod
    async def create(db: AsyncSession, data: TestPlanCreate, creator_id: int) -> TestPlan:
        plan = TestPlan(**data.model_dump(), creator_id=creator_id)
        db.add(plan)
        await db.commit()
        await db.refresh(plan)
        return plan

    @staticmethod
    async def get_by_id(db: AsyncSession, plan_id: int) -> Optional[TestPlan]:
        result = await db.execute(select(TestPlan).where(TestPlan.id == plan_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_all(
        db: AsyncSession,
        page: int = 1,
        page_size: int = 20,
        **filters,
    ) -> tuple[list[TestPlan], int]:
        query = select(TestPlan)
        count_query = select(func.count(TestPlan.id))
        for key, value in filters.items():
            if value is not None and hasattr(TestPlan, key):
                query = query.where(getattr(TestPlan, key) == value)
                count_query = count_query.where(getattr(TestPlan, key) == value)
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        query = (
            query.offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(TestPlan.created_at.desc())
        )
        result = await db.execute(query)
        items = list(result.scalars().all())
        return items, total or 0

    @staticmethod
    async def update(
        db: AsyncSession,
        plan_id: int,
        data: TestPlanUpdate,
    ) -> Optional[TestPlan]:
        plan = await PlanService.get_by_id(db, plan_id)
        if not plan:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(plan, key, value)
        await db.commit()
        await db.refresh(plan)
        return plan

    @staticmethod
    async def delete(db: AsyncSession, plan_id: int) -> bool:
        plan = await PlanService.get_by_id(db, plan_id)
        if not plan:
            return False
        await db.delete(plan)
        await db.commit()
        return True
