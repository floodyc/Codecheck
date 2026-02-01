# -*- coding: utf-8 -*-
"""
Application Configuration

Central configuration for the CodeCheck Building Energy Compliance API.
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # App info
    APP_NAME: str = "CodeCheck - Building Energy Compliance"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # CORS - Allow frontend origins
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://codecheck.vercel.app",
        "https://*.vercel.app",
    ]

    # API settings
    API_V1_PREFIX: str = "/api/v1"

    # Rate limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
