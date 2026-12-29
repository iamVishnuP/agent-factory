"""Deterministic offline coverage for Phase 0.1 gateway resilience."""

from __future__ import annotations

import asyncio
from collections import deque
from types import SimpleNamespace
from typing import Any

import pytest

from ai_factory.config import LLMMode, Settings
from ai_factory.llm.gateway import LLMGateway, LLMGatewayError
from ai_factory.llm.schemas import ChatMessage, ModelAlias
from ai_factory.llm.usage import UsageTracker

GEMINI = "AIzaSyDummyTestKey1234567890123"
GROQ = "gsk_dummykey12345678901234567890"
OPENROUTER = "sk-or-v1-dummykey1234567890123456"


class StatusError(Exception):
    def __init__(self, status_code: int, text: str = "provider failed") -> None:
        super().__init__(text)
        self.status_code = status_code


class FakeClock:
    def __init__(self, now: float = 100.0) -> None:
        self.now = now

    def __call__(self) -> float:
        return self.now


async def no_sleep(_seconds: float) -> None:
    return None


def settings(**overrides: Any) -> Settings:
    values: dict[str, Any] = {
        "_env_file": None,
        "LLM_MODE": LLMMode.CLOUD_FREE,
        "GEMINI_API_KEY": GEMINI,
        "GROQ_API_KEY": GROQ,
        "OPENROUTER_API_KEY": OPENROUTER,
        "LLM_NUM_RETRIES": 1,
        "LLM_COOLDOWN_SECONDS": 60,
        "LLM_REQUEST_TIMEOUT_SECONDS": 0.1,
    }
    values.update(overrides)
    return Settings(**values)


def completion(model: str, content: str = "ok", usage: Any = None) -> Any:
    return SimpleNamespace(
        model=model,
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
        usage=usage,
    )


class ScriptedRouter:
    def __init__(self, scripts: dict[str, list[Any]] | None = None) -> None:
        self.scripts = {name: deque(items) for name, items in (scripts or {}).items()}
        self.calls: list[str] = []
        self.active_local = 0
        self.peak_local = 0
        self.local_gate: asyncio.Event | None = None

    async def acompletion(self, **kwargs: Any) -> Any:
        target = kwargs["model"]
        self.calls.append(target)
        item = self.scripts[target].popleft()
        if target == "local":
            self.active_local += 1
            self.peak_local = max(self.peak_local, self.active_local)
        try:
            if callable(item):
                item = item()
            if asyncio.iscoroutine(item):
                item = await item
            if isinstance(item, BaseException):
                raise item
            return item
        finally:
            if target == "local":
                self.active_local -= 1


def msg(text: str = "hello") -> list[ChatMessage]:
    return [ChatMessage(role="user", content=text)]


def make_gateway(router: ScriptedRouter, **kwargs: Any) -> tuple[LLMGateway, FakeClock]:
    clock = kwargs.pop("clock", FakeClock())
    gateway = LLMGateway(settings(**kwargs), router=router, clock=clock, sleep=no_sleep)
    return gateway, clock


@pytest.mark.asyncio
@pytest.mark.parametrize("alias", [ModelAlias.LOCAL])
async def test_direct_local_calls_are_serialized(alias: ModelAlias) -> None:
    async def delayed() -> Any:
        await asyncio.sleep(0)
        return completion("ollama/qwen2.5-coder:3b")

    router = ScriptedRouter({"local": [delayed for _ in range(4)]})
    gateway, _ = make_gateway(router, **{"LLM_LOCAL_MAX_CONCURRENCY": 1})
    await asyncio.gather(*(gateway.complete(msg(), alias=alias) for _ in range(4)))
    assert router.peak_local == 1


