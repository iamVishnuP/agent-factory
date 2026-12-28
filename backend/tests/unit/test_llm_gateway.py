"""Automated Phase 0 unit tests for Config, Secret Redaction, and LLMGateway."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest
from pydantic import BaseModel, Field

from ai_factory.config import LLMMode, Settings
from ai_factory.llm.gateway import (
    LLMGateway,
    LLMGatewayError,
    estimate_tokens,
    extract_json_payload,
)
from ai_factory.llm.schemas import ChatMessage, ModelAlias
from ai_factory.logging_config import redact_secrets


class SampleSpec(BaseModel):
    project_name: str
    endpoints: list[str] = Field(min_length=1)


def _fake_completion(
    content: str,
    model: str,
    prompt_tokens: int = 20,
    completion_tokens: int = 10,
):
    return SimpleNamespace(
        model=model,
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
        usage=SimpleNamespace(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        ),
    )


class FakeRouter:
    """Deterministic async mock replacing litellm.Router in unit tests."""

    def __init__(self, responses: list[Any]) -> None:
        self._responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    async def acompletion(self, **kwargs: Any) -> Any:
        self.calls.append(kwargs)
        next_item = self._responses.pop(0)
        if isinstance(next_item, Exception):
            raise next_item
        return next_item


def test_secret_redaction_scrubs_keys() -> None:
    text = "Using key AIzaSyDummyKey123456789012345 and gsk_1234567890abcdefghijklmnop"
    cleaned = redact_secrets(text, extra_secrets=["my-custom-secret"])
    assert "AIzaSy" not in cleaned
    assert "gsk_" not in cleaned
    assert "[REDACTED]" in cleaned


def test_local_only_mode_forces_local_alias() -> None:
    settings = Settings(
        _env_file=None,
        LLM_MODE=LLMMode.LOCAL_ONLY,
        GEMINI_API_KEY="AIzaSyDummyTestKey1234567890123",
    )
    gw = LLMGateway(settings, router=FakeRouter([]))
    msg = [ChatMessage(role="user", content="hello")]
    assert gw.resolve_effective_alias(ModelAlias.REASONING, msg) == ModelAlias.LOCAL
    assert gw.resolve_effective_alias(ModelAlias.FAST, msg) == ModelAlias.LOCAL


def test_groq_token_guard_promotes_large_fast_prompt_to_coder() -> None:
    settings = Settings(
        _env_file=None,
        LLM_MODE=LLMMode.CLOUD_FREE,
        GEMINI_API_KEY="AIzaSyDummyTestKey1234567890123",
        GROQ_API_KEY="gsk_dummykey12345678901234567890",
        LLM_GROQ_MAX_PROMPT_TOKENS=600,
    )
    gw = LLMGateway(settings, router=FakeRouter([]))
    small = [ChatMessage(role="user", content="short prompt")]
    large = [ChatMessage(role="user", content="x" * 3500)]

    assert estimate_tokens(large) > 600
    assert gw.resolve_effective_alias(ModelAlias.FAST, small) == ModelAlias.FAST
    assert gw.resolve_effective_alias(ModelAlias.FAST, large) == ModelAlias.CODER


def test_routing_table_includes_fallbacks_when_cloud_keys_set() -> None:
    settings = Settings(
        _env_file=None,
        LLM_MODE=LLMMode.CLOUD_FREE,
        GEMINI_API_KEY="AIzaSyDummyTestKey1234567890123",
        GROQ_API_KEY="gsk_dummykey12345678901234567890",
        OPENROUTER_API_KEY="sk-or-v1-dummykey1234567890123456",
    )
    gw = LLMGateway(settings, router=FakeRouter([]))
    fb_map = {k: v for item in gw.fallbacks for k, v in item.items()}
    assert fb_map["reasoning"] == ["openrouter_free", "local"]
    assert fb_map["fast"] == ["gemini_fast", "openrouter_free", "local"]
    assert "local" in fb_map["coder"]


@pytest.mark.asyncio
async def test_completion_detects_fallback_provider_used() -> None:
    settings = Settings(
        _env_file=None,
        LLM_MODE=LLMMode.CLOUD_FREE,
        GEMINI_API_KEY="AIzaSyDummyTestKey1234567890123",
    )
    # Primary is gemini/gemini-2.5-flash, router returns fallback ollama model
    fake = FakeRouter([_fake_completion("ok", model="ollama/qwen2.5-coder:3b")])
    gw = LLMGateway(settings, router=fake)

    resp = await gw.complete([ChatMessage(role="user", content="hi")], alias=ModelAlias.CODER)
    assert resp.content == "ok"
    assert resp.provider == "ollama"
    assert resp.fallback_used is True
    assert resp.usage.total_tokens == 30


@pytest.mark.asyncio
async def test_structured_output_extracts_fenced_json() -> None:
    settings = Settings(_env_file=None, LLM_MODE=LLMMode.LOCAL_ONLY)
    fenced = '```json\n{"project_name": "todo_api", "endpoints": ["/todos"]}\n```'
    fake = FakeRouter([_fake_completion(fenced, model="ollama/qwen2.5-coder:3b")])
    gw = LLMGateway(settings, router=fake)

    resp = await gw.complete(
        [ChatMessage(role="user", content="make spec")],
        alias=ModelAlias.LOCAL,
        response_model=SampleSpec,
    )
    assert resp.parsed is not None
    assert resp.parsed.project_name == "todo_api"
    assert resp.structured_retries == 0


@pytest.mark.asyncio
async def test_structured_output_retries_on_validation_error() -> None:
    settings = Settings(
        _env_file=None,
        LLM_MODE=LLMMode.LOCAL_ONLY,
        LLM_STRUCTURED_OUTPUT_RETRIES=2,
    )
    # First response missing required `endpoints`, second response valid
    bad = _fake_completion('{"project_name": "todo_api"}', model="ollama/qwen2.5-coder:3b")
    good = _fake_completion(
        '{"project_name": "todo_api", "endpoints": ["/health"]}',
        model="ollama/qwen2.5-coder:3b",
    )
    fake = FakeRouter([bad, good])
    gw = LLMGateway(settings, router=fake)

    resp = await gw.complete(
        [ChatMessage(role="user", content="make spec")],
        alias=ModelAlias.LOCAL,
        response_model=SampleSpec,
    )
    assert resp.parsed is not None
    assert resp.parsed.endpoints == ["/health"]
    assert resp.structured_retries == 1
    assert len(fake.calls) == 2


@pytest.mark.asyncio
async def test_structured_output_raises_after_exhausting_retries() -> None:
    settings = Settings(
        _env_file=None,
        LLM_MODE=LLMMode.LOCAL_ONLY,
        LLM_STRUCTURED_OUTPUT_RETRIES=1,
    )
    fake = FakeRouter(
        [
            _fake_completion("not json", model="ollama/qwen2.5-coder:3b"),
            _fake_completion("still not json", model="ollama/qwen2.5-coder:3b"),
        ]
    )
    gw = LLMGateway(settings, router=fake)

    with pytest.raises(LLMGatewayError, match="Structured output validation failed"):
        await gw.complete(
            [ChatMessage(role="user", content="make spec")],
            alias=ModelAlias.LOCAL,
            response_model=SampleSpec,
        )


def test_extract_json_payload_handles_prose_wrapper() -> None:
    raw = 'Here is your JSON:\n{"a": 1, "b": "ok"}\nHope this helps!'
    assert extract_json_payload(raw) == '{"a": 1, "b": "ok"}'
