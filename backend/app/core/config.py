from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "Kisan Saathi AI"
    API_PREFIX: str = "/api"
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite:///./kisan_saathi.db"
    CORS_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"
    CORS_ORIGIN_REGEX: str = r"^https://[a-zA-Z0-9-]+\.onrender\.com$"

    # Security & Rate Limiting
    SECRET_KEY: str = "dev-only-change-in-production"
    RATE_LIMIT_PER_MIN: int = 90
    MAX_UPLOAD_MB: int = 5

    # Gemini AI Configuration (backend-only)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    AI_TIMEOUT_SECONDS: float = 20.0
    AI_MAX_RETRIES: int = 2

    # Optional Voice Provider ("browser" | "sarvam" | "bhashini")
    VOICE_PROVIDER: str = "browser"
    SARVAM_API_KEY: str = ""
    BHASHINI_API_KEY: str = ""
    BHASHINI_USER_ID: str = ""

    # External Data Modes
    # Weather: "open-meteo" (live, no key required) | "unavailable"
    WEATHER_MODE: str = "open-meteo"
    # Markets: "agmarknet" (live data.gov.in) | "unavailable"
    MARKET_MODE: str = "unavailable"
    AGMARKNET_API_KEY: str = ""

    RAG_MIN_SCORE: float = 0.12

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
