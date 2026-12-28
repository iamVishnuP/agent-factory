"""Provider-independent LLM Gateway built on LiteLLM Router.

Supports:
- Google Gemini Free Tier (primary reasoning & coder)
- Groq Free Tier (primary fast compact tasks, guarded <= 6K prompt tokens)
- OpenRouter :free models (optional fallback)
- Local Ollama CPU-first inference (qwen2.5-coder:3b, concurrency semaphore=1)
- Automatic 429 cooldowns & cross-provider failover
- Typed Pydantic v2 structured output extraction with bounded validation retries
"""

from __future__ import annotations

import asyncio
import json
import logging
import re
import time
from typing import Any, TypeVar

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

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

_JSON_FENCE_RE = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)


class LLMGatewayError(RuntimeError):
    """Raised when the LLM Gateway cannot satisfy a request after all fallbacks."""


def estimate_tokens(messages: list[ChatMessage]) -> int:
    """Fast, zero-dependency conservative token estimator (~3.5 chars/token + overhead)."""
    total_chars = sum(len(m.content) + len(m.role) + 12 for m in messages)
    return max(1, int(total_chars / 3.5))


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


def _infer_provider(model_name: str) -> str:
    if "/" in model_name:
        return model_name.split("/", 1)[0]
    return "unknown"


