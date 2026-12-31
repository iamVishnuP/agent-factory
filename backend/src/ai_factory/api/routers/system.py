"""System probes (/health, /ready) and LLM Gateway provider status (/api/v1/providers)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends

from ai_factory.api.dependencies import get_gateway, get_settings, get_workspace_manager
from ai_factory.api.schemas import (
    HealthResponse,
    ProviderHealthItem,
    ProvidersResponse,
    ReadinessChecks,
    ReadyResponse,
)
from ai_factory.api.services.workspace_manager import WorkspaceManager
from ai_factory.config import LLMMode, Settings
from ai_factory.llm.gateway import LLMGateway
from ai_factory.llm.schemas import ModelAlias
from ai_factory.llm.usage import ProviderUsageSummary

system_router = APIRouter(tags=["system"])
providers_router = APIRouter(prefix="/api/v1", tags=["providers"])


@system_router.get("/health", response_model=HealthResponse, summary="Liveness probe")
async def health() -> HealthResponse:
    """Return lightweight process liveness status without external I/O."""
    return HealthResponse(timestamp=datetime.now(UTC))


@system_router.get("/ready", response_model=ReadyResponse, summary="Readiness probe")
async def ready(
    settings: Annotated[Settings, Depends(get_settings)],
    gateway: Annotated[LLMGateway, Depends(get_gateway)],
    workspace_manager: Annotated[WorkspaceManager, Depends(get_workspace_manager)],
) -> ReadyResponse:
    """Verify workspace writability and local Ollama reachability."""
    ollama_ok, ollama_models = await gateway.check_ollama_health()
    workspaces_ok = workspace_manager.is_writable()

    configured_cloud: list[str] = []
    if settings.has_key(settings.gemini_api_key):
        configured_cloud.append("gemini")
    if settings.has_key(settings.groq_api_key):
        configured_cloud.append("groq")
    if settings.has_key(settings.openrouter_api_key):
        configured_cloud.append("openrouter")

    llm_ready = (
        ollama_ok
        if settings.llm_mode == LLMMode.LOCAL_ONLY
        else (ollama_ok or bool(configured_cloud))
    )
    is_ready = workspaces_ok and llm_ready

    return ReadyResponse(
        status="ready" if is_ready else "degraded",
        ready=is_ready,
        llm_mode=settings.llm_mode,
        checks=ReadinessChecks(
            ollama_reachable=ollama_ok,
            ollama_models=ollama_models,
            workspaces_dir_writable=workspaces_ok,
            configured_cloud_providers=configured_cloud,
        ),
        timestamp=datetime.now(UTC),
    )


@providers_router.get(
    "/providers",
    response_model=ProvidersResponse,
    summary="List LLM provider health, cooldowns, and usage",
)
async def list_providers(
    settings: Annotated[Settings, Depends(get_settings)],
    gateway: Annotated[LLMGateway, Depends(get_gateway)],
) -> ProvidersResponse:
    """Surface live LLMGateway ProviderStatus, active cooldowns, and usage telemetry."""
    statuses = await gateway.provider_statuses()
    cooldowns = gateway.cooldown_snapshot()
    usage = gateway.usage_summary()

    routing_aliases: dict[str, list[str]] = {}
    aliases_by_provider: dict[str, list[str]] = {}
    for alias in ModelAlias:
        chain = gateway.candidate_chain(alias)
        routing_aliases[alias.value] = [target.model for target in chain]
        for target in chain:
            provider_aliases = aliases_by_provider.setdefault(target.provider, [])
            if alias.value not in provider_aliases:
                provider_aliases.append(alias.value)

    items: list[ProviderHealthItem] = []
    for st in statuses:
        provider_cooldown = 0.0
        for model_name, remaining in cooldowns.items():
            if model_name.startswith(f"{st.provider}/") or model_name in st.models:
                provider_cooldown = max(provider_cooldown, remaining)

        available = st.configured and (st.reachable is not False) and provider_cooldown <= 0.0
        provider_usage = usage.by_provider.get(
            st.provider,
            ProviderUsageSummary(provider=st.provider),
        )
        items.append(
            ProviderHealthItem(
                provider=st.provider,
                configured=st.configured,
                reachable=st.reachable,
                available=available,
                models=st.models,
                aliases=aliases_by_provider.get(st.provider, []),
                cooldown_remaining_seconds=round(provider_cooldown, 2),
                notes=st.notes,
                usage=provider_usage,
            )
        )

    return ProvidersResponse(
        llm_mode=settings.llm_mode,
        providers=items,
        routing_aliases=routing_aliases,
        usage_summary=usage,
    )
