from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_active_user
from app.database import get_db
from app.models.plan import PlanStatus, TestPlan
from app.models.testcase import TestCase, TestCaseStatus
from app.models.user import User

router = APIRouter()

WEEKDAY_LABELS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]

ACTIVITY_TEMPLATES = [
    {
        "id": 1,
        "type": "create",
        "description": "创建了新的冒烟测试用例集。",
        "target_type": "testcase",
        "minutes_ago": 10,
    },
    {
        "id": 2,
        "type": "update",
        "description": "更新了回归测试计划。",
        "target_type": "plan",
        "minutes_ago": 30,
    },
    {
        "id": 3,
        "type": "export",
        "description": "导出了最新执行报告。",
        "target_type": "report",
        "minutes_ago": 60,
    },
    {
        "id": 4,
        "type": "upload",
        "description": "上传了需求说明文档。",
        "target_type": "document",
        "minutes_ago": 120,
    },
    {
        "id": 5,
        "type": "ai_generate",
        "description": "基于知识库生成了测试用例草稿。",
        "target_type": "ai_tool",
        "minutes_ago": 240,
    },
]


@router.get("/stats")
async def get_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    del current_user

    total_cases_result = await db.execute(select(func.count(TestCase.id)))
    total_test_cases = total_cases_result.scalar() or 0

    active_plans_result = await db.execute(
        select(func.count(TestPlan.id)).where(TestPlan.status == PlanStatus.IN_PROGRESS)
    )
    active_plans = active_plans_result.scalar() or 0

    completed_plans_result = await db.execute(
        select(func.count(TestPlan.id)).where(TestPlan.status == PlanStatus.COMPLETED)
    )
    completed_plans = completed_plans_result.scalar() or 0

    paused_plans_result = await db.execute(
        select(func.count(TestPlan.id)).where(TestPlan.status == PlanStatus.DRAFT)
    )
    paused_plans = paused_plans_result.scalar() or 0

    total_plans_result = await db.execute(select(func.count(TestPlan.id)))
    total_plans = total_plans_result.scalar() or 0

    passed_result = await db.execute(
        select(func.count(TestCase.id)).where(TestCase.status == TestCaseStatus.ACTIVE)
    )
    passed_count = passed_result.scalar() or 0

    failed_result = await db.execute(
        select(func.count(TestCase.id)).where(
            TestCase.status.in_([TestCaseStatus.DEPRECATED, TestCaseStatus.ARCHIVED])
        )
    )
    failed_count = failed_result.scalar() or 0

    total_executed = passed_count + failed_count
    pass_rate = (
        round((passed_count / total_executed) * 100, 1) if total_executed > 0 else 0.0
    )

    week_ago = datetime.utcnow() - timedelta(days=7)
    new_this_week_result = await db.execute(
        select(func.count(TestCase.id)).where(TestCase.created_at >= week_ago)
    )
    new_this_week = new_this_week_result.scalar() or 0

    return {
        "total_test_cases": total_test_cases,
        "total_plans": total_plans,
        "active_plans": active_plans,
        "completed_plans": completed_plans,
        "paused_plans": paused_plans,
        "pass_rate": pass_rate,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "defect_count": failed_count,
        "new_this_week": new_this_week,
    }


@router.get("/weekly-trend")
async def get_weekly_trend(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    del current_user

    today = datetime.utcnow()
    trend: list[dict[str, str | int]] = []

    for offset in range(6, -1, -1):
        day = today - timedelta(days=offset)
        start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start + timedelta(days=1)
        result = await db.execute(
            select(func.count(TestCase.id))
            .where(TestCase.created_at >= start)
            .where(TestCase.created_at < end)
        )
        trend.append(
            {
                "day": day.strftime("%m/%d"),
                "weekday": WEEKDAY_LABELS[day.weekday()],
                "count": result.scalar() or 0,
            }
        )

    return {"trend": trend}


@router.get("/recent-cases")
async def get_recent_cases(
    limit: int = 10,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    del current_user

    result = await db.execute(select(TestCase).order_by(TestCase.updated_at.desc()).limit(limit))
    cases = result.scalars().all()
    return {
        "items": [
            {
                "id": str(case.id),
                "name": case.title,
                "status": case.status.value if hasattr(case.status, "value") else str(case.status),
                "priority": case.priority.value
                if hasattr(case.priority, "value")
                else str(case.priority),
                "updated_at": case.updated_at.isoformat() if case.updated_at else "",
            }
            for case in cases
        ]
    }


@router.get("/activities")
async def get_activities(
    limit: int = 10,
    current_user: User = Depends(get_current_active_user),
):
    del current_user

    now = datetime.utcnow()
    activities = [
        {
            "id": item["id"],
            "type": item["type"],
            "description": item["description"],
            "target_type": item["target_type"],
            "timestamp": (now - timedelta(minutes=item["minutes_ago"])).isoformat(),
        }
        for item in ACTIVITY_TEMPLATES
    ]
    return {"items": activities[:limit]}
