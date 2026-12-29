"""Provider-independent LLM Gateway built on LiteLLM Router.

Supports:
- Google Gemini Free Tier (primary reasoning & coder)
- Groq Free Tier (primary fast compact tasks, guarded <= 6K prompt tokens)
- OpenRouter :free models (configurable primary + fallback list)
- Local Ollama CPU-first inference (qwen2.5-coder:3b, strict concurrency semaphore)
- Gateway-owned retry, cooldown, and cross-provider failover orchestration
- Typed Pydantic v2 structured output extraction with bounded validation retries
- Actual vs estimated token usage tracking and comprehensive secret redaction
"""

from __future__ import annotations

import asyncio
import json
import logging
import math
import re
import time
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from typing import Any, Literal, TypeVar

import httpx
import litellm
from litellm import Router
from pydantic import BaseModel, ValidationError

from ai_factory.config import LLMMode, Settings
from ai_factory.llm.schemas import (
    ChatMessage,
    LLMResponse,
    ModelAlias,
    ProviderStatus,
    TokenUsage,
)
from ai_factory.llm.tokens import build_token_usage, estimate_tokens, merge_token_usage
from ai_factory.llm.usage import UsageRecord, UsageSummary, UsageTracker
from ai_factory.logging_config import redact_secrets

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)
_KNOWN_PROVIDERS = frozenset({"gemini", "groq", "openrouter", "ollama", "ollama_chat"})

ErrorCategory = Literal[
    "rate_limit",
    "service_unavailable",
    "server_error",
    "timeout",
    "connection_error",
    "auth_error",
    "context_window",
    "bad_request",
    "unknown_error",
]


@dataclass(frozen=True, slots=True)
class DeploymentTarget:
    """Single routable deployment target without embedded credentials."""

    target_name: str
    provider: str
    model: str
    is_local: bool


@dataclass(frozen=True, slots=True)
class ErrorClassification:
    """Normalized failure policy decision for a provider exception."""

    category: ErrorCategory
    retryable: bool
    triggers_cooldown: bool
    failover: bool
    retry_after_seconds: float | None = None


class LLMGatewayError(RuntimeError):
    """Raised when the LLM Gateway cannot satisfy a request after all fallbacks."""

    def __init__(
        self,
        message: str,
        *,
        error_type: str | None = None,
        failed_targets: list[str] | None = None,
        retry_count: int = 0,
    ) -> None:
        super().__init__(message)
        self.error_type = error_type
        self.failed_targets = list(failed_targets) if failed_targets else []
        self.retry_count = retry_count


def is_local_model(model: str) -> bool:
    """Return True if the LiteLLM model identifier targets local Ollama."""
    return model.startswith(("ollama/", "ollama_chat/"))


def _extract_status_code(exc: BaseException) -> int | None:
    status_code = getattr(exc, "status_code", None)
    if status_code is None:
        response = getattr(exc, "response", None)
        if response is not None:
            status_code = getattr(response, "status_code", None)
    if isinstance(status_code, int) and not isinstance(status_code, bool):
        return status_code
    return None


def _extract_retry_after(exc: BaseException) -> float | None:
    raw = getattr(exc, "retry_after", None)
    if raw is None:
        headers = getattr(exc, "headers", None)
        if headers is None:
            response = getattr(exc, "response", None)
            headers = getattr(response, "headers", None) if response is not None else None
        if isinstance(headers, Mapping):
            for key, value in headers.items():
                if str(key).casefold() == "retry-after":
                    raw = value
                    break
    if raw is None:
        return None
    try:
        seconds = float(raw)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(seconds) or seconds < 0:
        return None
    return seconds


