import os
from dataclasses import dataclass, field


def _read_cors_origins() -> list[str]:
    raw = os.getenv("CORS_ORIGINS", "http://127.0.0.1:5500,http://localhost:5500")
    return [origin.strip() for origin in raw.split(",")]


@dataclass(frozen=True)
class Settings:
    app_title: str = "AI Application Monitoring"
    app_version: str = "0.1.0"
    cors_origins: list[str] = field(default_factory=_read_cors_origins)


settings = Settings()