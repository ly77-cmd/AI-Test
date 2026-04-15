from typing import Any

import time

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.api.auth import get_current_active_user
from app.config import settings
from app.models.user import User
from app.services.llm_provider import LLMProviderError, llm_provider_service


class ResolveProviderRequest(BaseModel):
    llm_config: dict[str, Any] | None = None


router = APIRouter()


@router.get("/providers")
async def list_llm_providers(
    current_user: User = Depends(get_current_active_user),
):
    del current_user
    return {
        "default_provider": settings.LLM_PROVIDER,
        "providers": llm_provider_service.get_provider_catalog(),
    }


@router.post("/providers/resolve")
async def resolve_llm_provider(
    request: ResolveProviderRequest,
    current_user: User = Depends(get_current_active_user),
):
    del current_user
    return llm_provider_service.describe_config(request.llm_config)


@router.post("/providers/test")
async def test_llm_provider(
    request: ResolveProviderRequest,
    current_user: User = Depends(get_current_active_user),
):
    del current_user

    resolved = llm_provider_service.describe_config(request.llm_config)
    if not resolved["configured"]:
        raise HTTPException(status_code=400, detail="请先填写模型名称、Base URL 和 API Key。")

    started_at = time.perf_counter()
    try:
        content, model_label = await llm_provider_service.generate_text(
            llm_config=request.llm_config,
            system_prompt="你是模型连通性测试助手。请只返回“连接成功”四个字。",
            user_prompt="请输出：连接成功",
            temperature=0,
            max_tokens=16,
        )
    except LLMProviderError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    elapsed_ms = round((time.perf_counter() - started_at) * 1000, 2)
    return {
        "success": True,
        "message": "模型连接测试成功。",
        "model_used": model_label,
        "response_preview": content[:80],
        "elapsed_ms": elapsed_ms,
    }