@pytest.mark.asyncio
async def test_cloud_to_local_fallback_calls_are_serialized() -> None:
    async def delayed_local() -> Any:
        await asyncio.sleep(0)
        return completion("ollama/qwen2.5-coder:3b")

    router = ScriptedRouter(
        {
            "coder": [StatusError(429) for _ in range(4)],
            "fast": [StatusError(429) for _ in range(4)],
            "openrouter_free": [StatusError(429) for _ in range(4)],
            "local": [delayed_local for _ in range(4)],
        }
    )
    gateway, _ = make_gateway(router, **{"LLM_LOCAL_MAX_CONCURRENCY": 1})
    await asyncio.gather(*(gateway.complete(msg(), alias=ModelAlias.CODER) for _ in range(4)))
    assert router.calls.count("local") == 4
    assert router.peak_local == 1


@pytest.mark.asyncio
async def test_cloud_targets_run_while_local_semaphore_is_held() -> None:
    local_started = asyncio.Event()
    release_local = asyncio.Event()

    async def slow_local() -> Any:
        local_started.set()
        await release_local.wait()
        return completion("ollama/qwen2.5-coder:3b")

    router = ScriptedRouter(
        {
            "local": [slow_local],
            "coder": [completion("gemini-2.5-flash") for _ in range(3)],
        }
    )
    gateway, _ = make_gateway(router)
    local_task = asyncio.create_task(gateway.complete(msg(), alias=ModelAlias.LOCAL))
    await local_started.wait()
    cloud_results = await asyncio.wait_for(
        asyncio.gather(*(gateway.complete(msg(), alias=ModelAlias.CODER) for _ in range(3))),
        timeout=0.2,
    )
    assert len(cloud_results) == 3
    release_local.set()
    await local_task


@pytest.mark.asyncio
async def test_local_semaphore_releases_before_retry_sleep_and_after_error() -> None:
    router = ScriptedRouter(
        {
            "local": [
                TimeoutError("retry me"),
                completion("ollama/qwen2.5-coder:3b"),
                StatusError(400),
                completion("ollama/qwen2.5-coder:3b"),
            ]
        }
    )
    gateway = LLMGateway(
        settings(LLM_MODE=LLMMode.LOCAL_ONLY),
        router=router,
        sleep=lambda _delay: no_sleep(_delay),
    )

    # The mock router's active count drops in its finally block before the injected backoff.
    async def check_released(_delay: float) -> None:
        assert router.active_local == 0

    gateway._sleep = check_released
    recovered = await gateway.complete(msg(), alias=ModelAlias.LOCAL)
    assert recovered.retry_count == 1
    with pytest.raises(LLMGatewayError):
        await gateway.complete(msg(), alias=ModelAlias.LOCAL)
    # A further dispatch proves the semaphore was released when the prior call raised.
    await gateway.complete(msg(), alias=ModelAlias.LOCAL)
    assert router.peak_local == 1


@pytest.mark.asyncio
async def test_429_immediate_fallback_no_retry_and_cooldown() -> None:
    router = ScriptedRouter(
        {"coder": [StatusError(429)], "fast": [completion("groq/llama-3.3-70b-versatile")]}
    )
    gateway, clock = make_gateway(router)
    response = await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls == ["coder", "fast"]
    assert response.retry_count == 0 and response.fallback_used
    assert gateway.get_cooldown_remaining("coder") == 60
    assert clock() == 100


@pytest.mark.asyncio
async def test_500_retries_exactly_configured_then_falls_back() -> None:
    router = ScriptedRouter(
        {
            "coder": [StatusError(500), StatusError(500)],
            "fast": [completion("groq/llama-3.3-70b-versatile")],
        }
    )
    gateway, _ = make_gateway(router)
    response = await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls == ["coder", "coder", "fast"]
    assert response.retry_count == 1
    assert gateway.is_in_cooldown("coder")


@pytest.mark.asyncio
async def test_transient_500_recovers_without_cooldown() -> None:
    router = ScriptedRouter({"coder": [StatusError(500), completion("gemini/gemini-2.5-flash")]})
    gateway, _ = make_gateway(router)
    response = await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert response.retry_count == 1 and not response.fallback_used
    assert not gateway.is_in_cooldown("coder")


