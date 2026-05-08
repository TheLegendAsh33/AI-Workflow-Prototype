from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Workflow Assistant"
    app_version: str = "0.1.0"
    environment: Literal["local", "development", "staging", "production"] = "development"
    debug: bool = False
    log_level: str = "INFO"

    llm_provider: Literal["openai"] = "openai"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-5.4-mini"
    openai_base_url: str = "https://api.openai.com/v1"

    request_timeout_seconds: float = 45.0
    max_retries: int = 3
    retry_min_seconds: int = 1
    retry_max_seconds: int = 8
    default_max_output_tokens: int = 900
    reasoning_effort: Literal["none", "minimal", "low", "medium", "high", "xhigh"] = "low"
    prompt_optimization_rounds: int = 2

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def is_llm_configured(self) -> bool:
        return self.openai_api_key is not None and bool(self.openai_api_key.get_secret_value().strip())


@lru_cache
def get_settings() -> Settings:
    return Settings()
