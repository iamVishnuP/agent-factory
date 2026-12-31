"""FastAPI dependency providers pulling singleton services from app.state."""

from __future__ import annotations

from typing import TYPE_CHECKING

from fastapi import Request

from ai_factory.config import Settings
from ai_factory.llm.gateway import LLMGateway

if TYPE_CHECKING:
    from ai_factory.api.services.project_service import ProjectService
    from ai_factory.api.services.workspace_manager import WorkspaceManager


def get_settings(request: Request) -> Settings:
    """Return the application Settings instance wired on app.state."""
    return request.app.state.settings


def get_gateway(request: Request) -> LLMGateway:
    """Return the singleton LLMGateway instance wired on app.state."""
    return request.app.state.gateway


def get_workspace_manager(request: Request) -> WorkspaceManager:
    """Return the WorkspaceManager service wired on app.state."""
    return request.app.state.workspace_manager


def get_project_service(request: Request) -> ProjectService:
    """Return the ProjectService wired on app.state."""
    return request.app.state.project_service