def classify_error(exc: BaseException) -> ErrorClassification:
    """Map provider, HTTP, and transport exceptions to retry/cooldown/failover policy."""
    status_code = _extract_status_code(exc)

    if isinstance(exc, litellm.ContextWindowExceededError):
        return ErrorClassification(
            category="context_window",
            retryable=False,
            triggers_cooldown=False,
            failover=True,
        )

    if isinstance(exc, litellm.RateLimitError) or status_code == 429:
        return ErrorClassification(
            category="rate_limit",
            retryable=False,
            triggers_cooldown=True,
            failover=True,
            retry_after_seconds=_extract_retry_after(exc),
        )

    if isinstance(
        exc, (litellm.AuthenticationError, litellm.PermissionDeniedError)
    ) or status_code in (401, 403):
        return ErrorClassification(
            category="auth_error",
            retryable=False,
            triggers_cooldown=True,
            failover=True,
        )

    if isinstance(
        exc, (litellm.BadRequestError, litellm.UnprocessableEntityError)
    ) or status_code in (400, 422):
        return ErrorClassification(
            category="bad_request",
            retryable=False,
            triggers_cooldown=False,
            failover=False,
        )

    if (
        isinstance(
            exc,
            (
                litellm.Timeout,
                litellm.CompletionTimeout,
                litellm.SDKTimeout,
                TimeoutError,
                httpx.TimeoutException,
            ),
        )
        or status_code == 408
    ):
        return ErrorClassification(
            category="timeout",
            retryable=True,
            triggers_cooldown=True,
            failover=True,
        )

    if isinstance(
        exc, (litellm.ServiceUnavailableError, litellm.BadGatewayError)
    ) or status_code in (502, 503, 504):
        return ErrorClassification(
            category="service_unavailable",
            retryable=True,
            triggers_cooldown=True,
            failover=True,
        )

    if isinstance(exc, litellm.InternalServerError) or status_code == 500:
        return ErrorClassification(
            category="server_error",
            retryable=True,
            triggers_cooldown=True,
            failover=True,
        )

    if isinstance(exc, (litellm.APIConnectionError, httpx.ConnectError, httpx.NetworkError)):
        return ErrorClassification(
            category="connection_error",
            retryable=True,
            triggers_cooldown=True,
            failover=True,
        )

    return ErrorClassification(
        category="unknown_error",
        retryable=True,
        triggers_cooldown=True,
        failover=True,
    )


def extract_json_payload(raw_text: str) -> str:
    """Extract a JSON object or array from raw LLM text (handles markdown fences)."""
    stripped = raw_text.strip()
    fence_match = _JSON_FENCE_RE.search(stripped)
    if fence_match:
        return fence_match.group(1).strip()

    first_brace = stripped.find("{")
    last_brace = stripped.rfind("}")
    if first_brace != -1 and last_brace > first_brace:
        return stripped[first_brace : last_brace + 1]

    first_bracket = stripped.find("[")
    last_bracket = stripped.rfind("]")
    if first_bracket != -1 and last_bracket > first_bracket:
        return stripped[first_bracket : last_bracket + 1]

    return stripped


def _infer_provider(model_name: str, fallback_provider: str = "unknown") -> str:
    if "/" in model_name:
        prefix = model_name.split("/", 1)[0]
        if prefix in _KNOWN_PROVIDERS:
            return prefix
    return fallback_provider


def _models_match(expected_model: str, actual_model: str) -> bool:
    if expected_model == actual_model:
        return True
    if "/" in expected_model:
        exp_prefix, exp_rest = expected_model.split("/", 1)
        if exp_prefix in _KNOWN_PROVIDERS:
            if actual_model == exp_rest:
                return True
            if expected_model == "openrouter/openrouter/free":
                if "/" in actual_model and actual_model.split("/", 1)[0] in _KNOWN_PROVIDERS:
                    return actual_model.split("/", 1)[0] == "openrouter"
                return True
    return False


