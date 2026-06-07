from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Recommendation Engine"
    environment: str = "development"
    api_prefix: str = "/api/v1"
    secret_key: str = Field(default="change-me-in-production", min_length=16)
    access_token_minutes: int = 30
    database_url: str = "postgresql+asyncpg://postgres:password@db:5432/recommendation_db"
    redis_url: str = "redis://redis:6379/0"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:8000"]
    rate_limit_per_minute: int = 120
    embedding_dimensions: int = 64


@lru_cache
def get_settings() -> Settings:
    return Settings()
