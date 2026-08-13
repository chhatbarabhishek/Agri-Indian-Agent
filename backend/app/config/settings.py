"""
Application configuration loaded from environment variables.
Never hard-code secrets — use .env (development) or IBM Secrets Manager (production).
"""
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # ── Application ──────────────────────────────────────────
    APP_ENV: Literal["development", "production", "demo"] = "development"
    APP_NAME: str = "Cotton Groundnut Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # ── Security ─────────────────────────────────────────────
    SECRET_KEY: str = "changeme-dev-only-not-for-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ALGORITHM: str = "HS256"

    # ── Database ─────────────────────────────────────────────
    # Default: SQLite for zero-install local dev
    # For production set: postgresql+asyncpg://user:pass@host/db
    DATABASE_URL: str = "sqlite+aiosqlite:///./agriplatform.db"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    @property
    def is_sqlite(self) -> bool:
        return self.DATABASE_URL.startswith("sqlite")

    # ── Redis ────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── LLM Provider selection ───────────────────────────────
    # Values: groq | granite | auto
    # "auto" tries groq first, then granite, then rule-based fallback
    LLM_PROVIDER: str = "auto"

    # ── Groq ─────────────────────────────────────────────────
    # GROQ_API_KEY is server-side only — never returned to clients or logged
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"

    # ── IBM watsonx.ai / Granite (kept for future use) ────────
    IBM_WATSONX_URL: str = "https://us-south.ml.cloud.ibm.com"
    IBM_WATSONX_APIKEY: str = ""
    IBM_WATSONX_PROJECT_ID: str = ""
    IBM_GRANITE_MODEL_ID: str = "ibm/granite-13b-instruct-v2"
    IBM_GRANITE_MAX_TOKENS: int = 1024
    IBM_GRANITE_TEMPERATURE: float = 0.3

    # ── IBM Cloud Object Storage ─────────────────────────────
    IBM_COS_ENDPOINT: str = ""
    IBM_COS_API_KEY: str = ""
    IBM_COS_INSTANCE_CRN: str = ""
    IBM_COS_BUCKET: str = "crop-quality-images"

    # ── Market Data ──────────────────────────────────────────
    MARKET_DATA_PROVIDER: Literal["demo", "live", "csv"] = "demo"
    AGMARKNET_API_KEY: str = ""
    AGMARKNET_BASE_URL: str = "https://api.data.gov.in/resource"

    # ── CORS ─────────────────────────────────────────────────
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",")]

    # ── File Upload ──────────────────────────────────────────
    MAX_UPLOAD_SIZE_MB: int = 10
    ALLOWED_IMAGE_TYPES: str = "image/jpeg,image/png,image/webp"
    LOCAL_UPLOAD_DIR: str = "./uploads"

    @property
    def allowed_image_types_list(self) -> list[str]:
        return [t.strip() for t in self.ALLOWED_IMAGE_TYPES.split(",")]

    # ── Rate Limiting ────────────────────────────────────────
    RATE_LIMIT_PER_MINUTE: int = 60

    # ── Demo Mode ────────────────────────────────────────────
    DEMO_MODE: bool = True
    DEMO_FARMER_EMAIL: str = "demo.farmer@agriplatform.in"
    DEMO_FARMER_PASSWORD: str = "Demo@1234"
    DEMO_BUYER_EMAIL: str = "demo.buyer@agriplatform.in"
    DEMO_BUYER_PASSWORD: str = "Demo@1234"
    DEMO_ADMIN_EMAIL: str = "admin@agriplatform.in"
    DEMO_ADMIN_PASSWORD: str = "Admin@1234"

    @property
    def granite_available(self) -> bool:
        return bool(self.IBM_WATSONX_APIKEY and self.IBM_WATSONX_PROJECT_ID)

    @property
    def cos_available(self) -> bool:
        return bool(self.IBM_COS_API_KEY and self.IBM_COS_INSTANCE_CRN)


@lru_cache
def get_settings() -> Settings:
    return Settings()
