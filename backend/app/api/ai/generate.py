from typing import Optional, List
from pydantic import BaseModel, Field

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.auth import get_current_active_user
from app.models.user import User
from app.database import get_db
from app.services.rag_service import rag_service
from app.services.template_service import TemplateService


class GenerateTestCasesRequest(BaseModel):
    document_ids: List[str] = Field(..., min_length=1)
    template_id: int = Field(..., ge=1)
    custom_prompt: Optional[str] = Field(None, max_length=1000)
    count: Optional[int] = Field(10, ge=1, le=50)
    llm_config: Optional[dict] = None


class GenerateTestPlanRequest(BaseModel):
    document_ids: List[str] = Field(..., min_length=1)
    custom_prompt: Optional[str] = Field(None, max_length=1000)
    llm_config: Optional[dict] = None


class GenerateDocumentRequest(BaseModel):
    document_ids: List[str] = Field(..., min_length=1)
    template_name: str = Field(..., min_length=1, max_length=100)
    template_outline: List[str] = Field(..., min_length=1, max_length=20)
    custom_prompt: Optional[str] = Field(None, max_length=2000)
    llm_config: Optional[dict] = None


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    document_ids: Optional[List[str]] = None
    llm_config: Optional[dict] = None


router = APIRouter()


@router.post("/generate/test-cases")
async def generate_test_cases(
    request: GenerateTestCasesRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    all_context = []
    for doc_id in request.document_ids:
        results = await rag_service.retrieve(query=f"document content {doc_id}", top_k=20)
        all_context.extend(results)

    if not all_context:
        raise HTTPException(
            status_code=400,
            detail="未找到相关文档，请先上传知识库资料。"
        )

    template = await TemplateService.get_by_id(db, request.template_id)
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在")

    template_columns = template.columns_def or []
    custom_instruction = f"\n\n补充要求：{request.custom_prompt}" if request.custom_prompt else ""

    result = await rag_service.generate_test_cases(
        query=f"生成测试用例，数量约 {request.count} 条{custom_instruction}",
        context_docs=all_context[:10],
        template_columns=[col.model_dump() for col in template_columns],
        count=request.count or 10,
        llm_config=request.llm_config,
    )

    return result


@router.post("/generate/test-plan")
async def generate_test_plan(
    request: GenerateTestPlanRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    all_context = []
    for doc_id in request.document_ids:
        results = await rag_service.retrieve(query=f"project requirements and objectives {doc_id}", top_k=15)
        all_context.extend(results)

    if not all_context:
        raise HTTPException(
            status_code=400,
            detail="未找到相关文档，请先上传知识库资料。"
        )

    custom_instruction = f"\n\n补充要求：{request.custom_prompt}" if request.custom_prompt else ""

    result = await rag_service.generate_test_plan(
        query=f"生成一份完整测试计划{custom_instruction}",
        context_docs=all_context[:10],
        llm_config=request.llm_config,
    )

    return result


@router.post("/generate/document")
async def generate_document(
    request: GenerateDocumentRequest,
    current_user: User = Depends(get_current_active_user),
):
    del current_user

    all_context = []
    for doc_id in request.document_ids:
        results = await rag_service.retrieve(query=f"document content {doc_id}", top_k=20)
        all_context.extend(results)

    if not all_context:
        raise HTTPException(
            status_code=400,
            detail="未找到相关文档，请先上传知识库资料。"
        )

    result = await rag_service.generate_document(
        template_name=request.template_name,
        template_outline=request.template_outline,
        context_docs=all_context[:10],
        custom_prompt=request.custom_prompt,
        llm_config=request.llm_config,
    )
    return result


@router.post("/chat")
async def chat_with_ai(
    request: ChatRequest,
    current_user: User = Depends(get_current_active_user),
):
    context_docs = None
    if request.document_ids:
        context_docs = []
        for doc_id in request.document_ids:
            results = await rag_service.retrieve(query=request.message, top_k=5)
            context_docs.extend(results)

    result = await rag_service.chat(
        message=request.message,
        context_docs=context_docs,
        llm_config=request.llm_config,
    )
    return result