@pytest.mark.asyncio
async def test_503_retries_then_follows_declared_order() -> None:
    router = ScriptedRouter(
        {
            "coder": [StatusError(503), StatusError(503)],
            "fast": [StatusError(429)],
            "openrouter_free": [completion("openrouter/provider/model")],
        }
    )
    gateway, _ = make_gateway(
        router, **{"LLM_OPENROUTER_FALLBACK_MODELS": ["provider/model", "other/model"]}
    )
    response = await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls == ["coder", "coder", "fast", "openrouter_free"]
    assert response.fallback_used


@pytest.mark.asyncio
@pytest.mark.parametrize("failure", [TimeoutError("timeout"), "slow"])
async def test_timeouts_retry_and_fall_back(failure: Any) -> None:
    async def too_slow() -> Any:
        await asyncio.sleep(0.2)
        return completion("gemini/gemini-2.5-flash")

    first = too_slow if failure == "slow" else failure
    second = too_slow if failure == "slow" else failure
    router = ScriptedRouter(
        {"coder": [first, second], "fast": [completion("groq/llama-3.3-70b-versatile")]}
    )
    gateway, _ = make_gateway(router)
    response = await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls == ["coder", "coder", "fast"]
    assert response.retry_count == 1 and response.fallback_used


@pytest.mark.asyncio
async def test_fallback_order_for_coder_fast_and_openrouter_models() -> None:
    router = ScriptedRouter()
    gateway, _ = make_gateway(
        router, **{"LLM_OPENROUTER_FALLBACK_MODELS": ["provider/one", "provider/two"]}
    )
    assert [t.target_name for t in gateway.candidate_chain(ModelAlias.CODER)] == [
        "coder",
        "fast",
        "openrouter_free",
        "openrouter_free_1",
        "openrouter_free_2",
        "local",
    ]
    assert [t.target_name for t in gateway.candidate_chain(ModelAlias.FAST)] == [
        "fast",
        "gemini_fast",
        "openrouter_free",
        "openrouter_free_1",
        "openrouter_free_2",
        "local",
    ]


@pytest.mark.asyncio
async def test_multiple_openrouter_models_are_traversed_in_order() -> None:
    router = ScriptedRouter(
        {
            "coder": [StatusError(429)],
            "fast": [StatusError(429)],
            "openrouter_free": [StatusError(429)],
            "openrouter_free_1": [StatusError(429)],
            "openrouter_free_2": [completion("openrouter/provider/two")],
        }
    )
    gateway, _ = make_gateway(
        router,
        **{
            "LLM_NUM_RETRIES": 0,
            "LLM_OPENROUTER_FALLBACK_MODELS": ["provider/one", "provider/two"],
        },
    )
    result = await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls == [
        "coder",
        "fast",
        "openrouter_free",
        "openrouter_free_1",
        "openrouter_free_2",
    ]
    assert result.fallback_used


@pytest.mark.asyncio
async def test_fallback_groq_token_guard_skips_groq_without_cooldown() -> None:
    router = ScriptedRouter(
        {
            "coder": [StatusError(429)],
            "openrouter_free": [completion("openrouter/provider/model")],
        }
    )
    gateway, _ = make_gateway(router, **{"LLM_GROQ_MAX_PROMPT_TOKENS": 512})
    response = await gateway.complete(msg("x" * 10000), alias=ModelAlias.CODER)
    assert router.calls == ["coder", "openrouter_free"]
    assert response.fallback_used and not gateway.is_in_cooldown("fast")


@pytest.mark.asyncio
async def test_exhausted_fallbacks_redact_error_and_record_failure(tmp_path: Any) -> None:
    error = StatusError(
        500,
        "AIzaSyDummyTestKey1234567890123 gsk_dummykey12345678901234567890 "
        "sk-or-v1-dummykey1234567890123456 https://x.test/?key=secretvalue "
        "Authorization: Bearer abcdefghijklmnopqrstuvwxyz",
    )
    router = ScriptedRouter(
        {
            "coder": [error],
            "fast": [StatusError(429)],
            "openrouter_free": [StatusError(503), StatusError(503)],
            "local": [StatusError(500), StatusError(500)],
        }
    )
    tracker = UsageTracker(tmp_path / "usage.jsonl")
    gateway = LLMGateway(
        settings(**{"LLM_NUM_RETRIES": 0}),
        router=router,
        usage_tracker=tracker,
        sleep=no_sleep,
    )
    with pytest.raises(LLMGatewayError) as caught:
        await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert caught.value.failed_targets == ["coder", "fast", "openrouter_free", "local"]
    assert caught.value.__cause__ is None
    for secret in ("AIzaSy", "gsk_", "sk-or-v1-", "secretvalue", "abcdefghijklmnopqrstuvwxyz"):
        assert secret not in str(caught.value)
    row = tracker.records()[0]
    assert not row.success and row.fallback_used and row.error_type
    assert row.retry_count == 0
    assert len(tracker.load_jsonl(tmp_path / "usage.jsonl")) == 1


