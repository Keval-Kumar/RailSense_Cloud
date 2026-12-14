"""Application configuration using Pydantic Settings."""
from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "RailSense Cloud"
    APP_ENV: str = "development"
    DATA_MODE: str = "LOCAL_DEMO"  # LOCAL_DEMO | PUBLIC_DATA | AUTHORIZED_LIVE
    INSTANCE_ID: str = "backend-local"
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173"

    # Database
    DATABASE_URL: str = "sqlite:///./railsense_local.db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # MinIO
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "railsense_minio"
    MINIO_SECRET_KEY: str = "railsense_minio_secret"
    MINIO_BUCKET: str = "railsense-artifacts"
    MINIO_SECURE: bool = False

    # External authorized API (never exposed to frontend)
    RAILWAY_API_BASE_URL: str = ""
    RAILWAY_API_KEY: str = ""

    # Tatkal policy rules (configurable, not hardcoded permanently)
    TATKAL_ADVANCE_DAYS: int = 1
    TATKAL_AC_OPEN_TIME: str = "10:00"
    TATKAL_NON_AC_OPEN_TIME: str = "11:00"
    TATKAL_POLICY_NOTE: str = (
        "Per current IRCTC rules, Tatkal booking opens 1 day before the train's "
        "departure from its originating station: 10:00 AM for AC classes and 11:00 AM "
        "for Non-AC classes. Aadhaar/KYC authentication and IRCTC account rules apply."
    )

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache()
def get_settings() -> Settings:
    return Settings()
