"""Typed Pydantic v2 schemas for the provider-independent LLM Gateway."""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class ModelAlias(StrEnum):
    """Logical capability tiers requested by agents (never vendor-specific)."""

    REASONING = "reasoning"
    CODER = "coder"
    FAST = "fast"
    LOCAL = "local"


class ChatMessage(BaseModel):
    """Standard chat message passed to the LLM Gateway."""

    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1)


class TokenUsage(BaseModel):
    """Normalized token consumption metrics returned by any provider."""

    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0


class LLMResponse[T: BaseModel](BaseModel):
    """Normalized response returned by LLMGateway.complete()."""

    content: str
    parsed: T | None = None
    requested_alias: ModelAlias
    effective_alias: ModelAlias
    provider: str
    model: str
    usage: TokenUsage = Field(default_factory=TokenUsage)
    latency_ms: int = 0
    fallback_used: bool = False
    structured_retries: int = 0


class ProviderStatus(BaseModel):
    """Health and configuration snapshot for a single LLM provider."""

    provider: str
    configured: bool
    reachable: bool | None = None
    models: list[str] = Field(default_factory=list)
    notes: str = ""
