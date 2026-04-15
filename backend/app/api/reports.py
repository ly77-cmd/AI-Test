from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.api.auth import get_current_active_user
from app.database import get_db
from app.models.plan import TestPlan
from app.models.user import User

router = APIRouter()


@router.get("/generate/{plan_id}")
async def generate_report(
    plan_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    del current_user

    result = await db.execute(
        select(TestPlan)
        .options(selectinload(TestPlan.test_case_sets))
        .where(TestPlan.id == plan_id)
    )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(status_code=404, detail="Test plan not found")

    total_sets = len(plan.test_case_sets)
    total_cases = sum(len(test_set.data_rows or []) for test_set in plan.test_case_sets)
    executed_cases = 0
    passed_cases = 0
    failed_cases = 0
    blocked_cases = 0
    not_run_cases = total_cases

    execution_rate = (
        round((executed_cases / total_cases) * 100, 1) if total_cases > 0 else 0.0
    )
    pass_rate = (
        round((passed_cases / executed_cases) * 100, 1) if executed_cases > 0 else 0.0
    )

    details = [
        {
            "set_index": index + 1,
            "set_name": test_set.name,
            "template_id": test_set.template_id,
            "row_count": len(test_set.data_rows or []),
            "version": test_set.version,
        }
        for index, test_set in enumerate(plan.test_case_sets)
    ]

    return {
        "plan_name": plan.name,
        "plan_id": plan.id,
        "status": plan.status.value if hasattr(plan.status, "value") else str(plan.status),
        "generated_at": datetime.utcnow().isoformat(),
        "summary": {
            "total_test_sets": total_sets,
            "total_test_cases": total_cases,
            "execution_rate": execution_rate,
            "pass_rate": pass_rate,
            "defect_count": failed_cases + blocked_cases,
        },
        "details": details,
        "charts_data": {
            "status_distribution": [
                {"name": "Passed", "value": passed_cases},
                {"name": "Failed", "value": failed_cases},
                {"name": "Blocked", "value": blocked_cases},
                {"name": "Not Run", "value": not_run_cases},
            ],
            "daily_trend": [
                {
                    "date": datetime.utcnow().strftime("%Y-%m-%d"),
                    "executed": executed_cases,
                    "passed": passed_cases,
                    "failed": failed_cases,
                }
            ],
            "module_coverage": [
                {
                    "module": test_set.name,
                    "total": len(test_set.data_rows or []),
                    "executed": 0,
                    "passed": 0,
                }
                for test_set in plan.test_case_sets
            ],
        },
    }
