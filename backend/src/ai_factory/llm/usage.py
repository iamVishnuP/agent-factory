"""Bounded, thread-safe LLM usage tracking with optional JSONL persistence."""

from __future__ import annotations

import logging
import threading
from collections import deque
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, Field

from ai_factory.llm.schemas import ModelAlias, TokenUsage, UsageSource
from ai_factory.logging_config import redact_secrets

logger = logging.getLogger(__name__)


class UsageRecord(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    provider: str
    model: str
    requested_alias: ModelAlias
    effective_alias: ModelAlias
    usage_source: UsageSource = "estimated"
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    total_tokens: int | None = None
    estimated_prompt_tokens: int = 0
    estimated_completion_tokens: int = 0
    estimated_total_tokens: int = 0
    latency_ms: int = 0
    success: bool
    error_type: str | None = None
    retry_count: int = 0
    structured_retries: int = 0
    fallback_used: bool = False

    @classmethod
    def from_token_usage(
        cls,
        *,
        provider: str,
        model: str,
        requested_alias: ModelAlias,
        effective_alias: ModelAlias,
        usage: TokenUsage,
        latency_ms: int,
        success: bool,
        error_type: str | None = None,
        retry_count: int = 0,
        structured_retries: int = 0,
        fallback_used: bool = False,
    ) -> UsageRecord:
        return cls(
            provider=provider,
            model=model,
            requested_alias=requested_alias,
            effective_alias=effective_alias,
            usage_source=usage.usage_source,
            prompt_tokens=usage.prompt_tokens,
            completion_tokens=usage.completion_tokens,
            total_tokens=usage.total_tokens,
            estimated_prompt_tokens=usage.estimated_prompt_tokens,
            estimated_completion_tokens=usage.estimated_completion_tokens,
            estimated_total_tokens=usage.estimated_total_tokens,
            latency_ms=latency_ms,
            success=success,
            error_type=error_type,
            retry_count=retry_count,
            structured_retries=structured_retries,
            fallback_used=fallback_used,
        )


class ProviderUsageSummary(BaseModel):
    provider: str
    request_count: int = 0
    success_count: int = 0
    failure_count: int = 0
    fallback_count: int = 0
    total_retries: int = 0
    actual_prompt_tokens: int = 0
    actual_completion_tokens: int = 0
    actual_total_tokens: int = 0
    estimated_prompt_tokens: int = 0
    estimated_completion_tokens: int = 0
    estimated_total_tokens: int = 0
    total_latency_ms: int = 0
    avg_latency_ms: float = 0.0


class UsageSummary(BaseModel):
    total_requests: int = 0
    success_count: int = 0
    failure_count: int = 0
    fallback_count: int = 0
    total_retries: int = 0
    actual_prompt_tokens: int = 0
    actual_completion_tokens: int = 0
    actual_total_tokens: int = 0
    estimated_prompt_tokens: int = 0
    estimated_completion_tokens: int = 0
    estimated_total_tokens: int = 0
    by_provider: dict[str, ProviderUsageSummary] = Field(default_factory=dict)
    by_model: dict[str, ProviderUsageSummary] = Field(default_factory=dict)
    by_alias: dict[str, int] = Field(default_factory=dict)


class UsageTracker:
    """Collect usage records in memory and optionally append safe JSONL rows."""

    def __init__(self, log_path: str | Path | None = None, *, max_records: int = 10_000) -> None:
        if max_records < 1:
            raise ValueError("max_records must be at least 1")
        self._log_path = Path(log_path) if log_path is not None else None
        self._records: deque[UsageRecord] = deque(maxlen=max_records)
        self._lock = threading.Lock()

    @property
    def log_path(self) -> Path | None:
        return self._log_path

    def record(self, entry: UsageRecord) -> UsageRecord:
        with self._lock:
            self._records.append(entry)
            if self._log_path is not None:
                try:
                    self._log_path.parent.mkdir(parents=True, exist_ok=True)
                    with self._log_path.open("a", encoding="utf-8") as stream:
                        stream.write(entry.model_dump_json() + "\n")
                except OSError as exc:
                    logger.warning("Could not append usage record: %s", redact_secrets(str(exc)))
        return entry

    def records(self) -> list[UsageRecord]:
        with self._lock:
            return list(self._records)

    def summary(self) -> UsageSummary:
        rows = self.records()
        summary = UsageSummary()

        def add(group: dict[str, ProviderUsageSummary], key: str, row: UsageRecord) -> None:
            item = group.setdefault(key, ProviderUsageSummary(provider=key))
            item.request_count += 1
            item.success_count += int(row.success)
            item.failure_count += int(not row.success)
            item.fallback_count += int(row.fallback_used)
            item.total_retries += row.retry_count
            item.actual_prompt_tokens += row.prompt_tokens or 0
            item.actual_completion_tokens += row.completion_tokens or 0
            item.actual_total_tokens += row.total_tokens or 0
            item.estimated_prompt_tokens += row.estimated_prompt_tokens
            item.estimated_completion_tokens += row.estimated_completion_tokens
            item.estimated_total_tokens += row.estimated_total_tokens
            item.total_latency_ms += row.latency_ms
            item.avg_latency_ms = item.total_latency_ms / item.request_count

        for row in rows:
            summary.total_requests += 1
            summary.success_count += int(row.success)
            summary.failure_count += int(not row.success)
            summary.fallback_count += int(row.fallback_used)
            summary.total_retries += row.retry_count
            summary.actual_prompt_tokens += row.prompt_tokens or 0
            summary.actual_completion_tokens += row.completion_tokens or 0
            summary.actual_total_tokens += row.total_tokens or 0
            summary.estimated_prompt_tokens += row.estimated_prompt_tokens
            summary.estimated_completion_tokens += row.estimated_completion_tokens
            summary.estimated_total_tokens += row.estimated_total_tokens
            summary.by_alias[row.requested_alias.value] = (
                summary.by_alias.get(row.requested_alias.value, 0) + 1
            )
            add(summary.by_provider, row.provider, row)
            add(summary.by_model, row.model, row)
        return summary

    def clear(self) -> None:
        with self._lock:
            self._records.clear()

    @classmethod
    def load_jsonl(cls, path: str | Path) -> list[UsageRecord]:
        records: list[UsageRecord] = []
        with Path(path).open(encoding="utf-8") as stream:
            for line in stream:
                if line.strip():
                    records.append(UsageRecord.model_validate_json(line))
        return records
