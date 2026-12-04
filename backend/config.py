"""Safe environment-based configuration for LexForge backend."""

from __future__ import annotations

import os
from pathlib import Path
from typing import List

from pydantic import BaseModel, Field

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - optional at bootstrap
    load_dotenv = None


BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent

if load_dotenv is not None:
    load_dotenv(BACKEND_DIR / ".env")
    load_dotenv(PROJECT_ROOT / ".env")


class Settings(BaseModel):
    """Application settings loaded safely from environment variables."""

    app_name: str = "LexForge Regulatory Conflict Resolver API"
    app_version: str = "0.2.0-milestone1"
    host: str = Field(default_factory=lambda: os.getenv("LEXFORGE_HOST", "127.0.0.1"))
    port: int = Field(default_factory=lambda: int(os.getenv("LEXFORGE_PORT", "8000")))

    db_path: Path = Field(
        default_factory=lambda: Path(
            os.getenv("LEXFORGE_DB_PATH", str(BACKEND_DIR / "lexforge.db"))
        )
    )
    corpus_dir: Path = Field(
        default_factory=lambda: Path(
            os.getenv("LEXFORGE_CORPUS_DIR", str(BACKEND_DIR / "corpus"))
        )
    )

    gemini_api_key: str = Field(default_factory=lambda: os.getenv("GEMINI_API_KEY", "").strip())
    gemini_model: str = Field(
        default_factory=lambda: os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()
    )
    llm_provider: str = Field(
    default_factory=lambda: os.getenv("LLM_PROVIDER", "ollama").strip().lower()
   )

    ollama_base_url: str = Field(
       default_factory=lambda: os.getenv(
        "OLLAMA_BASE_URL", "http://127.0.0.1:11434"
        ).strip().rstrip("/")
    )

    ollama_model: str = Field(
        default_factory=lambda: os.getenv("OLLAMA_MODEL", "qwen2.5:3b").strip()
    )
    supabase_url: str = Field(
        default_factory=lambda: os.getenv("SUPABASE_URL", "").strip().rstrip("/")
    )
    supabase_secret_key: str = Field(
        default_factory=lambda: os.getenv("SUPABASE_SECRET_KEY", "").strip()
    )

    @property
    def is_supabase_configured(self) -> bool:
        return bool(self.supabase_url and self.supabase_secret_key)

    allowed_origins: List[str] = Field(
        default_factory=lambda: [
            origin.strip()
            for origin in os.getenv(
                "LEXFORGE_ALLOWED_ORIGINS",
                "http://127.0.0.1:3000,http://localhost:3000,http://127.0.0.1:8000,http://localhost:8000",
            ).split(",")
            if origin.strip()
        ]
    )

    @property
    def is_gemini_configured(self) -> bool:
        return bool(self.gemini_api_key)


settings = Settings()
