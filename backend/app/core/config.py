import os
import json
from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
from cryptography.fernet import Fernet


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    APP_NAME: str = "Apni Awaaz Backend"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"
    DEBUG: bool = True
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:8081",
        "http://localhost:19006",
        "http://127.0.0.1:8081",
        "*",
    ]

    # Database
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./apni_awaaz.db",
        description="Async database connection string"
    )
    DATABASE_URL_SYNC: str = Field(
        default="sqlite:///./apni_awaaz.db",
        description="Sync database connection string (e.g. for Alembic)"
    )

    # Security
    JWT_SECRET_KEY: str = Field(
        default="apni-awaaz-super-secret-jwt-key-for-local-dev-min-32-chars",
        description="Secret key for JWT generation"
    )
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    ENCRYPTION_KEY: str = Field(
        default_factory=lambda: Fernet.generate_key().decode(),
        description="Fernet 32-byte url-safe base64 key for encrypting integration tokens"
    )

    # LLM Settings
    LLM_PROVIDER: str = "ollama"  # ollama | openai | mock
    LLM_MODEL: str = "llama3.2"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"

    # Swiggy Instamart MCP & OAuth
    SWIGGY_MCP_URL: str = "https://mcp.swiggy.com/im"
    SWIGGY_CLIENT_ID: Optional[str] = None
    SWIGGY_CLIENT_SECRET: Optional[str] = None
    SWIGGY_REDIRECT_URI: str = "http://localhost:8000/api/v1/integrations/instamart/callback"

    # Uber API & OAuth
    UBER_CLIENT_ID: Optional[str] = None
    UBER_CLIENT_SECRET: Optional[str] = None
    UBER_REDIRECT_URI: str = "http://localhost:8000/api/v1/integrations/uber/callback"

    # Namma Yatri
    NAMMA_YATRI_BASE_URL: str = "https://api.nammayatri.in"
    NAMMA_YATRI_PARTNER_KEY: Optional[str] = None


settings = Settings()
