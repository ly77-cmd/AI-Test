from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "TestPlatform API"
    APP_ENV: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = "sqlite+aiosqlite:///./app.db"
    REDIS_URL: str = "redis://localhost:6379/0"

    SECRET_KEY: str = "dev-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    CHROMADB_PATH: str = "./vector-db"
    CHROMADB_COLLECTION: str = "test_docs"

    LLM_PROVIDER: str = "dashscope"
    DASHSCOPE_API_KEY: str = ""
    DASHSCOPE_MODEL: str = "qwen-max"
    DASHSCOPE_EMBEDDING_MODEL: str = "text-embedding-v3"

    ZHIPUAI_API_KEY: str = ""
    ZHIPU_MODEL: str = "glm-4"
    ZHIPU_EMBEDDING: str = "embedding-2"

    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_MODEL: str = "deepseek-chat"

    MOONSHOT_API_KEY: str = ""
    MOONSHOT_MODEL: str = "moonshot-v1-128k"

    DOUBAO_API_KEY: str = ""
    DOUBAO_MODEL: str = "doubao-seed-2.0-pro"
    DOUBAO_BASE_URL: str = "https://ark.cn-beijing.volces.com/api/coding/v3"

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4.1-mini"
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    OPENAI_COMPATIBLE_API_KEY: str = ""
    OPENAI_COMPATIBLE_MODEL: str = "gpt-4.1-mini"
    OPENAI_COMPATIBLE_BASE_URL: str = ""

    LLM_REQUEST_TIMEOUT_SECONDS: int = 90

    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
