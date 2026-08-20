from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppSettings(BaseSettings):
    # Application
    app_name: str = "Personal Hybrid Agent"
    app_env: str = "local"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    log_level: str = "INFO"
    enable_metrics: bool = True

    # Memory
    memory_enabled: bool = True
    memory_path: str = "memory"
    memory_allowed_extensions: str = ".md,.txt"
    memory_chunk_size: int = 1000
    memory_chunk_overlap: int = 150

    # Embeddings
    embedding_model: str = "Qwen/Qwen3-Embedding-4B"
    embedding_device: str = "cuda"
    embedding_batch_size: int = 4
    embedding_dimension: int = 1024

    # PostgreSQL
    database_host: str = "localhost"
    database_port: int = 50001
    database_name: str = "postgres"
    database_user: str = "postgres"
    database_password: str = "Crytek@0807"
    database_schema: str = "custom_agent"

    # Local LLM
    llm_model: str = "Qwen/Qwen3-8B"
    llm_device: str = "cuda"
    llm_max_new_tokens: int = 512
    llm_temperature: float = 0.7

    # Web Search
    web_search_enabled: bool = True
    brave_search_api_key: str = ""
    web_search_max_results: int = 5
    web_search_max_tokens: int = 4096

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def allowed_memory_extensions(self) -> set[str]:
        return {
            extension.strip().lower()
            for extension in self.memory_allowed_extensions.split(",")
            if extension.strip()
        }

    @model_validator(mode="after")
    def validate_settings(self) -> "AppSettings":
        if self.memory_chunk_size <= 0:
            raise ValueError(
                "MEMORY_CHUNK_SIZE must be greater than 0"
            )

        if self.memory_chunk_overlap < 0:
            raise ValueError(
                "MEMORY_CHUNK_OVERLAP cannot be negative"
            )

        if self.memory_chunk_overlap >= self.memory_chunk_size:
            raise ValueError(
                "MEMORY_CHUNK_OVERLAP must be smaller than "
                "MEMORY_CHUNK_SIZE"
            )

        if self.embedding_batch_size <= 0:
            raise ValueError(
                "EMBEDDING_BATCH_SIZE must be greater than 0"
            )

        if self.database_port <= 0:
            raise ValueError(
                "DATABASE_PORT must be greater than 0"
            )

        if not self.database_schema.strip():
            raise ValueError(
                "DATABASE_SCHEMA cannot be empty"
            )
        if self.llm_max_new_tokens <= 0:
            raise ValueError(
                "LLM_MAX_NEW_TOKENS must be greater than 0"
            )

        if self.llm_temperature < 0:
            raise ValueError(
                "LLM_TEMPERATURE cannot be negative"
            )
        if self.web_search_enabled and not self.brave_search_api_key.strip():
            raise ValueError(
                "BRAVE_SEARCH_API_KEY must be provided when web search is enabled"
            )

        if self.web_search_max_results <= 0:
            raise ValueError(
                "WEB_SEARCH_MAX_RESULTS must be greater than 0"
            )

        if self.web_search_max_tokens <= 0:
            raise ValueError(
                "WEB_SEARCH_MAX_TOKENS must be greater than 0"
            )

        return self


@lru_cache
def get_settings() -> AppSettings:
    return AppSettings()