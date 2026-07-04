"""
Core application configuration -- single source of truth for all env-driven settings.
Uses pydantic-settings for validation + .env file support.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- App ---
    APP_ENV: Literal["development", "staging", "production"] = "development"
    APP_DEBUG: bool = True
    APP_SECRET_KEY: str = ""

    # --- Database ---
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/app"
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 40

    # --- Redis ---
    REDIS_URL: str = "redis://localhost:6379/0"

    # --- AI Providers ---
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # --- Embeddings ---
    EMBEDDINGS_PROVIDER: str = "openai"
    EMBEDDINGS_MODEL: str = "text-embedding-3-small"
    EMBEDDINGS_DIMENSIONS: int = 1536

    # --- Default AI Model ---
    AI_DEFAULT_MODEL: str = "gpt-4o"
    AI_DEFAULT_PROVIDER: str = "openai"

    # --- Celery ---
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # --- Deployment ---
    APP_DOMAIN: str = "app.spidmax.win"
    APP_PORT: int = 8000

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def database_url_sync(self) -> str:
        """Sync version of DATABASE_URL (for Alembic, Celery)."""
        return self.DATABASE_URL.replace("+asyncpg", "")

    @property
    def db_pool_kwargs(self) -> dict:
        return {
            "pool_size": self.DATABASE_POOL_SIZE,
            "max_overflow": self.DATABASE_MAX_OVERFLOW,
        }


@lru_cache()
def get_settings() -> Settings:
    return Settings()
