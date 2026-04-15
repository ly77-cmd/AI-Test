import enum
from datetime import datetime, date
from sqlalchemy import String, Text, DateTime, Date, Enum, Integer, ForeignKey, JSON, Table, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PlanStatus(str, enum.Enum):
    DRAFT = "draft"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


plan_test_cases = Table(
    "plan_test_cases",
    Base.metadata,
    Column("plan_id", Integer, ForeignKey("test_plans.id"), primary_key=True),
    Column("testcase_set_id", Integer, ForeignKey("test_case_sets.id"), primary_key=True),
    Column("order_index", Integer, default=0),
)


class TestPlan(Base):
    __tablename__ = "test_plans"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    plan_info: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[PlanStatus] = mapped_column(Enum(PlanStatus), default=PlanStatus.DRAFT)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)
    creator_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow
    )

    creator = relationship("User", back_populates="plans")
    test_case_sets = relationship("TestCaseSet", secondary=plan_test_cases, backref="plans")
