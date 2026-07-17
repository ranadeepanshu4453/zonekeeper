"""
Application configuration.

Settings are loaded from environment variables where possible, with
sane defaults so the service runs out of the box with zero config.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TIMEAPI_", env_file=".env", extra="ignore")

    app_name: str = "Self-Hosted Time API"
    app_version: str = "1.0.0"
    description: str = (
        "A self-hosted, dependency-free Time API compatible with the "
        "TimeAPI.io response format."
    )

    # CORS
    cors_allow_origins: list[str] = ["*"]

    # Behavior
    default_timezone: str = "UTC"

    # Docs
    docs_url: str = "/docs"
    redoc_url: str = "/redoc"
    openapi_url: str = "/openapi.json"


@lru_cache
def get_settings() -> Settings:
    return Settings()
