import os
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Amrutam Telemedicine API"
    environment: Literal["development", "testing", "production"] = "development"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./telemedicine.db")
    secret_key: str = os.getenv("SECRET_KEY", "dev-secret-change-me-min-32-characters")
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
    refresh_token_expire_days: int = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
    algorithm: str = "HS256"
    cors_origins: str = "*"
    testing: bool = os.getenv("TESTING", "false").lower() == "true"

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache
def get_settings() -> Settings:
    return Settings()
