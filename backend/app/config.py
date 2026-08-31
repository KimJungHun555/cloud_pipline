from pathlib import Path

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

    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-5-mini"


    # =============================
    # AWS
    # =============================

    AWS_REGION: str = "ap-northeast-2"

    S3_BUCKET_NAME: str = "shawn-s3-resource"

    S3_IMAGE_PREFIX: str = "images"


    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()