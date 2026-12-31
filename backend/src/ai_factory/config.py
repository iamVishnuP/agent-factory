"""Application configuration loaded from project-local .env and environment variables."""

from __future__ import annotations

import json
from enum import StrEnum
from pathlib import Path
from typing import Annotated, Any

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class LLMMode(StrEnum):
    """Execution mode for the LLM Gateway."""

    CLOUD_FREE = "CLOUD_FREE"
    LOCAL_ONLY = "LOCAL_ONLY"


def _default_env_files() -> tuple[str, ...]:
    """Locate .env files in repo root and backend directory without failing if absent."""
    here = Path(__file__).resolve()
    candidates = [
        here.parents[3] / ".env",  # AI-AGENT-SYSTEM/.env
        here.parents[2] / ".env",  # AI-AGENT-SYSTEM/backend/.env
        Path.cwd() / ".env",
    ]
    return tuple(str(p) for p in candidates)


class Settings(BaseSettings):
    """Typed, environment-driven settings for AI-AGENT-SYSTEM."""

    model_config = SettingsConfigDict(
        env_file=_default_env_files(),
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Execution mode
    llm_mode: LLMMode = Field(default=LLMMode.CLOUD_FREE, alias="LLM_MODE")

    # Free hosted provider API keys (stored as SecretStr so repr() never leaks them)
    gemini_api_key: SecretStr | None = Field(default=None, alias="GEMINI_API_KEY")
    groq_api_key: SecretStr | None = Field(default=None, alias="GROQ_API_KEY")
    openrouter_api_key: SecretStr | None = Field(default=None, alias="OPENROUTER_API_KEY")

    # Model identifiers
    gemini_reasoning_model: str = Field(
        default="gemini/gemini-2.5-flash",
        alias="LLM_GEMINI_REASONING_MODEL",
    )
    gemini_coder_model: str = Field(
        default="gemini/gemini-2.5-flash",
        alias="LLM_GEMINI_CODER_MODEL",
    )
    gemini_fast_model: str = Field(
        default="gemini/gemini-2.5-flash-lite",
        alias="LLM_GEMINI_FAST_MODEL",
    )
    groq_fast_model: str = Field(
        default="groq/llama-3.3-70b-versatile",
        alias="LLM_GROQ_FAST_MODEL",
    )
    openrouter_free_model: str = Field(
        default="openrouter/openrouter/free",
        alias="LLM_OPENROUTER_FREE_MODEL",
    )
    openrouter_fallback_models: Annotated[list[str], NoDecode] = Field(
        default_factory=list,
        alias="LLM_OPENROUTER_FALLBACK_MODELS",
    )

    # Local CPU-first Ollama settings (16 GB RAM Windows laptop)
    ollama_api_base: str = Field(default="http://localhost:11434", alias="OLLAMA_API_BASE")
    local_primary_model: str = Field(
        default="ollama/qwen2.5-coder:3b",
        alias="LLM_LOCAL_PRIMARY_MODEL",
    )
    local_optional_model: str = Field(
        default="ollama/qwen2.5-coder:7b",
        alias="LLM_LOCAL_OPTIONAL_MODEL",
    )
    local_num_ctx: int = Field(default=4096, ge=1024, le=16384, alias="LLM_LOCAL_NUM_CTX")
    local_max_concurrency: int = Field(default=1, ge=1, le=4, alias="LLM_LOCAL_MAX_CONCURRENCY")

    # Rate-limit, token guard, and retry controls
    groq_max_prompt_tokens: int = Field(
        default=6000,
        ge=512,
        le=8000,
        alias="LLM_GROQ_MAX_PROMPT_TOKENS",
    )
    cooldown_seconds: int = Field(default=60, ge=5, le=600, alias="LLM_COOLDOWN_SECONDS")
    num_retries: int = Field(default=2, ge=0, le=5, alias="LLM_NUM_RETRIES")
    request_timeout_seconds: float = Field(
        default=90.0,
        ge=0.1,
        le=300,
        alias="LLM_REQUEST_TIMEOUT_SECONDS",
    )
    usage_log_path: str | None = Field(default=None, alias="LLM_USAGE_LOG_PATH")
    structured_output_retries: int = Field(
        default=2,
        ge=0,
        le=5,
        alias="LLM_STRUCTURED_OUTPUT_RETRIES",
    )

    # Logging
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # API & Workspace settings (Phase 1)
    api_host: str = Field(default="127.0.0.1", alias="API_HOST")
    api_port: int = Field(default=8000, ge=1, le=65535, alias="API_PORT")
    api_cors_origins: Annotated[list[str], NoDecode] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://127.0.0.1:3000"],
        alias="API_CORS_ORIGINS",
    )
    workspaces_dir: Path = Field(
        default_factory=lambda: Path(__file__).resolve().parents[3] / "workspaces",
        alias="WORKSPACES_DIR",
    )

    @field_validator("openrouter_fallback_models", mode="before")
    @classmethod
    def _parse_openrouter_fallback_models(cls, value: Any) -> list[str]:
        if value is None or value == "":
            return []
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return []
            if stripped.startswith("["):
                parsed = json.loads(stripped)
                if not isinstance(parsed, list):
                    raise ValueError("OpenRouter fallback models must be a JSON list")
                value = parsed
            else:
                value = stripped.split(",")
        if not isinstance(value, (list, tuple)):
            raise ValueError("OpenRouter fallback models must be a list or comma-separated string")
        return [str(model).strip() for model in value if str(model).strip()]

    @field_validator("api_cors_origins", mode="before")
    @classmethod
    def _parse_api_cors_origins(cls, value: Any) -> list[str]:
        if value is None or value == "":
            return ["http://localhost:3000", "http://127.0.0.1:3000"]
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                return ["http://localhost:3000", "http://127.0.0.1:3000"]
            if stripped.startswith("["):
                parsed = json.loads(stripped)
                if not isinstance(parsed, list):
                    raise ValueError("API_CORS_ORIGINS must be a JSON list")
                value = parsed
            else:
                value = stripped.split(",")
        if not isinstance(value, (list, tuple)):
            raise ValueError("API_CORS_ORIGINS must be a list or comma-separated string")
        return [str(origin).strip().rstrip("/") for origin in value if str(origin).strip()]

    @field_validator("usage_log_path", mode="before")
    @classmethod
    def _normalize_usage_log_path(cls, value: Any) -> str | None:
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        return str(value).strip()

    def resolved_openrouter_models(self) -> list[str]:
        """Return ordered, deduplicated models with LiteLLM's OpenRouter prefix."""
        entries = [self.openrouter_free_model, *self.openrouter_fallback_models]
        resolved: list[str] = []
        for item in entries:
            model = item.strip()
            if not model:
                continue
            if not model.startswith("openrouter/"):
                model = f"openrouter/{model}"
            if model not in resolved:
                resolved.append(model)
        return resolved

    def has_key(self, secret: SecretStr | None) -> bool:
        """Return True if a SecretStr is set and non-empty."""
        return secret is not None and bool(secret.get_secret_value().strip())

    def secret_values(self) -> list[str]:
        """Return all non-empty secret values for log redaction."""
        values: list[str] = []
        for s in (self.gemini_api_key, self.groq_api_key, self.openrouter_api_key):
            if self.has_key(s) and s is not None:
                values.append(s.get_secret_value().strip())
        return values

    def safe_summary(self) -> dict[str, Any]:
        """Return a non-secret summary safe to print or log."""
        return {
            "llm_mode": self.llm_mode.value,
            "gemini_configured": self.has_key(self.gemini_api_key),
            "groq_configured": self.has_key(self.groq_api_key),
            "openrouter_configured": self.has_key(self.openrouter_api_key),
            "ollama_api_base": self.ollama_api_base,
            "local_primary_model": self.local_primary_model,
            "local_num_ctx": self.local_num_ctx,
            "local_max_concurrency": self.local_max_concurrency,
            "groq_max_prompt_tokens": self.groq_max_prompt_tokens,
            "openrouter_models": self.resolved_openrouter_models(),
            "usage_log_enabled": self.usage_log_path is not None,
            "api_cors_origins": list(self.api_cors_origins),
            "workspaces_dir": str(self.workspaces_dir),
        }


def load_settings(**overrides: Any) -> Settings:
    """Instantiate settings with optional keyword overrides (useful for tests)."""
    return Settings(**overrides)
