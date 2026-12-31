"""ProjectRepository protocol and Phase 1 in-memory implementation."""

from __future__ import annotations

import threading
from typing import Protocol, runtime_checkable

from ai_factory.api.schemas import ProjectResponse


@runtime_checkable
class ProjectRepository(Protocol):
    """Storage protocol for projects (swapped for PostgreSQL in Phase 2)."""

    async def list(self, *, include_archived: bool = False) -> list[ProjectResponse]: ...

    async def get_by_id(self, project_id: str) -> ProjectResponse | None: ...

    async def get_by_slug(self, slug: str) -> ProjectResponse | None: ...

    async def save(self, project: ProjectResponse) -> ProjectResponse: ...


class InMemoryProjectRepository:
    """Thread-safe in-memory project store used during Phase 1."""

    def __init__(self, initial_projects: list[ProjectResponse] | None = None) -> None:
        self._lock = threading.Lock()
        self._by_id: dict[str, ProjectResponse] = {}
        self._id_by_slug: dict[str, str] = {}
        for project in initial_projects or []:
            self._by_id[project.id] = project
            self._id_by_slug[project.slug] = project.id

    async def list(self, *, include_archived: bool = False) -> list[ProjectResponse]:
        with self._lock:
            items = list(self._by_id.values())
        if not include_archived:
            items = [item for item in items if item.status != "archived"]
        return sorted(items, key=lambda item: item.created_at, reverse=True)

    async def get_by_id(self, project_id: str) -> ProjectResponse | None:
        with self._lock:
            return self._by_id.get(project_id)

    async def get_by_slug(self, slug: str) -> ProjectResponse | None:
        with self._lock:
            project_id = self._id_by_slug.get(slug)
            if project_id is None:
                return None
            return self._by_id.get(project_id)

    async def save(self, project: ProjectResponse) -> ProjectResponse:
        with self._lock:
            self._by_id[project.id] = project
            self._id_by_slug[project.slug] = project.id
        return project
