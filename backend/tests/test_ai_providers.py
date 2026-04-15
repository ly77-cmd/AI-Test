import pytest

from httpx import AsyncClient
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
class TestAIProvidersAPI:
    async def test_list_llm_providers(self, client: AsyncClient, auth_headers: dict):
        response = await client.get("/api/v1/ai/providers", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        providers = {item["provider"] for item in data["providers"]}

        assert "dashscope" in providers
        assert "deepseek" in providers
        assert "openai-compatible" in providers

    async def test_resolve_llm_provider(self, client: AsyncClient, auth_headers: dict):
        response = await client.post(
            "/api/v1/ai/providers/resolve",
            headers=auth_headers,
            json={
                "llm_config": {
                    "provider": "openai_compatible",
                    "model": "gpt-4.1-mini",
                    "base_url": "https://example.com/v1",
                    "api_key": "secret-key",
                    "name": "团队网关",
                }
            },
        )

        assert response.status_code == 200
        data = response.json()

        assert data["provider"] == "openai-compatible"
        assert data["configured"] is True
        assert data["name"] == "团队网关"
        assert data["display_label"] == "openai-compatible / gpt-4.1-mini"

    @patch("app.api.ai.providers.llm_provider_service.generate_text", new_callable=AsyncMock)
    async def test_test_llm_provider(self, mock_generate_text, client: AsyncClient, auth_headers: dict):
        mock_generate_text.return_value = ("连接成功", "doubao / doubao-seed-2.0-pro")

        response = await client.post(
            "/api/v1/ai/providers/test",
            headers=auth_headers,
            json={
                "llm_config": {
                    "provider": "doubao",
                    "model": "doubao-seed-2.0-pro",
                    "base_url": "https://ark.cn-beijing.volces.com/api/coding/v3",
                    "api_key": "secret-key",
                }
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["model_used"] == "doubao / doubao-seed-2.0-pro"