class LLMGateway:
    """Unified, provider-agnostic LLM interface for all AI Software Factory agents."""

    def __init__(self, settings: Settings, router: Router | None = None) -> None:
        self.settings = settings
        litellm.drop_params = True
        litellm.suppress_debug_info = True
        self._local_semaphore = asyncio.Semaphore(settings.local_max_concurrency)
        self._model_list, self._fallbacks = self._build_routing_table()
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

        # Named provider-backed fallback targets
        if has_openrouter and s.openrouter_api_key is not None:
            entries.append(
                {
                    "model_name": "openrouter_free",
                    "litellm_params": {
                        "model": s.openrouter_free_model,
                        "api_key": s.openrouter_api_key.get_secret_value(),
                        "timeout": s.request_timeout_seconds,
                    },
                }
            )

        if has_gemini and s.gemini_api_key is not None:
            gemini_key = s.gemini_api_key.get_secret_value()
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
            reasoning_fb = ["openrouter_free"] if has_openrouter else []
            reasoning_fb.append(ModelAlias.LOCAL.value)
            fallbacks.append({ModelAlias.REASONING.value: reasoning_fb})

            coder_fb = [ModelAlias.FAST.value] if has_groq else []
            if has_openrouter:
                coder_fb.append("openrouter_free")
            coder_fb.append(ModelAlias.LOCAL.value)
            fallbacks.append({ModelAlias.CODER.value: coder_fb})
        else:
            # No Gemini key: fall back to OpenRouter (if set) then local Ollama
            for alias in (ModelAlias.REASONING, ModelAlias.CODER):
                if has_openrouter and s.openrouter_api_key is not None:
                    entries.append(
                        {
                            "model_name": alias.value,
                            "litellm_params": {
                                "model": s.openrouter_free_model,
                                "api_key": s.openrouter_api_key.get_secret_value(),
                                "timeout": s.request_timeout_seconds,
                            },
                        }
                    )
                    fallbacks.append({alias.value: [ModelAlias.LOCAL.value]})
                else:
                    entries.append(self._local_entry(alias))

        if has_groq and s.groq_api_key is not None:
            entries.append(
                {
                    "model_name": ModelAlias.FAST.value,
                    "litellm_params": {
                        "model": s.groq_fast_model,
                        "api_key": s.groq_api_key.get_secret_value(),
                        "timeout": s.request_timeout_seconds,
                    },
                }
            )
            fast_fb = ["gemini_fast"] if has_gemini else []
            if has_openrouter:
                fast_fb.append("openrouter_free")
            fast_fb.append(ModelAlias.LOCAL.value)
            fallbacks.append({ModelAlias.FAST.value: fast_fb})
        elif has_gemini and s.gemini_api_key is not None:
            entries.append(
                {
                    "model_name": ModelAlias.FAST.value,
                    "litellm_params": {
                        "model": s.gemini_fast_model,
                        "api_key": s.gemini_api_key.get_secret_value(),
                        "timeout": s.request_timeout_seconds,
                    },
                }
            )
            fallbacks.append({ModelAlias.FAST.value: [ModelAlias.LOCAL.value]})
        elif has_openrouter and s.openrouter_api_key is not None:
            entries.append(
                {
                    "model_name": ModelAlias.FAST.value,
                    "litellm_params": {
                        "model": s.openrouter_free_model,
                        "api_key": s.openrouter_api_key.get_secret_value(),
                        "timeout": s.request_timeout_seconds,
                    },
                }
            )
            fallbacks.append({ModelAlias.FAST.value: [ModelAlias.LOCAL.value]})
        else:
            entries.append(self._local_entry(ModelAlias.FAST))

        return entries, fallbacks

    def _build_router(self) -> Router:
        return Router(
            model_list=self._model_list,
            fallbacks=self._fallbacks,
            num_retries=self.settings.num_retries,
            cooldown_time=self.settings.cooldown_seconds,
            allowed_fails=1,
            timeout=self.settings.request_timeout_seconds,
        )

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
        for entry in self._model_list:
            if entry["model_name"] == alias.value:
                return str(entry["litellm_params"]["model"])
        return self.settings.local_primary_model

    async def _invoke_router(
        self,
        alias: ModelAlias,
        payload_messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int | None,
        json_mode: bool,
    ) -> Any:
        kwargs: dict[str, Any] = {
            "model": alias.value,
            "messages": payload_messages,
            "temperature": temperature,
        }
        if max_tokens is not None:
            kwargs["max_tokens"] = max_tokens
        if json_mode:
            kwargs["response_format"] = {"type": "json_object"}

        primary_model = self._primary_model_for_alias(alias)
        is_local = primary_model.startswith("ollama/")

        if is_local:
            async with self._local_semaphore:
                return await self._router.acompletion(**kwargs)
        return await self._router.acompletion(**kwargs)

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

        expected_primary = self._primary_model_for_alias(effective_alias)
        start = time.perf_counter()
        structured_retries = 0
        last_validation_error: str | None = None
        total_prompt_tokens = 0
        total_completion_tokens = 0

        max_attempts = 1 + (self.settings.structured_output_retries if response_model else 0)

        for attempt in range(max_attempts):
            try:
                raw = await self._invoke_router(
                    alias=effective_alias,
                    payload_messages=payload,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    json_mode=response_model is not None,
                )
            except Exception as exc:
                raise LLMGatewayError(
                    f"LLM call failed for alias '{effective_alias.value}': {exc}"
                ) from exc

            content = (raw.choices[0].message.content or "").strip()
            actual_model = str(getattr(raw, "model", expected_primary) or expected_primary)
            usage_obj = getattr(raw, "usage", None)
            p_tok = int(getattr(usage_obj, "prompt_tokens", 0) or 0)
            c_tok = int(getattr(usage_obj, "completion_tokens", 0) or 0)
            total_prompt_tokens += p_tok
            total_completion_tokens += c_tok

            if response_model is None:
                elapsed_ms = int((time.perf_counter() - start) * 1000)
                return LLMResponse(
                    content=content,
                    parsed=None,
                    requested_alias=alias,
                    effective_alias=effective_alias,
                    provider=_infer_provider(actual_model),
                    model=actual_model,
                    usage=TokenUsage(
                        prompt_tokens=total_prompt_tokens,
                        completion_tokens=total_completion_tokens,
                        total_tokens=total_prompt_tokens + total_completion_tokens,
                    ),
                    latency_ms=elapsed_ms,
                    fallback_used=actual_model != expected_primary,
                    structured_retries=0,
                )

            try:
                extracted = extract_json_payload(content)
                parsed = response_model.model_validate_json(extracted)
                elapsed_ms = int((time.perf_counter() - start) * 1000)
                return LLMResponse[T](
                    content=content,
                    parsed=parsed,
                    requested_alias=alias,
                    effective_alias=effective_alias,
                    provider=_infer_provider(actual_model),
                    model=actual_model,
                    usage=TokenUsage(
                        prompt_tokens=total_prompt_tokens,
                        completion_tokens=total_completion_tokens,
                        total_tokens=total_prompt_tokens + total_completion_tokens,
                    ),
                    latency_ms=elapsed_ms,
                    fallback_used=actual_model != expected_primary,
                    structured_retries=structured_retries,
                )
            except (ValidationError, ValueError) as exc:
                last_validation_error = str(exc)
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

        raise LLMGatewayError(
            f"Structured output validation failed after {max_attempts} attempts: "
            f"{last_validation_error}"
        )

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
                models=[s.openrouter_free_model],
                notes="Optional free fallback (50 RPD on $0 accounts)",
            ),
            ProviderStatus(
                provider="ollama",
                configured=True,
                reachable=ollama_ok,
                models=ollama_models or [s.local_primary_model],
                notes=f"CPU-first local inference at {s.ollama_api_base}",
            ),
        ]
