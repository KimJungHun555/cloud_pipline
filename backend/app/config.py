from pathlib import Path
from pydantic import Field, model_validator

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict,
)


# backend/app/config.py
#
# parents[0] -> app
# parents[1] -> backend
# parents[2] -> project

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ENV_PATH = PROJECT_ROOT / ".env"


class Settings(BaseSettings):

    # =============================
    # OpenAI
    # =============================

    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-5-mini"


    # =============================
    # AWS
    # =============================

    AWS_REGION: str = "ap-northeast-2"

    S3_BUCKET_NAME: str = "shawn-s3-resource"

    S3_IMAGE_PREFIX: str = "images"

    DATABASE_URL: str = "postgresql+psycopg://food:food_local_only@localhost:5432/food"
    REDIS_URL: str = "redis://localhost:6379/0"
    JWT_SECRET: str = Field(min_length=32)
    JWT_ISSUER: str = "food-image-rag"
    JWT_AUDIENCE: str = "food-image-rag-web"
    ACCESS_TOKEN_MINUTES: int = Field(default=15, ge=1, le=60)
    REFRESH_TOKEN_DAYS: int = Field(default=7, ge=1, le=30)
    COOKIE_SECURE: bool = False
    APP_ENV: str = "development"
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost,http://127.0.0.1"

    @property
    def origins(self):
        return [o.strip().rstrip("/") for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]

    @model_validator(mode="after")
    def production_settings(self):
        if self.APP_ENV == "production":
            if not self.origins or not self.COOKIE_SECURE or any(not o.startswith("https://") for o in self.origins):
                raise ValueError("Production requires COOKIE_SECURE=true and HTTPS ALLOWED_ORIGINS")
            if "change-me" in self.JWT_SECRET or "local-only" in self.JWT_SECRET:
                raise ValueError("Replace the example JWT_SECRET before deploying")
        return self


    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
