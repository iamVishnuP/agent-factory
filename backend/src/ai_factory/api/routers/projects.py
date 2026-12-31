"""Projects CRUD routes under /api/v1/projects."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query, status

from ai_factory.api.dependencies import get_project_service
from ai_factory.api.schemas import (
    ProblemDetail,
    ProjectCreate,
    ProjectListResponse,
    ProjectResponse,
    ProjectUpdate,
)
from ai_factory.api.services.project_service import ProjectService

projects_router = APIRouter(prefix="/api/v1/projects", tags=["projects"])

_PROBLEM_RESPONSES = {
    404: {"model": ProblemDetail, "content": {"application/problem+json": {}}},
    409: {"model": ProblemDetail, "content": {"application/problem+json": {}}},
    422: {"model": ProblemDetail, "content": {"application/problem+json": {}}},
}


@projects_router.get(
    "",
    response_model=ProjectListResponse,
    summary="List projects",
)
async def list_projects(
    service: Annotated[ProjectService, Depends(get_project_service)],
    include_archived: bool = Query(default=False, description="Include archived projects."),
) -> ProjectListResponse:
    items = await service.list_projects(include_archived=include_archived)
    return ProjectListResponse(items=items, total=len(items))


@projects_router.post(
    "",
    response_model=ProjectResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: _PROBLEM_RESPONSES[409], 422: _PROBLEM_RESPONSES[422]},
    summary="Create a project and jailed workspace directory",
)
async def create_project(
    payload: ProjectCreate,
    service: Annotated[ProjectService, Depends(get_project_service)],
) -> ProjectResponse:
    return await service.create_project(payload)


@projects_router.get(
    "/{project_id}",
    response_model=ProjectResponse,
    responses={404: _PROBLEM_RESPONSES[404]},
    summary="Get project details by ID",
)
async def get_project(
    project_id: str,
    service: Annotated[ProjectService, Depends(get_project_service)],
) -> ProjectResponse:
    return await service.get_project(project_id)


@projects_router.patch(
    "/{project_id}",
    response_model=ProjectResponse,
    responses={404: _PROBLEM_RESPONSES[404], 422: _PROBLEM_RESPONSES[422]},
    summary="Update project metadata",
)
async def update_project(
    project_id: str,
    payload: ProjectUpdate,
    service: Annotated[ProjectService, Depends(get_project_service)],
) -> ProjectResponse:
    return await service.update_project(project_id, payload)


@projects_router.delete(
    "/{project_id}",
    response_model=ProjectResponse,
    responses={404: _PROBLEM_RESPONSES[404]},
    summary="Archive a project and mark its workspace archived",
)
async def archive_project(
    project_id: str,
    service: Annotated[ProjectService, Depends(get_project_service)],
) -> ProjectResponse:
    return await service.archive_project(project_id)
