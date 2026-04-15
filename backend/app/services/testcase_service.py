from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.models.testcase import TestCase, TestCaseSet, TestCaseSetVersion
from app.schemas.schemas import (
    TestCaseCreate,
    TestCaseUpdate,
    TestCaseSetCreate,
    TestCaseSetUpdate,
    TestCaseSetDataUpdate,
)


class TestCaseService:
    @staticmethod
    async def create(db: AsyncSession, data: TestCaseCreate, creator_id: int) -> TestCase:
        testcase = TestCase(**data.model_dump(), creator_id=creator_id)
        db.add(testcase)
        await db.commit()
        await db.refresh(testcase)
        return testcase

    @staticmethod
    async def get_by_id(db: AsyncSession, testcase_id: int) -> Optional[TestCase]:
        result = await db.execute(select(TestCase).where(TestCase.id == testcase_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_all(
        db: AsyncSession,
        page: int = 1,
        page_size: int = 20,
        **filters,
    ) -> tuple[list[TestCase], int]:
        query = select(TestCase)
        count_query = select(func.count(TestCase.id))
        for key, value in filters.items():
            if value is not None and hasattr(TestCase, key):
                query = query.where(getattr(TestCase, key) == value)
                count_query = count_query.where(getattr(TestCase, key) == value)
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        query = (
            query.offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(TestCase.created_at.desc())
        )
        result = await db.execute(query)
        items = list(result.scalars().all())
        return items, total or 0

    @staticmethod
    async def update(
        db: AsyncSession,
        testcase_id: int,
        data: TestCaseUpdate,
    ) -> Optional[TestCase]:
        testcase = await TestCaseService.get_by_id(db, testcase_id)
        if not testcase:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(testcase, key, value)
        await db.commit()
        await db.refresh(testcase)
        return testcase

    @staticmethod
    async def delete(db: AsyncSession, testcase_id: int) -> bool:
        testcase = await TestCaseService.get_by_id(db, testcase_id)
        if not testcase:
            return False
        await db.delete(testcase)
        await db.commit()
        return True

    @staticmethod
    async def search_by_tag(db: AsyncSession, tag: str) -> list[TestCase]:
        result = await db.execute(select(TestCase).where(TestCase.tags.contains(tag)))
        return list(result.scalars().all())


class TestCaseSetService:
    @staticmethod
    async def create(
        db: AsyncSession, data: TestCaseSetCreate, creator_id: int
    ) -> TestCaseSet:
        test_set = TestCaseSet(
            name=data.name,
            template_id=data.template_id,
            data_rows=data.data_rows or [],
            version=1,
            creator_id=creator_id,
        )
        db.add(test_set)
        await db.commit()
        await db.refresh(test_set)
        return test_set

    @staticmethod
    async def get_by_id(db: AsyncSession, set_id: int) -> Optional[TestCaseSet]:
        result = await db.execute(select(TestCaseSet).where(TestCaseSet.id == set_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_all(
        db: AsyncSession,
        page: int = 1,
        page_size: int = 20,
        template_id: Optional[int] = None,
        keyword: Optional[str] = None,
    ) -> tuple[list[TestCaseSet], int]:
        from sqlalchemy import or_

        query = select(TestCaseSet)
        count_query = select(func.count(TestCaseSet.id))

        if template_id:
            query = query.where(TestCaseSet.template_id == template_id)
            count_query = count_query.where(TestCaseSet.template_id == template_id)

        if keyword:
            filter_cond = or_(
                TestCaseSet.name.ilike(f"%{keyword}%"),
            )
            query = query.where(filter_cond)
            count_query = count_query.where(filter_cond)

        total_result = await db.execute(count_query)
        total = total_result.scalar()

        query = (
            query.offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(TestCaseSet.updated_at))
        )
        result = await db.execute(query)
        items = list(result.scalars().all())
        return items, total or 0

    @staticmethod
    async def update_info(
        db: AsyncSession, set_id: int, data: TestCaseSetUpdate
    ) -> Optional[TestCaseSet]:
        test_set = await TestCaseSetService.get_by_id(db, set_id)
        if not test_set:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(test_set, key, value)
        await db.commit()
        await db.refresh(test_set)
        return test_set

    @staticmethod
    async def save_data(
        db: AsyncSession, set_id: int, data: TestCaseSetDataUpdate, user_id: int
    ) -> Optional[TestCaseSet]:
        test_set = await TestCaseSetService.get_by_id(db, set_id)
        if not test_set:
            return None
        test_set.data_rows = data.data_rows
        test_set.version += 1
        await db.commit()
        await db.refresh(test_set)

        version_record = TestCaseSetVersion(
            set_id=set_id,
            version=test_set.version,
            data_rows=data.data_rows,
            comment=data.comment or f"Auto-save v{test_set.version}",
            created_by=user_id,
        )
        db.add(version_record)
        await db.commit()
        return test_set

    @staticmethod
    async def delete(db: AsyncSession, set_id: int) -> bool:
        test_set = await TestCaseSetService.get_by_id(db, set_id)
        if not test_set:
            return False
        await db.delete(test_set)
        await db.commit()
        return True

    @staticmethod
    async def create_version_snapshot(
        db: AsyncSession, set_id: int, comment: str, user_id: int
    ) -> Optional[TestCaseSetVersion]:
        test_set = await TestCaseSetService.get_by_id(db, set_id)
        if not test_set:
            return None
        new_version = (test_set.version or 0) + 1
        snapshot = TestCaseSetVersion(
            set_id=set_id,
            version=new_version,
            data_rows=test_set.data_rows,
            comment=comment,
            created_by=user_id,
        )
        db.add(snapshot)
        test_set.version = new_version
        await db.commit()
        await db.refresh(snapshot)
        return snapshot

    @staticmethod
    async def get_version_history(
        db: AsyncSession, set_id: int
    ) -> list[TestCaseSetVersion]:
        result = await db.execute(
            select(TestCaseSetVersion)
            .where(TestCaseSetVersion.set_id == set_id)
            .order_by(desc(TestCaseSetVersion.version))
        )
        return list(result.scalars().all())

    @staticmethod
    async def restore_version(
        db: AsyncSession, set_id: int, version_number: int, user_id: int
    ) -> Optional[TestCaseSet]:
        test_set = await TestCaseSetService.get_by_id(db, set_id)
        if not test_set:
            return None
        result = await db.execute(
            select(TestCaseSetVersion).where(
                TestCaseSetVersion.set_id == set_id,
                TestCaseSetVersion.version == version_number,
            )
        )
        version_record = result.scalar_one_or_none()
        if not version_record:
            return None
        test_set.data_rows = version_record.data_rows
        test_set.version = (test_set.version or 0) + 1
        restored_snapshot = TestCaseSetVersion(
            set_id=set_id,
            version=test_set.version,
            data_rows=version_record.data_rows,
            comment=f"Restored from v{version_number}",
            created_by=user_id,
        )
        db.add(restored_snapshot)
        await db.commit()
        await db.refresh(test_set)
        return test_set
