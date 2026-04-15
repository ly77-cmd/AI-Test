import json
import os
import re
from dataclasses import dataclass
from typing import Any

from app.config import settings
from app.services.llm_provider import LLMProviderError, llm_provider_service

chromadb = None


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[A-Za-z0-9_]+", text.lower()))


@dataclass
class _StoredDocument:
    id: str
    document: str
    metadata: dict[str, Any]


@dataclass
class MockLLMResponse:
    content: str


class MockEmbeddings:
    dimension = 1536

    def _vectorize(self, text: str) -> list[float]:
        base = sum(ord(char) for char in text) or 1
        return [float(((base + index * 31) % 1000) / 1000) for index in range(self.dimension)]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vectorize(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._vectorize(text)


class MockLLM:
    def _build_response(self, prompt: str) -> MockLLMResponse:
        content = (
            "TC_001 | 登录成功 | P1\n"
            "TC_002 | 登录失败提示 | P1\n"
            f"指令: {prompt}"
        )
        return MockLLMResponse(content=content)

    def invoke(self, prompt: str) -> MockLLMResponse:
        return self._build_response(prompt)

    async def ainvoke(self, prompt: str) -> MockLLMResponse:
        return self._build_response(prompt)


class LocalCollection:
    def __init__(self, store_path: str, documents: dict[str, _StoredDocument]):
        self._store_path = store_path
        self._documents = documents

    def _persist(self):
        os.makedirs(os.path.dirname(self._store_path), exist_ok=True)
        payload = {
            doc_id: {"document": item.document, "metadata": item.metadata}
            for doc_id, item in self._documents.items()
        }
        with open(self._store_path, "w", encoding="utf-8") as file:
            json.dump(payload, file, ensure_ascii=False, indent=2)

    def add(
        self,
        documents: list[str],
        metadatas: list[dict[str, Any]] | None = None,
        ids: list[str] | None = None,
        embeddings: list[list[float]] | None = None,
    ):
        del embeddings
        metadatas = metadatas or [{} for _ in documents]
        ids = ids or [str(index) for index in range(len(documents))]

        for index, document in enumerate(documents):
            document_id = ids[index]
            self._documents[document_id] = _StoredDocument(
                id=document_id,
                document=document,
                metadata=metadatas[index] if index < len(metadatas) else {},
            )

        self._persist()

    def get(
        self,
        include: list[str] | None = None,
        where: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        include = include or []
        where = where or {}

        items = []
        for item in self._documents.values():
            if all(item.metadata.get(key) == value for key, value in where.items()):
                items.append(item)

        result: dict[str, Any] = {"ids": [item.id for item in items]}
        if "documents" in include:
            result["documents"] = [item.document for item in items]
        if "metadatas" in include:
            result["metadatas"] = [item.metadata for item in items]
        return result

    def delete(self, ids: list[str]):
        for document_id in ids:
            self._documents.pop(document_id, None)
        self._persist()

    def query(
        self,
        query_texts: list[str] | None = None,
        query_embeddings: list[list[float]] | None = None,
        n_results: int = 5,
        include: list[str] | None = None,
    ) -> dict[str, Any]:
        del query_embeddings
        include = include or []
        query = query_texts[0] if query_texts else ""
        query_tokens = _tokenize(query)

        ranked: list[tuple[float, _StoredDocument]] = []
        for item in self._documents.values():
            content_tokens = _tokenize(item.document)
            overlap = len(query_tokens & content_tokens)
            score = overlap / max(len(query_tokens), 1)
            if query and query.lower() in item.document.lower():
                score += 0.5
            ranked.append((score, item))

        ranked.sort(key=lambda pair: pair[0], reverse=True)
        top_items = ranked[:n_results]

        return {
            "ids": [[item.id for _, item in top_items]],
            "documents": [[item.document for _, item in top_items]]
            if "documents" in include
            else [[]],
            "metadatas": [[item.metadata for _, item in top_items]]
            if "metadatas" in include
            else [[]],
            "distances": [[max(0.0, 1 - score) for score, _ in top_items]]
            if "distances" in include
            else [[]],
        }


class RAGService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._initialized = True
        self._store_path = os.path.join(settings.CHROMADB_PATH, "documents.json")
        self._documents: dict[str, _StoredDocument] = {}
        self._collections: dict[str, LocalCollection] = {}
        self._load()

    def _load(self):
        os.makedirs(settings.CHROMADB_PATH, exist_ok=True)
        if not os.path.exists(self._store_path):
            return

        try:
            with open(self._store_path, "r", encoding="utf-8") as file:
                payload = json.load(file)
            for document_id, item in payload.items():
                self._documents[document_id] = _StoredDocument(
                    id=document_id,
                    document=item.get("document", ""),
                    metadata=item.get("metadata", {}),
                )
        except Exception:
            self._documents = {}

    def get_or_create_collection(self, collection_name: str | None = None) -> LocalCollection:
        name = collection_name or settings.CHROMADB_COLLECTION
        if name not in self._collections:
            self._collections[name] = LocalCollection(self._store_path, self._documents)
        return self._collections[name]

    async def add_documents(
        self,
        documents: list[str],
        metadatas: list[dict[str, Any]] | None = None,
        ids: list[str] | None = None,
        collection_name: str | None = None,
    ) -> dict[str, Any]:
        self.get_or_create_collection(collection_name).add(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
        )
        return {"status": "success", "count": len(documents)}

    async def retrieve(
        self,
        query: str,
        collection_name: str | None = None,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        results = self.get_or_create_collection(collection_name).query(
            query_texts=[query],
            n_results=top_k,
            include=["documents", "metadatas", "distances"],
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        return [
            {
                "content": document,
                "metadata": metadatas[index] if index < len(metadatas) else {},
                "score": round(max(0.0, 1 - (distances[index] if index < len(distances) else 1)), 4),
            }
            for index, document in enumerate(documents)
        ]

    def _truncate(self, text: str, limit: int = 220) -> str:
        value = (text or "").strip()
        if len(value) <= limit:
            return value
        return f"{value[:limit].rstrip()}..."

    def _build_context_summary(
        self,
        context_docs: list[dict[str, Any]],
        max_docs: int = 5,
        limit: int = 180,
    ) -> str:
        snippets = [
            self._truncate(str(doc.get("content", "")), limit)
            for doc in context_docs[:max_docs]
            if doc.get("content")
        ]
        return "\n".join(f"{index + 1}. {snippet}" for index, snippet in enumerate(snippets))

    def _format_template_columns(self, template_columns: list[dict[str, Any]]) -> str:
        rows: list[str] = []
        for column in template_columns:
            name = column.get("name") or column.get("id") or "Unnamed"
            field_type = column.get("field_type", "text")
            required = "yes" if column.get("required") else "no"
            options = column.get("options") or []
            option_text = f", options={options}" if options else ""
            rows.append(f"- {name} (type={field_type}, required={required}{option_text})")
        return "\n".join(rows)

    def _fallback_notice(self, reason: str | None) -> str | None:
        if not reason:
            return None
        return f"已切换为模拟生成：{reason}"

    def _sample_value(self, name: str, field_type: str, index: int) -> Any:
        lower_name = name.lower()
        if "id" in lower_name:
            return f"TC_{index + 1:03d}"
        if "priority" in lower_name:
            return "P2"
        if "status" in lower_name:
            return "draft"
        if "module" in lower_name:
            return "核心模块"
        if "step" in lower_name:
            return f"1. 打开目标页面\n2. 执行步骤 {index + 1}\n3. 校验系统反馈"
        if "expected" in lower_name or "result" in lower_name:
            return f"系统按预期完成场景 {index + 1} 的处理。"
        if "title" in lower_name or "name" in lower_name:
            return f"{name}示例 {index + 1}"
        if "precondition" in lower_name:
            return "用户已完成登录，测试环境和基础数据已准备完成。"
        if "severity" in lower_name:
            return "中"
        if "owner" in lower_name:
            return "测试工程师"
        if field_type == "date":
            return "2026-01-01"
        if field_type == "number":
            return index + 1
        if field_type == "select":
            return "默认"
        return f"{name}示例内容 {index + 1}"

    def _normalize_generated_case(
        self,
        item: dict[str, Any],
        template_columns: list[dict[str, Any]],
        index: int,
        summary: str,
    ) -> dict[str, Any]:
        row: dict[str, Any] = {}
        for column in template_columns:
            column_name = column.get("name") or column.get("id") or f"Column {index + 1}"
            value = item.get(column_name)
            if value in (None, ""):
                value = self._sample_value(column_name, column.get("field_type", "text"), index)
            row[column_name] = value
        row.setdefault("参考摘要", summary or "暂无参考摘要")
        return row

    def _resolve_model_label(self, llm_config: dict[str, Any] | None = None) -> str:
        return llm_provider_service.resolve_model_label(llm_config)

    def _coerce_case_items(self, payload: Any) -> list[dict[str, Any]]:
        if isinstance(payload, dict):
            for key in ("test_cases", "items", "cases", "data"):
                value = payload.get(key)
                if isinstance(value, list):
                    payload = value
                    break

        if not isinstance(payload, list):
            raise LLMProviderError("模型没有返回测试用例数组")

        items: list[dict[str, Any]] = []
        for item in payload:
            if isinstance(item, dict):
                items.append(item)
        if not items:
            raise LLMProviderError("模型返回的测试用例为空")
        return items

    def _build_test_case_prompts(
        self,
        query: str,
        context_docs: list[dict[str, Any]],
        template_columns: list[dict[str, Any]],
        count: int,
    ) -> tuple[str, str]:
        system_prompt = (
            "You are a senior QA engineer. Generate executable test cases.\n"
            "Return ONLY a JSON array of objects.\n"
            "Use the exact field names from the template columns.\n"
            "Write values in Simplified Chinese unless the field is an ID or code.\n"
            "Each test case must be concise, practical, and review-ready."
        )
        user_prompt = (
            f"Task:\n{query}\n\n"
            f"Target count: {count}\n\n"
            f"Template columns:\n{self._format_template_columns(template_columns)}\n\n"
            f"Reference context:\n{self._build_context_summary(context_docs, max_docs=6, limit=220)}\n\n"
            "Output rules:\n"
            "- Return valid JSON only.\n"
            "- Keep the array length close to the target count.\n"
            "- Cover main flow, exception flow, and key boundary conditions.\n"
            "- Do not wrap JSON in markdown."
        )
        return system_prompt, user_prompt

    def _build_test_plan_prompts(
        self,
        query: str,
        context_docs: list[dict[str, Any]],
    ) -> tuple[str, str]:
        system_prompt = (
            "You are a senior QA lead.\n"
            "Write a professional Markdown test plan in Simplified Chinese.\n"
            "The output should be practical, structured, and suitable for review meetings."
        )
        user_prompt = (
            f"Task:\n{query}\n\n"
            f"Reference context:\n{self._build_context_summary(context_docs, max_docs=8, limit=260)}\n\n"
            "Please include these sections:\n"
            "- 文档说明\n"
            "- 测试目标与范围\n"
            "- 测试策略\n"
            "- 资源与分工\n"
            "- 进度安排\n"
            "- 准入准出标准\n"
            "- 风险与交付物\n"
        )
        return system_prompt, user_prompt

    def _build_document_prompts(
        self,
        template_name: str,
        template_outline: list[str],
        context_docs: list[dict[str, Any]],
        custom_prompt: str | None = None,
    ) -> tuple[str, str]:
        system_prompt = (
            "You are an experienced QA documentation specialist.\n"
            "Write a high-quality Markdown document in Simplified Chinese.\n"
            "Follow the requested outline strictly and keep the document suitable for delivery."
        )
        outline_text = "\n".join(f"- {item}" for item in template_outline)
        prompt_tail = f"\nAdditional requirements:\n{custom_prompt}\n" if custom_prompt else ""
        user_prompt = (
            f"Document type: {template_name}\n\n"
            f"Outline:\n{outline_text}\n\n"
            f"Reference context:\n{self._build_context_summary(context_docs, max_docs=8, limit=260)}\n"
            f"{prompt_tail}\n"
            "Please output a complete Markdown document with clear headings and concrete QA-oriented content."
        )
        return system_prompt, user_prompt

    def _build_chat_prompts(
        self,
        message: str,
        context_docs: list[dict[str, Any]] | None = None,
    ) -> tuple[str, str]:
        system_prompt = (
            "You are a helpful QA assistant.\n"
            "Reply in Simplified Chinese.\n"
            "If the available context is insufficient, say so clearly and provide the safest next suggestion."
        )
        context_block = self._build_context_summary(context_docs or [], max_docs=5, limit=220)
        user_prompt = f"Question:\n{message}\n\nReference context:\n{context_block or '暂无可用上下文'}"
        return system_prompt, user_prompt

    def _mock_generate_test_cases(
        self,
        query: str,
        context_docs: list[dict[str, Any]],
        template_columns: list[dict[str, Any]],
        count: int = 10,
        llm_config: dict[str, Any] | None = None,
        fallback_reason: str | None = None,
    ) -> dict[str, Any]:
        del query
        summary = "；".join(doc.get("content", "")[:80] for doc in context_docs[:3]) or "暂无上下文"
        test_cases: list[dict[str, Any]] = []
        model_label = self._resolve_model_label(llm_config)

        for index in range(count):
            row: dict[str, Any] = {}
            for column in template_columns:
                column_name = column.get("name") or column.get("id") or f"Column {index + 1}"
                row[column_name] = self._sample_value(
                    column_name, column.get("field_type", "text"), index
                )
            row.setdefault("参考摘要", summary)
            test_cases.append(row)

        return {
            "success": True,
            "test_cases": test_cases,
            "count": len(test_cases),
            "model_used": model_label,
            "raw_response": json.dumps(test_cases, ensure_ascii=False, indent=2),
            "fallback_reason": self._fallback_notice(fallback_reason),
        }

    def _mock_generate_test_plan(
        self,
        query: str,
        context_docs: list[dict[str, Any]],
        llm_config: dict[str, Any] | None = None,
        fallback_reason: str | None = None,
    ) -> dict[str, Any]:
        snippets = "\n".join(
            f"- {self._truncate(str(doc.get('content', '')), 120)}"
            for doc in context_docs[:5]
            if doc.get("content")
        )
        model_label = self._resolve_model_label(llm_config)
        content = (
            "# 测试计划\n\n"
            "## 文档说明\n"
            f"- 生成模型：{model_label}\n"
            "- 文档类型：测试计划\n\n"
            "## 概述\n"
            f"{query}\n\n"
            "## 测试范围\n"
            "- 核心业务流程\n"
            "- 异常处理与边界条件\n"
            "- 数据校验与权限控制\n\n"
            "## 测试策略\n"
            "- 冒烟测试\n"
            "- 回归测试\n"
            "- 接口与数据链路验证\n\n"
            "## 准入准出标准\n"
            "- 准入：需求冻结、环境可用、基础数据已准备\n"
            "- 准出：高优问题闭环、核心链路通过、风险已记录\n\n"
            "## 关键参考资料\n"
            f"{snippets or '- 暂无可用参考文档'}\n\n"
            "## 交付物\n"
            "- 测试用例集\n"
            "- 执行记录\n"
            "- 缺陷报告\n"
            "- 测试总结\n"
        )
        return {
            "success": True,
            "content": content,
            "type": "test_plan",
            "model_used": model_label,
            "fallback_reason": self._fallback_notice(fallback_reason),
        }

    def _mock_generate_document(
        self,
        template_name: str,
        template_outline: list[str],
        context_docs: list[dict[str, Any]],
        custom_prompt: str | None = None,
        llm_config: dict[str, Any] | None = None,
        fallback_reason: str | None = None,
    ) -> dict[str, Any]:
        model_label = self._resolve_model_label(llm_config)
        snippets = [
            self._truncate(str(doc.get("content", "")), 180)
            for doc in context_docs[: max(3, len(template_outline))]
            if doc.get("content")
        ]

        sections: list[str] = []
        for index, title in enumerate(template_outline):
            reference = snippets[index % len(snippets)] if snippets else "暂无参考资料，请结合项目实际补充。"
            sections.append(
                f"## {title}\n"
                f"{reference}\n\n"
                "建议补充：\n"
                "- 结合当前项目范围细化内容\n"
                "- 明确输入、输出与责任人\n"
                "- 标注风险、依赖与验收标准\n"
            )

        prompt_tail = f"\n## 额外要求\n{custom_prompt}\n" if custom_prompt else ""
        content = (
            f"# {template_name}\n\n"
            "## 文档信息\n"
            f"- 生成模型：{model_label}\n"
            f"- 模板名称：{template_name}\n"
            "- 文档状态：草稿\n\n"
            + "\n".join(sections)
            + prompt_tail
        )

        return {
            "success": True,
            "type": "document",
            "model_used": model_label,
            "content": content,
            "fallback_reason": self._fallback_notice(fallback_reason),
        }

    async def generate_test_cases(
        self,
        query: str,
        context_docs: list[dict[str, Any]],
        template_columns: list[dict[str, Any]],
        count: int = 10,
        llm_config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        summary = "；".join(doc.get("content", "")[:80] for doc in context_docs[:3]) or "暂无上下文"
        if llm_provider_service.should_use_remote_llm(llm_config):
            system_prompt, user_prompt = self._build_test_case_prompts(
                query=query,
                context_docs=context_docs,
                template_columns=template_columns,
                count=count,
            )
            try:
                content, model_label = await llm_provider_service.generate_text(
                    llm_config=llm_config,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=0.2,
                    max_tokens=2400,
                )
                items = self._coerce_case_items(llm_provider_service.extract_json(content))
                normalized = [
                    self._normalize_generated_case(item, template_columns, index, summary)
                    for index, item in enumerate(items[:count])
                ]
                return {
                    "success": True,
                    "test_cases": normalized,
                    "count": len(normalized),
                    "model_used": model_label,
                    "raw_response": content,
                }
            except LLMProviderError as exc:
                return self._mock_generate_test_cases(
                    query=query,
                    context_docs=context_docs,
                    template_columns=template_columns,
                    count=count,
                    llm_config=llm_config,
                    fallback_reason=str(exc),
                )

        return self._mock_generate_test_cases(
            query=query,
            context_docs=context_docs,
            template_columns=template_columns,
            count=count,
            llm_config=llm_config,
            fallback_reason="当前模型未配置 API Key 或 Base URL",
        )

    async def generate_test_plan(
        self,
        query: str,
        context_docs: list[dict[str, Any]],
        llm_config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if llm_provider_service.should_use_remote_llm(llm_config):
            system_prompt, user_prompt = self._build_test_plan_prompts(
                query=query,
                context_docs=context_docs,
            )
            try:
                content, model_label = await llm_provider_service.generate_text(
                    llm_config=llm_config,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=0.3,
                    max_tokens=2600,
                )
                return {
                    "success": True,
                    "content": content,
                    "type": "test_plan",
                    "model_used": model_label,
                }
            except LLMProviderError as exc:
                return self._mock_generate_test_plan(
                    query=query,
                    context_docs=context_docs,
                    llm_config=llm_config,
                    fallback_reason=str(exc),
                )

        return self._mock_generate_test_plan(
            query=query,
            context_docs=context_docs,
            llm_config=llm_config,
            fallback_reason="当前模型未配置 API Key 或 Base URL",
        )

    async def generate_document(
        self,
        template_name: str,
        template_outline: list[str],
        context_docs: list[dict[str, Any]],
        custom_prompt: str | None = None,
        llm_config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if llm_provider_service.should_use_remote_llm(llm_config):
            system_prompt, user_prompt = self._build_document_prompts(
                template_name=template_name,
                template_outline=template_outline,
                context_docs=context_docs,
                custom_prompt=custom_prompt,
            )
            try:
                content, model_label = await llm_provider_service.generate_text(
                    llm_config=llm_config,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=0.35,
                    max_tokens=3200,
                )
                return {
                    "success": True,
                    "type": "document",
                    "model_used": model_label,
                    "content": content,
                }
            except LLMProviderError as exc:
                return self._mock_generate_document(
                    template_name=template_name,
                    template_outline=template_outline,
                    context_docs=context_docs,
                    custom_prompt=custom_prompt,
                    llm_config=llm_config,
                    fallback_reason=str(exc),
                )

        return self._mock_generate_document(
            template_name=template_name,
            template_outline=template_outline,
            context_docs=context_docs,
            custom_prompt=custom_prompt,
            llm_config=llm_config,
            fallback_reason="当前模型未配置 API Key 或 Base URL",
        )

    async def chat(
        self,
        message: str,
        context_docs: list[dict[str, Any]] | None = None,
        llm_config: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        context_docs = context_docs or []
        sources = [doc.get("metadata", {}).get("source", "") for doc in context_docs]

        if llm_provider_service.should_use_remote_llm(llm_config):
            system_prompt, user_prompt = self._build_chat_prompts(
                message=message,
                context_docs=context_docs,
            )
            try:
                content, model_label = await llm_provider_service.generate_text(
                    llm_config=llm_config,
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    temperature=0.3,
                    max_tokens=1200,
                )
                return {
                    "success": True,
                    "answer": content,
                    "sources": sources,
                    "model_used": model_label,
                }
            except LLMProviderError as exc:
                fallback_reason = str(exc)
            else:
                fallback_reason = None
        else:
            fallback_reason = "当前模型未配置 API Key 或 Base URL"

        if context_docs:
            answer = (
                "我已在知识库中找到相关内容。"
                f"结合当前资料，问题“{message}”主要关联到："
                + "；".join(self._truncate(str(doc.get("content", "")), 100) for doc in context_docs[:3])
            )
        else:
            answer = "当前没有匹配的知识库上下文，我可以先给你通用测试建议，但建议先补充参考资料。"

        return {
            "success": True,
            "answer": answer,
            "sources": sources,
            "model_used": self._resolve_model_label(llm_config),
            "fallback_reason": self._fallback_notice(fallback_reason),
        }


rag_service = RAGService()