@pytest.mark.asyncio
async def test_cooldown_skips_primary_then_recovers_after_fake_time() -> None:
    router = ScriptedRouter(
        {
            "coder": [StatusError(429), completion("gemini/gemini-2.5-flash")],
            "fast": [
                completion("groq/llama-3.3-70b-versatile"),
                completion("groq/llama-3.3-70b-versatile"),
            ],
        }
    )
    gateway, clock = make_gateway(router)
    await gateway.complete(msg(), alias=ModelAlias.CODER)
    await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls == ["coder", "fast", "fast"]
    clock.now = 160
    await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls[-1] == "coder"


@pytest.mark.asyncio
async def test_all_targets_cooldown_fails_without_router_call() -> None:
    router = ScriptedRouter()
    gateway, _ = make_gateway(router)
    for target in gateway.candidate_chain(ModelAlias.CODER):
        gateway._cooldowns[target.model] = 200
    with pytest.raises(LLMGatewayError, match="All targets"):
        await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls == []


@pytest.mark.asyncio
async def test_bad_request_fails_fast_without_cooldown_or_fallback() -> None:
    router = ScriptedRouter({"coder": [StatusError(400)]})
    gateway, _ = make_gateway(router)
    with pytest.raises(LLMGatewayError):
        await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert router.calls == ["coder"]
    assert not gateway.is_in_cooldown("coder")


@pytest.mark.asyncio
async def test_provider_and_estimated_usage_and_prefix_stripped_model() -> None:
    router = ScriptedRouter(
        {
            "coder": [
                completion("gemini-2.5-flash"),
                completion(
                    "gemini/gemini-2.5-flash",
                    usage=SimpleNamespace(prompt_tokens=7, completion_tokens=3, total_tokens=10),
                ),
            ]
        }
    )
    gateway, _ = make_gateway(router)
    estimated = await gateway.complete(msg(), alias=ModelAlias.CODER)
    provider = await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert estimated.provider == "gemini" and not estimated.fallback_used
    assert estimated.usage.usage_source == "estimated"
    assert estimated.usage.prompt_tokens is None and estimated.usage.completion_tokens is None
    assert estimated.usage.estimated_total_tokens > 0
    assert provider.usage.usage_source == "provider"
    assert (provider.usage.prompt_tokens, provider.usage.completion_tokens) == (7, 3)


@pytest.mark.asyncio
async def test_usage_records_success_and_failure_counts(tmp_path: Any) -> None:
    router = ScriptedRouter(
        {
            "coder": [StatusError(429)],
            "fast": [
                completion(
                    "groq/llama-3.3-70b-versatile",
                    usage=SimpleNamespace(prompt_tokens=4, completion_tokens=2, total_tokens=6),
                )
            ],
        }
    )
    tracker = UsageTracker(tmp_path / "usage.jsonl")
    gateway = LLMGateway(settings(), router=router, usage_tracker=tracker, sleep=no_sleep)
    result = await gateway.complete(msg(), alias=ModelAlias.CODER)
    assert result.retry_count == 0 and result.fallback_used
    summary = tracker.summary()
    assert summary.total_requests == 1 and summary.success_count == 1
    assert summary.fallback_count == 1 and summary.actual_total_tokens == 6
    assert summary.by_provider["groq"].total_latency_ms >= 0
    assert len(tracker.load_jsonl(tmp_path / "usage.jsonl")) == 1
