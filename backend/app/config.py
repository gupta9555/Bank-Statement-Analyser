from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Bank Statement Analyzer"
    environment: str = "development"
    cors_origins: str = "http://localhost:5173"
    max_upload_mb: int = 30
    request_timeout_seconds: int = 120
    upload_dir: Path = Path("storage/uploads")
    report_dir: Path = Path("storage/reports")
    tesseract_cmd: str | None = None
    poppler_path: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.report_dir.mkdir(parents=True, exist_ok=True)
    return settings
