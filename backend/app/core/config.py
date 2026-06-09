from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Cloud Cost Optimization Dashboard"
    API_V1_STR: str = "/api/v1"

    SECRET_KEY: str = "super_secret_key_change_in_production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days

    # CORS — accepts comma-separated string or list
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        if isinstance(v, list):
            return v
        return v

    # PostgreSQL
    DATABASE_URL: str = "postgresql://postgres:password@db:5432/cloud_cost_db"

    # Redis
    REDIS_URL: str = "redis://redis:6379/0"

    model_config = {"case_sensitive": True, "env_file": ".env"}


settings = Settings()
