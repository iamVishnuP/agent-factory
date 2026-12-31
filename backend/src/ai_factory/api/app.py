"""FastAPI application factory with lifespan wiring, CORS, middleware, and routers."""

from __future__ import annotations

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ai_factory.api.errors import register_exception_handlers
from ai_factory.api.middleware import RequestIdAndLoggingMiddleware
from ai_factory.api.repositories.project_repository import (
    InMemoryProjectRepository,
    ProjectRepository,
)
from ai_factory.api.routers.projects import projects_router
from ai_factory.api.routers.system import providers_router, system_router
from ai_factory.api.services.project_service import ProjectService
from ai_factory.api.services.workspace_manager import WorkspaceManager
from ai_factory.config import Settings, load_settings
from ai_factory.llm.gateway import LLMGateway
from ai_factory.logging_config import SecretRedactingFilter, configure_logging


def create_app(
    *,
    settings: Settings | None = None,
    gateway: LLMGateway | None = None,
    workspace_manager: WorkspaceManager | None = None,
    project_repository: ProjectRepository | None = None,
) -> FastAPI:
    """Create and configure the AI-AGENT-SYSTEM FastAPI control plane."""
    resolved_settings = settings or load_settings()

    def _wire_state(target_app: FastAPI) -> None:
        if getattr(target_app.state, "_initialized", False):
            return
        secrets = resolved_settings.secret_values()
        if not logging.getLogger().handlers:
            configure_logging(level=resolved_settings.log_level, secrets=secrets)
        api_logger = logging.getLogger("ai_factory.api")
        api_logger.filters = [
            f for f in api_logger.filters if not isinstance(f, SecretRedactingFilter)
        ]
        api_logger.addFilter(SecretRedactingFilter(secrets))
        resolved_gateway = gateway or LLMGateway(resolved_settings)
        resolved_workspace_manager = workspace_manager or WorkspaceManager(
            resolved_settings.workspaces_dir
        )
        if project_repository is not None:
            resolved_repo = project_repository
        else:
            existing_projects = resolved_workspace_manager.load_all_metadata()
            resolved_repo = InMemoryProjectRepository(initial_projects=existing_projects)

        resolved_service = ProjectService(
            repository=resolved_repo,
            workspace_manager=resolved_workspace_manager,
            default_llm_mode=resolved_settings.llm_mode,
        )

        target_app.state.settings = resolved_settings
        target_app.state.gateway = resolved_gateway
        target_app.state.workspace_manager = resolved_workspace_manager
        target_app.state.project_repository = resolved_repo
        target_app.state.project_service = resolved_service
        target_app.state._initialized = True

    @asynccontextmanager
    async def lifespan(target_app: FastAPI) -> AsyncIterator[None]:
        _wire_state(target_app)
        yield

    app = FastAPI(
        title="AI-AGENT-SYSTEM Control Plane",
        version="0.1.0",
        description="Provider-independent Multi-Agent AI Software Factory HTTP Control Plane.",
        lifespan=lifespan,
    )

    # Wire state eagerly so ASGI transports without lifespan triggers also work cleanly
    _wire_state(app)

    app.add_middleware(RequestIdAndLoggingMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(resolved_settings.api_cors_origins),
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
    )

    register_exception_handlers(app)

    app.include_router(system_router)
    app.include_router(providers_router)
    app.include_router(projects_router)

    return app
