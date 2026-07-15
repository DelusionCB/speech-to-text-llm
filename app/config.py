from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

SupportedLanguage = Literal["en", "sv", "fi"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    ollama_base_url: str = "http://localhost:11434"
    formatter_model: str = "qwen2.5:7b-instruct"
    formatter_temperature: float = 0.1
    formatter_max_input_chars: int = 5000
    formatter_min_length_ratio: float = 0.85
    formatter_max_length_ratio: float = 1.15
    formatter_request_timeout_seconds: float = 120.0
    app_host: str = "0.0.0.0"
    app_port: int = 8000


@lru_cache
def get_settings() -> Settings:
    return Settings()
