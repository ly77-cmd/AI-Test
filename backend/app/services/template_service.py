import copy
from typing import Optional

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError, NotFoundError
from app.models.template import Template
from app.schemas.schemas import TemplateCreateRequest, TemplateUpdateRequest


class TemplateService:
    @staticmethod
    def _builtin_templates() -> list[dict]:
        return [
            {
                "name": "标准测试用例模板",
                "description": "适用于功能、回归与冒烟测试的通用测试用例模板。",
                "columns_def": [
                    {
                        "id": "case_id",
                        "name": "用例编号",
                        "field_type": "text",
                        "required": False,
                        "default_value": "",
                        "width": 120,
                        "placeholder": "自动生成或手动维护",
                        "options": [],
                        "validation_rules": {"max_length": 50},
                        "order": 0,
                    },
                    {
                        "id": "title",
                        "name": "用例标题",
                        "field_type": "text",
                        "required": True,
                        "default_value": "",
                        "width": 220,
                        "placeholder": "简明描述测试目标",
                        "options": [],
                        "validation_rules": {"max_length": 200},
                        "order": 1,
                    },
                    {
                        "id": "module",
                        "name": "所属模块",
                        "field_type": "select",
                        "required": True,
                        "default_value": "",
                        "width": 160,
                        "placeholder": "选择业务模块",
                        "options": ["登录认证", "订单", "支付", "搜索", "个人中心", "其他"],
                        "validation_rules": {},
                        "order": 2,
                    },
                    {
                        "id": "preconditions",
                        "name": "前置条件",
                        "field_type": "textarea",
                        "required": False,
                        "default_value": "",
                        "width": 240,
                        "placeholder": "描述前置数据、环境与账号条件",
                        "options": [],
                        "validation_rules": {},
                        "order": 3,
                    },
                    {
                        "id": "steps",
                        "name": "执行步骤",
                        "field_type": "textarea",
                        "required": True,
                        "default_value": "",
                        "width": 320,
                        "placeholder": "按步骤描述操作过程",
                        "options": [],
                        "validation_rules": {},
                        "order": 4,
                    },
                    {
                        "id": "expected_result",
                        "name": "预期结果",
                        "field_type": "textarea",
                        "required": True,
                        "default_value": "",
                        "width": 320,
                        "placeholder": "描述系统应返回的结果",
                        "options": [],
                        "validation_rules": {},
                        "order": 5,
                    },
                    {
                        "id": "priority",
                        "name": "优先级",
                        "field_type": "select",
                        "required": True,
                        "default_value": "P2",
                        "width": 120,
                        "placeholder": "选择优先级",
                        "options": ["P0", "P1", "P2", "P3"],
                        "validation_rules": {},
                        "order": 6,
                    },
                    {
                        "id": "status",
                        "name": "状态",
                        "field_type": "select",
                        "required": False,
                        "default_value": "draft",
                        "width": 120,
                        "placeholder": "选择状态",
                        "options": ["draft", "review", "approved", "archived"],
                        "validation_rules": {},
                        "order": 7,
                    },
                ],
            },
            {
                "name": "接口测试用例模板",
                "description": "适用于接口参数校验、鉴权、异常码与返回结构验证。",
                "columns_def": [
                    {"id": "api_name", "name": "接口名称", "field_type": "text", "required": True, "default_value": "", "width": 180, "placeholder": "例如：登录接口", "options": [], "validation_rules": {}, "order": 0},
                    {"id": "method", "name": "请求方法", "field_type": "select", "required": True, "default_value": "POST", "width": 120, "placeholder": "选择方法", "options": ["GET", "POST", "PUT", "DELETE", "PATCH"], "validation_rules": {}, "order": 1},
                    {"id": "path", "name": "接口路径", "field_type": "text", "required": True, "default_value": "", "width": 220, "placeholder": "例如：/api/v1/login", "options": [], "validation_rules": {}, "order": 2},
                    {"id": "request_data", "name": "请求数据", "field_type": "textarea", "required": True, "default_value": "", "width": 260, "placeholder": "请求头、参数、Body", "options": [], "validation_rules": {}, "order": 3},
                    {"id": "expected_code", "name": "预期状态码", "field_type": "text", "required": True, "default_value": "200", "width": 120, "placeholder": "例如：200", "options": [], "validation_rules": {}, "order": 4},
                    {"id": "expected_body", "name": "预期响应", "field_type": "textarea", "required": False, "default_value": "", "width": 280, "placeholder": "关键字段、错误码、返回结构", "options": [], "validation_rules": {}, "order": 5},
                    {"id": "priority", "name": "优先级", "field_type": "select", "required": True, "default_value": "P1", "width": 120, "placeholder": "选择优先级", "options": ["P0", "P1", "P2", "P3"], "validation_rules": {}, "order": 6},
                ],
            },
            {
                "name": "缺陷跟踪模板",
                "description": "用于记录缺陷现象、复现路径、严重程度与处理进度。",
                "columns_def": [
                    {"id": "bug_id", "name": "缺陷编号", "field_type": "text", "required": True, "default_value": "", "width": 120, "placeholder": "例如：BUG-001", "options": [], "validation_rules": {}, "order": 0},
                    {"id": "bug_title", "name": "缺陷标题", "field_type": "text", "required": True, "default_value": "", "width": 220, "placeholder": "概括缺陷问题", "options": [], "validation_rules": {}, "order": 1},
                    {"id": "severity", "name": "严重程度", "field_type": "select", "required": True, "default_value": "中", "width": 120, "placeholder": "选择严重程度", "options": ["致命", "高", "中", "低", "建议"], "validation_rules": {}, "order": 2},
                    {"id": "priority", "name": "处理优先级", "field_type": "select", "required": True, "default_value": "P1", "width": 120, "placeholder": "选择优先级", "options": ["P0", "P1", "P2", "P3"], "validation_rules": {}, "order": 3},
                    {"id": "steps", "name": "复现步骤", "field_type": "textarea", "required": True, "default_value": "", "width": 280, "placeholder": "描述复现步骤", "options": [], "validation_rules": {}, "order": 4},
                    {"id": "expected_result", "name": "预期结果", "field_type": "textarea", "required": False, "default_value": "", "width": 220, "placeholder": "描述预期行为", "options": [], "validation_rules": {}, "order": 5},
                    {"id": "actual_result", "name": "实际结果", "field_type": "textarea", "required": True, "default_value": "", "width": 220, "placeholder": "描述实际现象", "options": [], "validation_rules": {}, "order": 6},
                    {"id": "owner", "name": "责任人", "field_type": "text", "required": False, "default_value": "", "width": 120, "placeholder": "开发/测试负责人", "options": [], "validation_rules": {}, "order": 7},
                ],
            },
            {
                "name": "回归测试清单模板",
                "description": "适合版本回归阶段对关键模块逐项确认。",
                "columns_def": [
                    {"id": "module", "name": "模块", "field_type": "text", "required": True, "default_value": "", "width": 180, "placeholder": "填写模块名称", "options": [], "validation_rules": {}, "order": 0},
                    {"id": "check_item", "name": "检查项", "field_type": "textarea", "required": True, "default_value": "", "width": 260, "placeholder": "回归检查点", "options": [], "validation_rules": {}, "order": 1},
                    {"id": "owner", "name": "执行人", "field_type": "text", "required": False, "default_value": "", "width": 120, "placeholder": "填写执行人", "options": [], "validation_rules": {}, "order": 2},
                    {"id": "status", "name": "结果", "field_type": "select", "required": True, "default_value": "draft", "width": 120, "placeholder": "选择结果", "options": ["draft", "passed", "failed", "blocked"], "validation_rules": {}, "order": 3},
                    {"id": "remark", "name": "备注", "field_type": "textarea", "required": False, "default_value": "", "width": 220, "placeholder": "补充风险和异常说明", "options": [], "validation_rules": {}, "order": 4},
                ],
            },
            {
                "name": "测试计划编排模板",
                "description": "可用于分解测试范围、资源安排、时间计划与交付物。",
                "columns_def": [
                    {"id": "phase", "name": "阶段", "field_type": "text", "required": True, "default_value": "", "width": 160, "placeholder": "例如：准备/执行/回归", "options": [], "validation_rules": {}, "order": 0},
                    {"id": "objective", "name": "目标", "field_type": "textarea", "required": True, "default_value": "", "width": 240, "placeholder": "描述该阶段目标", "options": [], "validation_rules": {}, "order": 1},
                    {"id": "owner", "name": "负责人", "field_type": "text", "required": False, "default_value": "", "width": 120, "placeholder": "填写负责人", "options": [], "validation_rules": {}, "order": 2},
                    {"id": "start_date", "name": "开始日期", "field_type": "date", "required": False, "default_value": "", "width": 140, "placeholder": "选择日期", "options": [], "validation_rules": {}, "order": 3},
                    {"id": "end_date", "name": "结束日期", "field_type": "date", "required": False, "default_value": "", "width": 140, "placeholder": "选择日期", "options": [], "validation_rules": {}, "order": 4},
                    {"id": "deliverable", "name": "交付物", "field_type": "textarea", "required": False, "default_value": "", "width": 220, "placeholder": "测试计划、用例、报告等", "options": [], "validation_rules": {}, "order": 5},
                ],
            },
        ]

    @staticmethod
    async def create(
        db: AsyncSession,
        data: TemplateCreateRequest,
        creator_id: Optional[int] = None,
    ) -> Template:
        template = Template(
            name=data.name,
            description=data.description or "",
            columns_def=[column.model_dump() for column in data.columns_def],
            creator_id=creator_id,
            is_builtin=False,
        )
        db.add(template)
        await db.commit()
        await db.refresh(template)
        return template

    @staticmethod
    async def get_by_id(db: AsyncSession, template_id: int) -> Optional[Template]:
        result = await db.execute(select(Template).where(Template.id == template_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def list_all(
        db: AsyncSession,
        page: int = 1,
        page_size: int = 20,
        keyword: str | None = None,
    ) -> tuple[list[Template], int]:
        query = select(Template)
        count_query = select(func.count(Template.id))

        if keyword:
            filter_cond = or_(
                Template.name.ilike(f"%{keyword}%"),
                Template.description.ilike(f"%{keyword}%"),
            )
            query = query.where(filter_cond)
            count_query = count_query.where(filter_cond)

        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        query = (
            query.offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(Template.created_at.desc())
        )
        result = await db.execute(query)
        return list(result.scalars().all()), total

    @staticmethod
    async def list_builtin(db: AsyncSession) -> list[Template]:
        result = await db.execute(
            select(Template).where(Template.is_builtin.is_(True)).order_by(Template.id)
        )
        return list(result.scalars().all())

    @staticmethod
    async def update(
        db: AsyncSession,
        template_id: int,
        data: TemplateUpdateRequest,
    ) -> Optional[Template]:
        template = await TemplateService.get_by_id(db, template_id)
        if not template:
            raise NotFoundError("Template")

        update_data = data.model_dump(exclude_unset=True)
        if "columns_def" in update_data and update_data["columns_def"] is not None:
            update_data["columns_def"] = [
                column.model_dump() for column in update_data["columns_def"]
            ]

        for key, value in update_data.items():
            setattr(template, key, value)

        await db.commit()
        await db.refresh(template)
        return template

    @staticmethod
    async def delete(db: AsyncSession, template_id: int) -> bool:
        template = await TemplateService.get_by_id(db, template_id)
        if not template:
            raise NotFoundError("Template")
        if template.is_builtin:
            raise AuthorizationError("Built-in templates cannot be deleted")

        await db.delete(template)
        await db.commit()
        return True

    @staticmethod
    async def duplicate(
        db: AsyncSession,
        template_id: int,
        creator_id: Optional[int] = None,
    ) -> Template:
        template = await TemplateService.get_by_id(db, template_id)
        if not template:
            raise NotFoundError("Template")

        duplicate = Template(
            name=f"{template.name} (副本)",
            description=template.description or "",
            columns_def=copy.deepcopy(template.columns_def),
            creator_id=creator_id,
            is_builtin=False,
        )
        db.add(duplicate)
        await db.commit()
        await db.refresh(duplicate)
        return duplicate

    @staticmethod
    async def seed_builtin_templates(db: AsyncSession):
        existing_result = await db.execute(select(Template).where(Template.is_builtin.is_(True)))
        existing_templates = list(existing_result.scalars().all())
        existing_by_name = {template.name: template for template in existing_templates}

        legacy_template = existing_by_name.get("Standard Test Case Template")
        if legacy_template:
            legacy_template.name = "标准测试用例模板"
            legacy_template.description = "适用于功能、回归与冒烟测试的通用测试用例模板。"
            existing_by_name["标准测试用例模板"] = legacy_template

        for spec in TemplateService._builtin_templates():
            current = existing_by_name.get(spec["name"])
            if current:
                current.description = spec["description"]
                current.columns_def = copy.deepcopy(spec["columns_def"])
                current.is_builtin = True
                continue

            db.add(
                Template(
                    name=spec["name"],
                    description=spec["description"],
                    columns_def=copy.deepcopy(spec["columns_def"]),
                    is_builtin=True,
                    creator_id=None,
                )
            )
        await db.commit()
