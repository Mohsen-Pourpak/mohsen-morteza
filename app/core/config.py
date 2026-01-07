# app/core/config.py
from pydantic import BaseSettings, Field
from typing import List

class Settings(BaseSettings):
    POSTGRES_DSN: str = Field(..., description="postgresql+asyncpg://user:pass@host:5432/db")
    REDIS_URL: str = Field(..., description="redis://localhost:6379/0")

    TENANT_CACHE_TTL_SECONDS: int = 300  # 5 minutes
    TENANT_CACHE_SWR_SECONDS: int = 3600  # stale-while-revalidate semantics for CDN
    ENABLE_HTTP_CACHE: bool = True

    # Security
    ALLOWED_HOST_SUFFIXES: List[str] = []  # e.g. [".example.com"]

    # Service
    SERVICE_NAME: str = "tenant-resolver"
    ENV: str = "prod"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = ".env"

settings = Settings()