class LLMGateway:
    """Unified, provider-agnostic LLM interface for all AI Software Factory agents."""

    def __init__(
        self,
        settings: Settings,
        router: Router | None = None,
        *,
        usage_tracker: UsageTracker | None = None,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        retry_backoff_seconds: float = 0.25,
    ) -> None:
        self.settings = settings
        litellm.drop_params = True
        litellm.suppress_debug_info = True
        self._local_semaphore = asyncio.Semaphore(settings.local_max_concurrency)
        self._clock = clock
        self._sleep = sleep
        self._retry_backoff_seconds = max(0.0, retry_backoff_seconds)
        self._cooldowns: dict[str, float] = {}
        self._usage_tracker = usage_tracker or UsageTracker(log_path=settings.usage_log_path)
        self._model_list, self._fallbacks = self._build_routing_table()
        self._target_by_name = self._build_target_index()
        self._router = router or self._build_router()

    @property
    def model_list(self) -> list[dict[str, Any]]:
        """Expose configured LiteLLM deployment entries (without leaking secrets)."""
        return [
            {
                "model_name": entry["model_name"],
                "model": entry["litellm_params"]["model"],
            }
            for entry in self._model_list
        ]

    @property
    def fallbacks(self) -> list[dict[str, list[str]]]:
        return list(self._fallbacks)

    @property
    def usage_tracker(self) -> UsageTracker:
        """Return the active in-memory/JSONL usage tracker."""
        return self._usage_tracker

    def usage_summary(self) -> UsageSummary:
        """Aggregate token, latency, retry, and error counts across gateway calls."""
        return self._usage_tracker.summary()

    def _local_entry(self, alias: ModelAlias) -> dict[str, Any]:
        return {
            "model_name": alias.value,
            "litellm_params": {
                "model": self.settings.local_primary_model,
                "api_base": self.settings.ollama_api_base,
                "num_ctx": self.settings.local_num_ctx,
                "timeout": self.settings.request_timeout_seconds,
            },
        }

    def _build_routing_table(
        self,
    ) -> tuple[list[dict[str, Any]], list[dict[str, list[str]]]]:
        """Build LiteLLM Router deployments and fallback chains from active settings."""
        s = self.settings
        entries: list[dict[str, Any]] = []
        fallbacks: list[dict[str, list[str]]] = []

        # Always register local Ollama under the `local` alias
        entries.append(self._local_entry(ModelAlias.LOCAL))

        if s.llm_mode == LLMMode.LOCAL_ONLY:
            for alias in (ModelAlias.REASONING, ModelAlias.CODER, ModelAlias.FAST):
                entries.append(self._local_entry(alias))
            return entries, fallbacks

        has_gemini = s.has_key(s.gemini_api_key)
        has_groq = s.has_key(s.groq_api_key)
        has_openrouter = s.has_key(s.openrouter_api_key)
        openrouter_models = (
            s.resolved_openrouter_models()
            if has_openrouter and s.openrouter_api_key is not None
            else []
        )
        openrouter_fallback_names: list[str] = []

        # Named provider-backed fallback targets
        if openrouter_models and s.openrouter_api_key is not None:
            openrouter_key = s.openrouter_api_key.get_secret_value().strip()
            for idx, or_model in enumerate(openrouter_models):
                target_name = "openrouter_free" if idx == 0 else f"openrouter_free_{idx}"
                entries.append(
                    {
                        "model_name": target_name,
                        "litellm_params": {
                            "model": or_model,
                            "api_key": openrouter_key,
                            "timeout": s.request_timeout_seconds,
                        },
                    }
                )
                openrouter_fallback_names.append(target_name)

        if has_gemini and s.gemini_api_key is not None:
            gemini_key = s.gemini_api_key.get_secret_value().strip()
            entries.extend(
                [
                    {
                        "model_name": ModelAlias.REASONING.value,
                        "litellm_params": {
                            "model": s.gemini_reasoning_model,
                            "api_key": gemini_key,
                            "timeout": s.request_timeout_seconds,
                        },
                    },
                    {
                        "model_name": ModelAlias.CODER.value,
                        "litellm_params": {
                            "model": s.gemini_coder_model,
                            "api_key": gemini_key,
                            "timeout": s.request_timeout_seconds,
                        },
                    },
                    {
                        "model_name": "gemini_fast",
                        "litellm_params": {
                            "model": s.gemini_fast_model,
                            "api_key": gemini_key,
                            "timeout": s.request_timeout_seconds,
                        },
                    },
                ]
            )
            reasoning_fb = [*openrouter_fallback_names, ModelAlias.LOCAL.value]
            fallbacks.append({ModelAlias.REASONING.value: reasoning_fb})

            coder_fb = [ModelAlias.FAST.value] if has_groq else []
            coder_fb.extend(openrouter_fallback_names)
            coder_fb.append(ModelAlias.LOCAL.value)
            fallbacks.append({ModelAlias.CODER.value: coder_fb})
        else:
            # No Gemini key: fall back to OpenRouter (if set) then local Ollama
            for alias in (ModelAlias.REASONING, ModelAlias.CODER):
                if openrouter_models and s.openrouter_api_key is not None:
                    entries.append(
                        {
                            "model_name": alias.value,
                            "litellm_params": {
                                "model": openrouter_models[0],
                                "api_key": s.openrouter_api_key.get_secret_value().strip(),
                                "timeout": s.request_timeout_seconds,
                            },
                        }
                    )
                    fallbacks.append(
                        {alias.value: [*openrouter_fallback_names[1:], ModelAlias.LOCAL.value]}
                    )
                else:
                    entries.append(self._local_entry(alias))

        if has_groq and s.groq_api_key is not None:
            entries.append(
                {
                    "model_name": ModelAlias.FAST.value,
                    "litellm_params": {
                        "model": s.groq_fast_model,
                        "api_key": s.groq_api_key.get_secret_value().strip(),
                        "timeout": s.request_timeout_seconds,
                    },
                }
            )
            fast_fb = ["gemini_fast"] if has_gemini else []
            fast_fb.extend(openrouter_fallback_names)
            fast_fb.append(ModelAlias.LOCAL.value)
            fallbacks.append({ModelAlias.FAST.value: fast_fb})
        elif has_gemini and s.gemini_api_key is not None:
            entries.append(
                {
                    "model_name": ModelAlias.FAST.value,
                    "litellm_params": {
                        "model": s.gemini_fast_model,
                        "api_key": s.gemini_api_key.get_secret_value().strip(),
                        "timeout": s.request_timeout_seconds,
                    },
                }
            )
            fallbacks.append(
                {ModelAlias.FAST.value: [*openrouter_fallback_names, ModelAlias.LOCAL.value]}
            )
        elif openrouter_models and s.openrouter_api_key is not None:
            entries.append(
                {
                    "model_name": ModelAlias.FAST.value,
                    "litellm_params": {
                        "model": openrouter_models[0],
                        "api_key": s.openrouter_api_key.get_secret_value().strip(),
                        "timeout": s.request_timeout_seconds,
                    },
                }
            )
            fallbacks.append(
                {ModelAlias.FAST.value: [*openrouter_fallback_names[1:], ModelAlias.LOCAL.value]}
            )
        else:
            entries.append(self._local_entry(ModelAlias.FAST))

        return entries, fallbacks

    def _build_target_index(self) -> dict[str, DeploymentTarget]:
        index: dict[str, DeploymentTarget] = {}
        for entry in self._model_list:
            target_name = str(entry["model_name"])
            model = str(entry["litellm_params"]["model"])
            index[target_name] = DeploymentTarget(
                target_name=target_name,
                provider=_infer_provider(model),
                model=model,
                is_local=is_local_model(model),
            )
        return index

    def _build_router(self) -> Router:
        return Router(
            model_list=self._model_list,
            fallbacks=[],
            num_retries=0,
            cooldown_time=0,
            allowed_fails=999,
            timeout=self.settings.request_timeout_seconds,
        )

    def candidate_chain(self, alias: ModelAlias) -> list[DeploymentTarget]:
        """Return ordered DeploymentTargets (primary followed by fallbacks) for an alias."""
        fb_map = {k: v for item in self._fallbacks for k, v in item.items()}
        names = [alias.value, *fb_map.get(alias.value, [])]
        chain: list[DeploymentTarget] = []
        for name in names:
            target = self._target_by_name.get(name)
            if target is not None:
                chain.append(target)
        return chain

    def _resolve_cooldown_key(self, target_or_model: str) -> str:
        target = self._target_by_name.get(target_or_model)
        if target is not None:
            return target.model
        return target_or_model

    def is_in_cooldown(self, target_or_model: str) -> bool:
        """Return True if the target or deployment model is currently cooling down."""
        return self.get_cooldown_remaining(target_or_model) > 0.0

    def get_cooldown_remaining(self, target_or_model: str) -> float:
        """Return remaining cooldown seconds (0.0 when healthy or expired)."""
        key = self._resolve_cooldown_key(target_or_model)
        expires_at = self._cooldowns.get(key)
        if expires_at is None:
            return 0.0
        remaining = expires_at - self._clock()
        if remaining <= 0.0:
            self._cooldowns.pop(key, None)
            return 0.0
        return remaining

    def cooldown_snapshot(self) -> dict[str, float]:
        """Return active cooldown remaining seconds keyed by deployment model."""
        snapshot: dict[str, float] = {}
        for key in list(self._cooldowns):
            remaining = self.get_cooldown_remaining(key)
            if remaining > 0.0:
                snapshot[key] = remaining
        return snapshot

    def clear_cooldowns(self) -> None:
        """Clear all active deployment cooldowns."""
        self._cooldowns.clear()

    def resolve_effective_alias(
        self,
        requested_alias: ModelAlias,
        messages: list[ChatMessage],
    ) -> ModelAlias:
        """Apply mode and pre-flight token guards (e.g., protect Groq's 8K TPM cap)."""
        if self.settings.llm_mode == LLMMode.LOCAL_ONLY:
            return ModelAlias.LOCAL

        if (
            requested_alias == ModelAlias.FAST
            and self.settings.has_key(self.settings.groq_api_key)
            and estimate_tokens(messages) > self.settings.groq_max_prompt_tokens
        ):
            logger.info(
                "Prompt exceeds Groq token guard (%s tokens); promoting 'fast' -> 'coder'",
                self.settings.groq_max_prompt_tokens,
            )
            return ModelAlias.CODER

        return requested_alias

    def _primary_model_for_alias(self, alias: ModelAlias) -> str:
        target = self._target_by_name.get(alias.value)
        if target is not None:
            return target.model
        return self.settings.local_primary_model

    def _scrub(self, text: str) -> str:
        return redact_secrets(text, self.settings.secret_values())

    async def _invoke_target(
        self,
        target: DeploymentTarget,
        kwargs: dict[str, Any],
    ) -> Any:
        call_kwargs = {**kwargs, "model": target.target_name}
        if target.is_local:
            async with self._local_semaphore:
                return await asyncio.wait_for(
                    self._router.acompletion(**call_kwargs),
                    timeout=self.settings.request_timeout_seconds,
                )
        return await asyncio.wait_for(
            self._router.acompletion(**call_kwargs),
            timeout=self.settings.request_timeout_seconds,
        )

    async def _dispatch_with_fallback(
        self,
        effective_alias: ModelAlias,
        payload_messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int | None,
        json_mode: bool,
    ) -> tuple[Any, DeploymentTarget, int, int, list[str]]:
        kwargs: dict[str, Any] = {
            "messages": payload_messages,
            "temperature": temperature,
        }
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        chain = self.candidate_chain(effective_alias)
        if chain and all(self.is_in_cooldown(target.model) for target in chain):
            details = ", ".join(
                f"{t.target_name}({t.model}): {self.get_cooldown_remaining(t.model):.1f}s"
                for t in chain
            )
            raise LLMGatewayError(
                self._scrub(
                    f"All targets for alias '{effective_alias.value}' are in cooldown: {details}"
                ),
                error_type="AllTargetsInCooldown",
            )

        retry_count = 0
        failed_targets: list[str] = []
        error_summaries: list[str] = []
        last_exc: Exception | None = None
        prompt_token_estimate = estimate_tokens(payload_messages)

        for candidate_index, target in enumerate(chain):
            if self.is_in_cooldown(target.model):
                continue

            if (
                candidate_index > 0
                and target.provider == "groq"
                and prompt_token_estimate > self.settings.groq_max_prompt_tokens
            ):
                logger.info(
                    "Skipping Groq fallback '%s': estimated %s prompt tokens exceeds guard %s",
                    target.target_name,
                    prompt_token_estimate,
                    self.settings.groq_max_prompt_tokens,
                )
                continue

            max_target_attempts = 1 + self.settings.num_retries
            for target_attempt in range(max_target_attempts):
                try:
                    raw = await self._invoke_target(target, kwargs)
                    return raw, target, candidate_index, retry_count, failed_targets
                except Exception as exc:
                    last_exc = exc
                    classification = classify_error(exc)
                    scrubbed_exc = self._scrub(str(exc)) or type(exc).__name__

                    if not classification.failover:
                        if target.target_name not in failed_targets:
                            failed_targets.append(target.target_name)
                        raise LLMGatewayError(
                            self._scrub(
                                f"LLM call failed for alias '{effective_alias.value}' on target "
                                f"'{target.target_name}' ({classification.category}): "
                                f"{scrubbed_exc}"
                            ),
                            error_type=type(exc).__name__,
                            failed_targets=failed_targets,
                            retry_count=retry_count,
                        ) from None

                    if classification.retryable and target_attempt + 1 < max_target_attempts:
                        retry_count += 1
                        delay = self._retry_backoff_seconds * (2**target_attempt)
                        logger.warning(
                            "Target '%s' (%s) attempt %d/%d failed (%s): %s; retrying",
                            target.target_name,
                            target.model,
                            target_attempt + 1,
                            max_target_attempts,
                            classification.category,
                            scrubbed_exc,
                        )
                        if delay > 0:
                            await self._sleep(delay)
                        continue

                    if classification.triggers_cooldown:
                        duration = (
                            classification.retry_after_seconds
                            if classification.retry_after_seconds is not None
                            and classification.retry_after_seconds > 0
                            else float(self.settings.cooldown_seconds)
                        )
                        self._cooldowns[target.model] = self._clock() + duration

                    if target.target_name not in failed_targets:
                        failed_targets.append(target.target_name)
                    error_summaries.append(
                        f"{target.target_name} ({classification.category}): {scrubbed_exc}"
                    )
                    logger.warning(
                        "Target '%s' (%s) failed (%s); advancing fallback chain",
                        target.target_name,
                        target.model,
                        classification.category,
                    )
                    break

        if last_exc is None:
            details = ", ".join(
                f"{t.target_name}({t.model}): {self.get_cooldown_remaining(t.model):.1f}s"
                for t in chain
            )
            raise LLMGatewayError(
                self._scrub(
                    f"All targets for alias '{effective_alias.value}' are in cooldown or skipped: "
                    f"{details}"
                ),
                error_type="AllTargetsInCooldown",
                failed_targets=failed_targets,
                retry_count=retry_count,
            )

        raise LLMGatewayError(
            self._scrub(
                f"LLM call failed for alias '{effective_alias.value}' after exhausting "
                f"all candidates ({'; '.join(error_summaries)})"
            ),
            error_type=type(last_exc).__name__,
            failed_targets=failed_targets,
            retry_count=retry_count,
        ) from None

    def _record_usage(
        self,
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
    ) -> None:
        self._usage_tracker.record(
            UsageRecord.from_token_usage(
                provider=provider,
                model=model,
                requested_alias=requested_alias,
                effective_alias=effective_alias,
                usage=usage,
                latency_ms=latency_ms,
                success=success,
                error_type=error_type,
                retry_count=retry_count,
                structured_retries=structured_retries,
                fallback_used=fallback_used,
            )
        )

    async def complete(
        self,
        messages: list[ChatMessage],
        *,
        alias: ModelAlias = ModelAlias.CODER,
        response_model: type[T] | None = None,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> LLMResponse[T]:
        """Execute a completion through LiteLLM Router with optional Pydantic validation."""
        effective_alias = self.resolve_effective_alias(alias, messages)
        payload = [{"role": m.role, "content": m.content} for m in messages]

        if response_model is not None:
            schema_json = json.dumps(response_model.model_json_schema(), indent=2)
            schema_instruction = (
                "Respond ONLY with a valid JSON object matching this exact JSON Schema "
                "(no markdown commentary outside the JSON):\n"
                f"{schema_json}"
            )
            payload = [{"role": "system", "content": schema_instruction}, *payload]

        chain = self.candidate_chain(effective_alias)
        expected_primary = (
            chain[0].model if chain else self._primary_model_for_alias(effective_alias)
        )
        last_provider = chain[0].provider if chain else _infer_provider(expected_primary)
        last_model = expected_primary
        start = time.perf_counter()
        structured_retries = 0
        total_retries = 0
        failed_targets: list[str] = []
        any_fallback_used = False
        last_validation_error: str | None = None
        attempt_usages: list[TokenUsage] = []

        max_attempts = 1 + (self.settings.structured_output_retries if response_model else 0)

        for attempt in range(max_attempts):
            try:
                (
                    raw,
                    target,
                    candidate_index,
                    attempt_retries,
                    attempt_failed,
                ) = await self._dispatch_with_fallback(
                    effective_alias=effective_alias,
                    payload_messages=payload,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    json_mode=response_model is not None,
                )
            except LLMGatewayError as exc:
                total_retries += exc.retry_count
                for ft in exc.failed_targets:
                    if ft not in failed_targets:
                        failed_targets.append(ft)
                elapsed_ms = int((time.perf_counter() - start) * 1000)
                failure_usage = (
                    merge_token_usage(attempt_usages)
                    if attempt_usages
                    else build_token_usage(None, payload, "")
                )
                fail_target = (
                    self._target_by_name.get(failed_targets[-1]) if failed_targets else None
                )
                self._record_usage(
                    provider=fail_target.provider if fail_target else last_provider,
                    model=fail_target.model if fail_target else last_model,
                    requested_alias=alias,
                    effective_alias=effective_alias,
                    usage=failure_usage,
                    latency_ms=elapsed_ms,
                    success=False,
                    error_type=exc.error_type or type(exc).__name__,
                    retry_count=total_retries,
                    structured_retries=structured_retries,
                    fallback_used=any_fallback_used or len(failed_targets) > 1,
                )
                raise LLMGatewayError(
                    self._scrub(str(exc)),
                    error_type=exc.error_type,
                    failed_targets=failed_targets,
                    retry_count=total_retries,
                ) from None

            total_retries += attempt_retries
            for ft in attempt_failed:
                if ft not in failed_targets:
                    failed_targets.append(ft)

            content = (raw.choices[0].message.content or "").strip()
            actual_model = str(getattr(raw, "model", target.model) or target.model)
            provider = _infer_provider(actual_model, target.provider)
            last_provider = provider
            last_model = actual_model

            attempt_fallback = candidate_index > 0 or not _models_match(
                expected_primary, actual_model
            )
            any_fallback_used = any_fallback_used or attempt_fallback

            attempt_usage = build_token_usage(getattr(raw, "usage", None), payload, content)
            attempt_usages.append(attempt_usage)

            if response_model is None:
                elapsed_ms = int((time.perf_counter() - start) * 1000)
                self._record_usage(
                    provider=provider,
                    model=actual_model,
                    requested_alias=alias,
                    effective_alias=effective_alias,
                    usage=attempt_usage,
                    latency_ms=elapsed_ms,
                    success=True,
                    retry_count=total_retries,
                    structured_retries=0,
                    fallback_used=any_fallback_used,
                )
                return LLMResponse(
                    content=content,
                    parsed=None,
                    requested_alias=alias,
                    effective_alias=effective_alias,
                    provider=provider,
                    model=actual_model,
                    usage=attempt_usage,
                    latency_ms=elapsed_ms,
                    fallback_used=any_fallback_used,
                    retry_count=total_retries,
                    structured_retries=0,
                    failed_targets=failed_targets,
                )

            try:
                extracted = extract_json_payload(content)
                parsed = response_model.model_validate_json(extracted)
                elapsed_ms = int((time.perf_counter() - start) * 1000)
                merged_usage = merge_token_usage(attempt_usages)
                self._record_usage(
                    provider=provider,
                    model=actual_model,
                    requested_alias=alias,
                    effective_alias=effective_alias,
                    usage=merged_usage,
                    latency_ms=elapsed_ms,
                    success=True,
                    retry_count=total_retries,
                    structured_retries=structured_retries,
                    fallback_used=any_fallback_used,
                )
                return LLMResponse[T](
                    content=content,
                    parsed=parsed,
                    requested_alias=alias,
                    effective_alias=effective_alias,
                    provider=provider,
                    model=actual_model,
                    usage=merged_usage,
                    latency_ms=elapsed_ms,
                    fallback_used=any_fallback_used,
                    retry_count=total_retries,
                    structured_retries=structured_retries,
                    failed_targets=failed_targets,
                )
            except (ValidationError, ValueError) as exc:
                last_validation_error = self._scrub(str(exc))
                if attempt + 1 >= max_attempts:
                    break
                structured_retries += 1
                logger.warning(
                    "Structured output validation failed (attempt %d/%d); retrying with feedback",
                    attempt + 1,
                    max_attempts,
                )
                payload.append({"role": "assistant", "content": content})
                payload.append(
                    {
                        "role": "user",
                        "content": (
                            "Your previous JSON failed schema validation with this error:\n"
                            f"{last_validation_error}\n"
                            "Return ONLY the corrected valid JSON object."
                        ),
                    }
                )

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        merged_usage = merge_token_usage(attempt_usages)
        self._record_usage(
            provider=last_provider,
            model=last_model,
            requested_alias=alias,
            effective_alias=effective_alias,
            usage=merged_usage,
            latency_ms=elapsed_ms,
            success=False,
            error_type="StructuredOutputValidationError",
            retry_count=total_retries,
            structured_retries=structured_retries,
            fallback_used=any_fallback_used,
        )
        raise LLMGatewayError(
            self._scrub(
                f"Structured output validation failed after {max_attempts} attempts: "
                f"{last_validation_error}"
            ),
            error_type="StructuredOutputValidationError",
            failed_targets=failed_targets,
            retry_count=total_retries,
        ) from None

    async def check_ollama_health(self) -> tuple[bool, list[str]]:
        """Query local Ollama /api/tags to verify daemon reachability and installed models."""
        url = f"{self.settings.ollama_api_base.rstrip('/')}/api/tags"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(url)
                resp.raise_for_status()
                data = resp.json()
                models = [m["name"] for m in data.get("models", []) if "name" in m]
                return True, models
        except Exception:
            return False, []

    async def provider_statuses(self) -> list[ProviderStatus]:
        """Return configuration and local reachability status for all supported providers."""
        s = self.settings
        ollama_ok, ollama_models = await self.check_ollama_health()
        return [
            ProviderStatus(
                provider="gemini",
                configured=s.has_key(s.gemini_api_key),
                models=[s.gemini_reasoning_model, s.gemini_fast_model],
                notes="Primary cloud free tier (reasoning & coder)",
            ),
            ProviderStatus(
                provider="groq",
                configured=s.has_key(s.groq_api_key),
                models=[s.groq_fast_model],
                notes=f"Fast compact tier (guarded <= {s.groq_max_prompt_tokens} prompt tokens)",
            ),
            ProviderStatus(
                provider="openrouter",
                configured=s.has_key(s.openrouter_api_key),
                models=s.resolved_openrouter_models(),
                notes="Optional free fallback (20 RPM / 50 RPD on $0 accounts)",
            ),
            ProviderStatus(
                provider="ollama",
                configured=True,
                reachable=ollama_ok,
                models=ollama_models or [s.local_primary_model],
                notes=f"CPU-first local inference at {s.ollama_api_base}",
            ),
        ]
