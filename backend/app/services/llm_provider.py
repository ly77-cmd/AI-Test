from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

import httpx

from app.config import settings


class LLMProviderError(Exception):
    pass


@dataclass
class ResolvedLLMConfig:
    provider: str
    model: str
    base_url: str
    api_key: str
    name: str = ""
    notes: str = ""

    @property
    def label(self) -> str:
        return f"{self.provider} / {self.model}"

    @property
    def is_configured(self) -> bool:
        return bool(self.model and self.base_url and self.api_key)


class LLMProviderService:
    _DEFAULT_BASE_URLS = {
        "dashscope": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "deepseek": "https://api.deepseek.com",
        "zhipuai": "https://open.bigmodel.cn/api/paas/v4",
        "moonshot": "https://api.moonshot.cn/v1",
        "doubao": settings.DOUBAO_BASE_URL,
        "openai": settings.OPENAI_BASE_URL,
        "openai-compatible": settings.OPENAI_COMPATIBLE_BASE_URL or settings.OPENAI_BASE_URL,
    }

    _PROVIDER_ALIASES = {
        "zhipu": "zhipuai",
        "glm": "zhipuai",
        "kimi": "moonshot",
        "moonshotai": "moonshot",
        "volcengine": "doubao",
        "ark": "doubao",
        "openai_compatible": "openai-compatible",
    }

    _PROVIDER_METADATA = {
        "dashscope": {
            "label": "通义千问 / DashScope",
            "description": "适合中文测试计划、测试报告、批量用例和长文档生成。",
        },
        "deepseek": {
            "label": "DeepSeek",
            "description": "适合边界分析、用例草拟、风险推演和测试问答。",
        },
        "zhipuai": {
            "label": "智谱 AI",
            "description": "适合中文测试分析、总结文档和结构化输出。",
        },
        "moonshot": {
            "label": "Kimi / Moonshot",
            "description": "适合长上下文资料整理、复杂文档合成和需求归纳。",
        },
        "doubao": {
            "label": "豆包 / 火山方舟",
            "description": "适合知识问答、说明文档和团队统一网关接入。",
        },
        "openai": {
            "label": "OpenAI",
            "description": "适合使用官方 OpenAI 接口的团队环境。",
        },
        "openai-compatible": {
            "label": "OpenAI 兼容接口",
            "description": "适合私有网关、代理服务和团队统一模型平台。",
        },
    }

    def _normalize_provider(self, provider: str | None) -> str:
        candidate = (provider or settings.LLM_PROVIDER or "dashscope").strip().lower()
        return self._PROVIDER_ALIASES.get(candidate, candidate)

    def _get_provider_defaults(self, provider: str) -> dict[str, str]:
        if provider == "dashscope":
            return {
                "model": settings.DASHSCOPE_MODEL,
                "api_key": settings.DASHSCOPE_API_KEY,
                "base_url": self._DEFAULT_BASE_URLS[provider],
            }
        if provider == "deepseek":
            return {
                "model": settings.DEEPSEEK_MODEL,
                "api_key": settings.DEEPSEEK_API_KEY,
                "base_url": self._DEFAULT_BASE_URLS[provider],
            }
        if provider == "zhipuai":
            return {
                "model": settings.ZHIPU_MODEL,
                "api_key": settings.ZHIPUAI_API_KEY,
                "base_url": self._DEFAULT_BASE_URLS[provider],
            }
        if provider == "moonshot":
            return {
                "model": settings.MOONSHOT_MODEL,
                "api_key": settings.MOONSHOT_API_KEY,
                "base_url": self._DEFAULT_BASE_URLS[provider],
            }
        if provider == "doubao":
            return {
                "model": settings.DOUBAO_MODEL,
                "api_key": settings.DOUBAO_API_KEY,
                "base_url": self._DEFAULT_BASE_URLS[provider],
            }
        if provider == "openai":
            return {
                "model": settings.OPENAI_MODEL,
                "api_key": settings.OPENAI_API_KEY,
                "base_url": settings.OPENAI_BASE_URL,
            }
        if provider == "openai-compatible":
            return {
                "model": settings.OPENAI_COMPATIBLE_MODEL,
                "api_key": settings.OPENAI_COMPATIBLE_API_KEY or settings.OPENAI_API_KEY,
                "base_url": settings.OPENAI_COMPATIBLE_BASE_URL or settings.OPENAI_BASE_URL,
            }
        return {
            "model": "",
            "api_key": "",
            "base_url": self._DEFAULT_BASE_URLS.get(provider, ""),
        }

    def resolve_config(self, llm_config: dict[str, Any] | None = None) -> ResolvedLLMConfig:
        config = llm_config or {}
        provider = self._normalize_provider(config.get("provider"))
        defaults = self._get_provider_defaults(provider)

        base_url = (config.get("base_url") or config.get("baseUrl") or defaults["base_url"] or "").strip()
        model = (config.get("model") or defaults["model"] or "").strip()
        api_key = (config.get("api_key") or config.get("apiKey") or defaults["api_key"] or "").strip()
        name = (config.get("name") or model or provider).strip()
        notes = (config.get("notes") or "").strip()

        return ResolvedLLMConfig(
            provider=provider,
            model=model,
            base_url=base_url,
            api_key=api_key,
            name=name,
            notes=notes,
        )

    def resolve_model_label(self, llm_config: dict[str, Any] | None = None) -> str:
        resolved = self.resolve_config(llm_config)
        if resolved.is_configured:
            return resolved.label
        if resolved.model:
            return f"{resolved.provider} / {resolved.model}（未配置密钥，已降级模拟生成）"
        return "系统默认模型（未配置，已降级模拟生成）"

    def describe_config(self, llm_config: dict[str, Any] | None = None) -> dict[str, Any]:
        resolved = self.resolve_config(llm_config)
        metadata = self._PROVIDER_METADATA.get(
            resolved.provider,
            {"label": resolved.provider or "自定义模型", "description": "自定义模型配置。"},
        )

        return {
            "provider": resolved.provider,
            "name": resolved.name,
            "model": resolved.model,
            "base_url": resolved.base_url,
            "configured": resolved.is_configured,
            "api_key_configured": bool(resolved.api_key),
            "label": resolved.label if resolved.model else resolved.provider,
            "display_label": self.resolve_model_label(llm_config),
            "provider_label": metadata["label"],
            "description": metadata["description"],
            "notes": resolved.notes,
            "is_default": not bool(llm_config),
        }

    def get_provider_catalog(self) -> list[dict[str, Any]]:
        catalog: list[dict[str, Any]] = []
        for provider, metadata in self._PROVIDER_METADATA.items():
            defaults = self._get_provider_defaults(provider)
            resolved = self.resolve_config({"provider": provider})
            catalog.append(
                {
                    "provider": provider,
                    "label": metadata["label"],
                    "description": metadata["description"],
                    "default_model": defaults["model"],
                    "default_base_url": defaults["base_url"],
                    "configured": resolved.is_configured,
                    "api_key_configured": bool(resolved.api_key),
                    "current_model": resolved.model,
                    "current_base_url": resolved.base_url,
                }
            )

        return catalog

    def should_use_remote_llm(self, llm_config: dict[str, Any] | None = None) -> bool:
        return self.resolve_config(llm_config).is_configured

    def _build_endpoint(self, base_url: str) -> str:
        normalized = base_url.rstrip("/")
        if normalized.endswith("/chat/completions"):
            return normalized
        return f"{normalized}/chat/completions"

    def _extract_content(self, payload: dict[str, Any]) -> str:
        choices = payload.get("choices") or []
        if not choices:
            raise LLMProviderError("模型响应中缺少 choices 字段")

        message = choices[0].get("message") or {}
        content = message.get("content", "")

        if isinstance(content, str):
            return content.strip()

        if isinstance(content, list):
            text_parts: list[str] = []
            for item in content:
                if isinstance(item, dict) and item.get("type") == "text":
                    text_parts.append(str(item.get("text", "")))
            return "\n".join(part for part in text_parts if part).strip()

        return str(content).strip()

    async def generate_text(
        self,
        *,
        llm_config: dict[str, Any] | None,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> tuple[str, str]:
        resolved = self.resolve_config(llm_config)
        if not resolved.is_configured:
            raise LLMProviderError("当前模型未配置 API Key 或 Base URL")

        payload: dict[str, Any] = {
            "model": resolved.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
        }
        if max_tokens:
            payload["max_tokens"] = max_tokens

        endpoint = self._build_endpoint(resolved.base_url)
        timeout = httpx.Timeout(settings.LLM_REQUEST_TIMEOUT_SECONDS)

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.post(
                    endpoint,
                    headers={
                        "Authorization": f"Bearer {resolved.api_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            body = exc.response.text[:500]
            raise LLMProviderError(
                f"模型调用失败（{resolved.label}，HTTP {exc.response.status_code}）：{body}"
            ) from exc
        except httpx.HTTPError as exc:
            raise LLMProviderError(f"模型调用失败（{resolved.label}）：{exc}") from exc

        try:
            data = response.json()
        except ValueError as exc:
            raise LLMProviderError(f"模型返回了无法解析的响应：{response.text[:500]}") from exc

        content = self._extract_content(data)
        if not content:
            raise LLMProviderError(f"模型返回内容为空：{resolved.label}")
        return content, resolved.label

    def extract_json(self, text: str) -> Any:
        candidate = text.strip()
        if not candidate:
            raise LLMProviderError("模型返回内容为空，无法解析 JSON")

        fenced_match = re.search(r"```(?:json)?\s*(.*?)```", candidate, re.S | re.I)
        if fenced_match:
            candidate = fenced_match.group(1).strip()

        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

        object_match = re.search(r"(\{.*\}|\[.*\])", candidate, re.S)
        if object_match:
            return json.loads(object_match.group(1))

        raise LLMProviderError("模型没有返回可解析的 JSON 结果")


llm_provider_service = LLMProviderService()
