from datetime import datetime, date
from typing import Optional, Any, Literal
from pydantic import BaseModel, EmailStr, Field, field_validator


class UserRegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6, max_length=128)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=100)

    @field_validator('password')
    @classmethod
    def validate_password_strength(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError('Password must be at least 6 characters')
        has_upper = any(c.isupper() for c in v)
        has_lower = any(c.islower() for c in v)
        has_digit = any(c.isdigit() for c in v)
        if not (has_upper and has_lower and has_digit):
            raise ValueError(
                'Password must contain at least one uppercase letter, '
                'one lowercase letter, and one digit'
            )
        return v


class UserLoginRequest(BaseModel):
    username: str
    password: str


class UserUpdateRequest(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = Field(None, max_length=100)


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    full_name: Optional[str]
    role: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class TokenData(BaseModel):
    user_id: Optional[int] = None
    username: Optional[str] = None


class MessageResponse(BaseModel):
    message: str


class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None


class UserFullResponse(UserBase):
    id: int
    role: str
    is_active: bool
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class ColumnDef(BaseModel):
    id: str
    name: str
    field_type: Literal["text", "textarea", "select", "date", "number", "rich_text"]
    required: bool = False
    default_value: Any = None
    width: int = 150
    placeholder: str = ""
    options: list[str] = []
    validation_rules: dict[str, Any] = {}
    order: int = 0


class TemplateCreateRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str = ""
    columns_def: list[ColumnDef] = Field(..., min_length=1)


class TemplateUpdateRequest(BaseModel):
    name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    columns_def: Optional[list[ColumnDef]] = None


class TemplateResponse(BaseModel):
    id: int
    name: str
    description: str
    columns_def: list[ColumnDef]
    is_builtin: bool
    creator_id: Optional[int]
    created_at: datetime
    updated_at: Optional[datetime]

    model_config = {"from_attributes": True}


class TemplateListItem(BaseModel):
    id: int
    name: str
    description: str
    column_count: int
    is_builtin: bool
    creator_name: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class TestCaseStep(BaseModel):
    step_number: int
    action: str
    expected: Optional[str] = None


class TestCaseBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=300)
    description: Optional[str] = None
    preconditions: Optional[str] = None
    steps: list[TestCaseStep] = []
    expected_result: Optional[str] = None
    priority: str = "P2"
    tags: Optional[str] = None
    template_id: Optional[int] = None


class TestCaseCreate(TestCaseBase):
    pass


class TestCaseUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=300)
    description: Optional[str] = None
    preconditions: Optional[str] = None
    steps: Optional[list[TestCaseStep]] = None
    expected_result: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    tags: Optional[str] = None
    template_id: Optional[int] = None


class TestCaseResponse(TestCaseBase):
    id: int
    status: str
    creator_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TestPlanBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=300)
    description: Optional[str] = None
    status: str = "draft"
    testcase_ids: list[int] = []
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    plan_info: dict = Field(default_factory=dict)


class TestPlanCreate(TestPlanBase):
    pass


class TestPlanUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=300)
    description: Optional[str] = None
    status: Optional[str] = None
    testcase_ids: Optional[list[int]] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    plan_info: Optional[dict] = None


class PlanTestCaseAssign(BaseModel):
    testcase_set_ids: list[int]


class PlanProgressResponse(BaseModel):
    plan_id: int
    plan_name: str
    total_sets: int
    total_cases: int
    executed_cases: int
    passed_cases: int
    failed_cases: int
    blocked_cases: int
    not_run_cases: int
    execution_rate: float
    pass_rate: float


class TestPlanResponse(TestPlanBase):
    id: int
    creator_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    total_pages: int


class TestCaseSetCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    template_id: int
    data_rows: list[list[Any]] = Field(default_factory=list)


class TestCaseSetUpdate(BaseModel):
    name: Optional[str] = Field(None, max_length=200)


class TestCaseSetDataUpdate(BaseModel):
    data_rows: list[list[Any]]
    comment: Optional[str] = None


class TestCaseSetResponse(BaseModel):
    id: int
    name: str
    template_id: int
    data_rows: list[list[Any]]
    version: int
    creator_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TestCaseSetListItem(BaseModel):
    id: int
    name: str
    template_id: int
    template_name: Optional[str] = None
    row_count: int
    version: int
    creator_name: Optional[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TestCaseSetVersionResponse(BaseModel):
    id: int
    set_id: int
    version: int
    data_rows: list[list[Any]]
    comment: Optional[str]
    created_by: int
    created_at: datetime

    model_config = {"from_attributes": True}
