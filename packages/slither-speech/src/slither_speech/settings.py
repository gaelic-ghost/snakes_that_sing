from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SlitherSpeech"
    environment: str = "development"
    host: str = "127.0.0.1"
    port: int = 7338
    tool_path: Path | None = None
    state_root: Path | None = None
    system_profile_resource_root: Path | None = None
    allow_profile_cpu_fallback: bool = False
    marvis_resident_policy: str = "single_resident_dynamic"
    request_timeout_seconds: float = Field(default=30.0, gt=0)
    startup_probe_timeout_seconds: float = Field(default=10.0, gt=0)

    model_config = SettingsConfigDict(
        env_prefix="SLITHER_SPEECH_",
        env_file=(".env", ".env.local"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
