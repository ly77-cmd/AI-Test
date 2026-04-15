from app.services.llm_provider import LLMProviderError, llm_provider_service


class TestLLMProviderService:
    def test_resolve_config_with_custom_input(self):
        config = llm_provider_service.resolve_config(
            {
                "provider": "openai-compatible",
                "model": "gpt-4.1-mini",
                "base_url": "https://example.com/v1",
                "api_key": "secret-key",
            }
        )

        assert config.provider == "openai-compatible"
        assert config.model == "gpt-4.1-mini"
        assert config.base_url == "https://example.com/v1"
        assert config.api_key == "secret-key"
        assert config.is_configured is True

    def test_resolve_model_label_for_unconfigured_model(self):
        label = llm_provider_service.resolve_model_label(
            {"provider": "deepseek", "model": "deepseek-chat"}
        )

        assert "deepseek" in label
        assert "降级模拟生成" in label

    def test_extract_json_from_markdown_code_block(self):
        payload = llm_provider_service.extract_json(
            """```json
            [{"用例ID":"TC_001","标题":"登录成功"}]
            ```"""
        )

        assert isinstance(payload, list)
        assert payload[0]["用例ID"] == "TC_001"

    def test_extract_json_raises_for_invalid_text(self):
        try:
            llm_provider_service.extract_json("not a json payload")
        except LLMProviderError:
            assert True
            return

        assert False, "Expected LLMProviderError for invalid JSON text"

    def test_get_provider_catalog_includes_builtin_providers(self):
        catalog = llm_provider_service.get_provider_catalog()
        providers = {item["provider"] for item in catalog}

        assert "dashscope" in providers
        assert "deepseek" in providers
        assert "openai-compatible" in providers

    def test_describe_config_returns_normalized_metadata(self):
        summary = llm_provider_service.describe_config(
            {
                "provider": "kimi",
                "model": "moonshot-v1-128k",
                "base_url": "https://api.moonshot.cn/v1",
                "api_key": "secret-key",
            }
        )

        assert summary["provider"] == "moonshot"
        assert summary["configured"] is True
        assert summary["provider_label"] == "Kimi / Moonshot"
        assert summary["display_label"] == "moonshot / moonshot-v1-128k"

    def test_doubao_defaults_match_seed_coding_plan(self):
        config = llm_provider_service.resolve_config({"provider": "doubao"})

        assert config.provider == "doubao"
        assert config.model == "doubao-seed-2.0-pro"
        assert config.base_url == "https://ark.cn-beijing.volces.com/api/coding/v3"
