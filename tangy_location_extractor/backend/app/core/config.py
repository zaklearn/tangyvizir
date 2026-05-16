from typing import Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    GEMINI_API_KEY: str
    GEMINI_MODEL: str  # Obligatoire dans .env — pas de défaut
    ANTHROPIC_API_KEY: Optional[str] = None
    CLAUDE_MODEL: str  # Obligatoire dans .env — pas de défaut
    MAX_FILE_SIZE_MB: int = 20
    ALLOWED_ORIGINS: list[str] = ["http://localhost:4200", "https://hbnfactory.site"]
    APP_ENV: str = "production"

    @field_validator("GEMINI_API_KEY", "GEMINI_MODEL", "CLAUDE_MODEL", mode="before")
    @classmethod
    def must_be_nonempty(cls, v, info):
        if not v or not str(v).strip():
            raise ValueError(f"{info.field_name} must be set and non-empty in .env")
        return str(v).strip()

    @field_validator("ANTHROPIC_API_KEY", mode="before")
    @classmethod
    def strip_and_nullify_empty(cls, v):
        if v is None:
            return None
        stripped = str(v).strip()
        return stripped if stripped else None

    class Config:
        env_file = ".env"


settings = Settings()
