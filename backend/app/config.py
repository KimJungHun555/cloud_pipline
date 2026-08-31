from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


# project/backend/app/config.py
#
# parents[0] = app
# parents[1] = backend
# parents[2] = project

ROOT_DIR = Path(__file__).resolve().parents[2]

ENV_PATH = ROOT_DIR / ".env"


class Settings(BaseSettings):
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-5-mini"

    model_config = SettingsConfigDict(
        env_file=ENV_PATH,
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()