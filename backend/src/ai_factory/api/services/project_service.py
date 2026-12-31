"""Business logic for project lifecycle and jailed workspace coordination."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from ai_factory.api.errors import ConflictError, NotFoundError
from ai_factory.api.repositories.project_repository import ProjectRepository
from ai_factory.api.schemas import ProjectCreate, ProjectResponse, ProjectUpdate
from ai_factory.api.services.workspace_manager import WorkspaceManager
from ai_factory.config import LLMMode


class ProjectService:
    """Coordinate ProjectRepository state with path-jailed WorkspaceManager directories."""

    def __init__(
        self,
        *,
        repository: ProjectRepository,
        workspace_manager: WorkspaceManager,
        default_llm_mode: LLMMode = LLMMode.CLOUD_FREE,
    ) -> None:
        self._repository = repository
        self._workspace_manager = workspace_manager
        self._default_llm_mode = default_llm_mode

    async def list_projects(self, *, include_archived: bool = False) -> list[ProjectResponse]:
        return await self._repository.list(include_archived=include_archived)

    async def get_project(self, project_id: str) -> ProjectResponse:
        project = await self._repository.get_by_id(project_id)
        if project is None:
            raise NotFoundError(f"Project '{project_id}' was not found.")
        return project

    async def create_project(self, payload: ProjectCreate) -> ProjectResponse:
        slug = self._workspace_manager.validate_and_normalize_slug(
            name=payload.name,
            slug=payload.slug,
        )
        existing = await self._repository.get_by_slug(slug)
        if existing is not None:
            raise ConflictError(f"A project with workspace slug '{slug}' already exists.")

        workspace_dir = self._workspace_manager.resolve_workspace_dir(slug)
        now = datetime.now(UTC)
        project = ProjectResponse(
            id=str(uuid.uuid4()),
            name=payload.name.strip(),
            slug=slug,
            description=payload.description.strip(),
            target_stack=payload.target_stack,
            llm_mode=payload.llm_mode or self._default_llm_mode,
            status="active",
            workspace_path=workspace_dir.name,
            created_at=now,
            updated_at=now,
            archived_at=None,
        )
        self._workspace_manager.create_workspace(project)
        return await self._repository.save(project)

    async def update_project(self, project_id: str, payload: ProjectUpdate) -> ProjectResponse:
        existing = await self.get_project(project_id)
        updates: dict[str, object] = {}

        if payload.name is not None:
            # Validate name does not introduce traversal tokens
            self._workspace_manager.validate_and_normalize_slug(
                name=payload.name, slug=existing.slug
            )
            updates["name"] = payload.name.strip()
        if payload.description is not None:
            updates["description"] = payload.description.strip()
        if payload.target_stack is not None:
            updates["target_stack"] = payload.target_stack
        if payload.llm_mode is not None:
            updates["llm_mode"] = payload.llm_mode
        if payload.status is not None:
            updates["status"] = payload.status
            if payload.status == "archived":
                updates["archived_at"] = existing.archived_at or datetime.now(UTC)
            else:
                updates["archived_at"] = None

        if not updates:
            return existing

        updates["updated_at"] = datetime.now(UTC)
        updated = existing.model_copy(update=updates)
        self._workspace_manager.write_metadata(updated)
        return await self._repository.save(updated)

    async def archive_project(self, project_id: str) -> ProjectResponse:
        existing = await self.get_project(project_id)
        archived = self._workspace_manager.archive_workspace(existing)
        return await self._repository.save(archived)
