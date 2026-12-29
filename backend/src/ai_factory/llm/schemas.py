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


UsageSource = Literal["provider", "estimated", "mixed"]


class TokenUsage(BaseModel):
    """Normalized token metrics distinguishing provider counts from estimates."""

    usage_source: UsageSource = "estimated"
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    estimated_prompt_tokens: int = 0
    estimated_completion_tokens: int = 0
    estimated_total_tokens: int = 0

    @property
    def is_estimated(self) -> bool:
        return self.usage_source != "provider"

    @property
    def effective_prompt_tokens(self) -> int:
        return (
            self.prompt_tokens if self.prompt_tokens is not None else self.estimated_prompt_tokens
        )

    @property
    def effective_completion_tokens(self) -> int:
        return (
            self.completion_tokens
            if self.completion_tokens is not None
            else self.estimated_completion_tokens
        )

    @property
    def effective_total_tokens(self) -> int:
        if self.total_tokens is not None:
            return self.total_tokens
        return self.effective_prompt_tokens + self.effective_completion_tokens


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
    retry_count: int = 0
    structured_retries: int = 0
    failed_targets: list[str] = Field(default_factory=list)


class ProviderStatus(BaseModel):
    """Health and configuration snapshot for a single LLM provider."""

    provider: str
    configured: bool
    reachable: bool | None = None
    models: list[str] = Field(default_factory=list)
    notes: str = ""
