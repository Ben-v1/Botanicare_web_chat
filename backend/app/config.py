from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Configurações carregadas do .env."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    gemini_api_key: str = Field(default="")
    gemini_model: str = Field(default="gemini-2.5-flash-lite")
    gemini_fallback_models: str = Field(default="gemini-2.5-flash,gemini-2.0-flash")
    gemini_embedding_model: str = Field(default="gemini-embedding-001")

    chunk_size: int = Field(default=900)
    chunk_overlap: int = Field(default=160)
    top_k: int = Field(default=4)
    auto_reindex_on_startup: bool = Field(default=False)

    cors_origins: str = Field(default="http://localhost:8000,http://127.0.0.1:8000")
    admin_token: str = Field(default="")

    knowledge_dir: Path = Field(default=PROJECT_ROOT / "storage" / "knowledge")
    upload_dir: Path = Field(default=PROJECT_ROOT / "storage" / "uploads")
    vector_dir: Path = Field(default=PROJECT_ROOT / "storage" / "vectorstore")
    frontend_dir: Path = Field(default=PROJECT_ROOT / "frontend")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def fallback_model_list(self) -> list[str]:
        return [model.strip() for model in self.gemini_fallback_models.split(",") if model.strip()]


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.knowledge_dir.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_dir.mkdir(parents=True, exist_ok=True)
    return settings
