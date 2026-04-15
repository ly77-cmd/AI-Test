import pytest
import json
from unittest.mock import Mock, patch, MagicMock, AsyncMock

from app.services.rag_service import RAGService, MockEmbeddings, MockLLM
from app.services.llm_provider import LLMProviderError


@pytest.mark.asyncio
class TestRAGService:

    @patch('app.services.rag_service.chromadb')
    def test_rag_service_singleton(self, mock_chroma):
        RAGService._instance = None
        RAGService._initialized = False
        service1 = RAGService()
        service2 = RAGService()
        assert service1 is service2
        RAGService._instance = None
        RAGService._initialized = False

    @patch('app.services.rag_service.chromadb')
    def test_mock_embeddings_embed_documents(self, mock_chroma):
        embeddings = MockEmbeddings()
        result = embeddings.embed_documents(["测试文本1", "测试文本2", "测试文本3"])
        assert len(result) == 3
        assert all(len(r) == 1536 for r in result)

    @patch('app.services.rag_service.chromadb')
    def test_mock_embeddings_embed_query(self, mock_chroma):
        embeddings = MockEmbeddings()
        result = embeddings.embed_query("查询文本")
        assert isinstance(result, list)
        assert len(result) == 1536

    @patch('app.services.rag_service.chromadb')
    def test_mock_embeddings_returns_floats(self, mock_chroma):
        embeddings = MockEmbeddings()
        result = embeddings.embed_documents(["test"])
        assert all(isinstance(v, float) for v in result[0])

    @patch('app.services.rag_service.chromadb')
    async def test_mock_llm_ainvoke(self, mock_chroma):
        llm = MockLLM()
        response = await llm.ainvoke("生成测试用例")
        assert hasattr(response, 'content')
        assert 'TC_001' in response.content

    @patch('app.services.rag_service.chromadb')
    def test_mock_llm_invoke_sync(self, mock_chroma):
        llm = MockLLM()
        response = llm.invoke("同步调用")
        assert hasattr(response, 'content')

    @patch('app.services.rag_service.chromadb')
    async def test_generate_test_cases_with_mock(self, mock_chroma):
        RAGService._instance = None
        RAGService._initialized = False
        service = RAGService()

        context_docs = [
            {'content': '用户登录功能需求文档...', 'metadata': {}},
            {'content': '支付流程设计说明...', 'metadata': {}},
        ]
        columns = [
            {'name': '用例ID', 'field_type': 'text', 'required': False},
            {'name': '用例名称', 'field_type': 'text', 'required': True},
            {'name': '优先级', 'field_type': 'select', 'required': True, 'options': ['P0', 'P1']},
        ]

        result = await service.generate_test_cases(
            query="生成测试用例",
            context_docs=context_docs,
            template_columns=columns,
        )

        assert result['success'] is True
        assert isinstance(result['test_cases'], list)
        assert len(result['test_cases']) > 0
        assert '用例ID' in result['test_cases'][0]
        assert 'count' in result
        RAGService._instance = None
        RAGService._initialized = False

    @patch('app.services.rag_service.chromadb')
    async def test_generate_test_plan_with_mock(self, mock_chroma):
        RAGService._instance = None
        RAGService._initialized = False
        service = RAGService()

        result = await service.generate_test_plan(
            query="生成测试计划",
            context_docs=[{'content': '项目需求...'}],
        )

        assert result['success'] is True
        assert len(result['content']) > 0
        assert result['type'] == 'test_plan'
        RAGService._instance = None
        RAGService._initialized = False

    @patch('app.services.rag_service.chromadb')
    async def test_chat_with_context(self, mock_chroma):
        RAGService._instance = None
        RAGService._initialized = False
        service = RAGService()

        context_docs = [
            {'content': '参考文档内容...', 'metadata': {'source': 'doc.pdf'}},
        ]
        result = await service.chat(
            message="这是什么项目？",
            context_docs=context_docs,
        )

        assert result['success'] is True
        assert 'answer' in result
        assert len(result['sources']) > 0
        RAGService._instance = None
        RAGService._initialized = False

    @patch('app.services.rag_service.chromadb')
    async def test_chat_without_context(self, mock_chroma):
        RAGService._instance = None
        RAGService._initialized = False
        service = RAGService()

        result = await service.chat(message="你好")

        assert result['success'] is True
        assert 'answer' in result
        RAGService._instance = None
        RAGService._initialized = False

    @patch('app.services.rag_service.chromadb')
    async def test_generate_test_cases_count_parameter(self, mock_chroma):
        RAGService._instance = None
        RAGService._initialized = False
        service = RAGService()

        columns = [{'name': '用例ID', 'field_type': 'text', 'required': False}]
        result = await service.generate_test_cases(
            query="生成3个用例",
            context_docs=[{'content': '测试文档'}],
            template_columns=columns,
            count=3,
        )

        assert result['success'] is True
        RAGService._instance = None
        RAGService._initialized = False

    @patch('app.services.rag_service.chromadb')
    async def test_generate_test_cases_with_empty_context(self, mock_chroma):
        RAGService._instance = None
        RAGService._initialized = False
        service = RAGService()

        columns = [{'name': '用例ID', 'field_type': 'text', 'required': False}]
        result = await service.generate_test_cases(
            query="生成用例",
            context_docs=[],
            template_columns=columns,
        )

        assert result['success'] is True
        RAGService._instance = None
        RAGService._initialized = False

    @patch('app.services.rag_service.chromadb')
    @patch('app.services.rag_service.llm_provider_service')
    async def test_generate_test_cases_with_remote_provider(
        self, mock_provider_service, mock_chroma
    ):
        RAGService._instance = None
        RAGService._initialized = False
        service = RAGService()

        mock_provider_service.should_use_remote_llm.return_value = True
        mock_provider_service.generate_text = AsyncMock(return_value=(
            json.dumps(
                [
                    {
                        "用例ID": "TC_900",
                        "用例名称": "远程生成的登录成功用例",
                        "优先级": "P1",
                    }
                ],
                ensure_ascii=False,
            ),
            "deepseek / deepseek-chat",
        ))
        mock_provider_service.extract_json.side_effect = lambda value: json.loads(value)

        result = await service.generate_test_cases(
            query="生成测试用例",
            context_docs=[{"content": "登录需求说明"}],
            template_columns=[
                {"name": "用例ID", "field_type": "text"},
                {"name": "用例名称", "field_type": "text"},
                {"name": "优先级", "field_type": "select"},
            ],
            llm_config={"provider": "deepseek", "model": "deepseek-chat", "api_key": "key"},
        )

        assert result["success"] is True
        assert result["model_used"] == "deepseek / deepseek-chat"
        assert result["test_cases"][0]["用例ID"] == "TC_900"
        RAGService._instance = None
        RAGService._initialized = False

    @patch('app.services.rag_service.chromadb')
    @patch('app.services.rag_service.llm_provider_service')
    async def test_generate_test_plan_falls_back_when_provider_fails(
        self, mock_provider_service, mock_chroma
    ):
        RAGService._instance = None
        RAGService._initialized = False
        service = RAGService()

        mock_provider_service.should_use_remote_llm.return_value = True
        mock_provider_service.generate_text = AsyncMock(
            side_effect=LLMProviderError("temporary failure")
        )

        result = await service.generate_test_plan(
            query="生成测试计划",
            context_docs=[{"content": "支付需求说明"}],
            llm_config={"provider": "deepseek", "model": "deepseek-chat", "api_key": "key"},
        )

        assert result["success"] is True
        assert result["type"] == "test_plan"
        assert "fallback_reason" in result
        RAGService._instance = None
        RAGService._initialized = False
