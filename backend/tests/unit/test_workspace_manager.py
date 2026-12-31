"""Unit tests for WorkspaceManager path jailing, slug normalization, and metadata persistence."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest

from ai_factory.api.errors import InvalidWorkspaceError
from ai_factory.api.schemas import ProjectResponse
from ai_factory.api.services.workspace_manager import WorkspaceManager
from ai_factory.config import LLMMode


def _sample_project(slug: str = "demo-api") -> ProjectResponse:
    now = datetime.now(UTC)
    return ProjectResponse(
        id="00000000-0000-4000-8000-000000000001",
        name="Demo API",
        slug=slug,
        description="Test project",
        target_stack="fastapi",
        llm_mode=LLMMode.CLOUD_FREE,
        status="active",
        workspace_path=slug,
        created_at=now,
        updated_at=now,
        archived_at=None,
    )


def test_slug_normalization_from_name(tmp_path: Path) -> None:
    manager = WorkspaceManager(tmp_path)
    assert manager.validate_and_normalize_slug(name="My FastAPI Service 2.0!") == (
        "my-fastapi-service-2-0"
    )
    assert manager.validate_and_normalize_slug(name="Valid Name", slug="Custom-Slug-1") == (
        "custom-slug-1"
    )


@pytest.mark.parametrize(
    ("name", "slug"),
    [
        ("../escape", None),
        ("foo/bar", None),
        ("foo\\bar", None),
        ("Valid Name", "../escape"),
        ("Valid Name", "..\\escape"),
        ("Valid Name", "nested/dir"),
        ("Valid Name", "C:drive"),
        ("Valid Name", "con"),
        ("Valid Name", "NUL"),
        ("Valid Name", "com1"),
        ("Valid Name", "---"),
        ("!!!", None),
        ("   ", "valid-slug"),
    ],
)
def test_rejects_traversal_and_reserved_names(tmp_path: Path, name: str, slug: str | None) -> None:
    manager = WorkspaceManager(tmp_path)
    with pytest.raises(InvalidWorkspaceError):
        manager.validate_and_normalize_slug(name=name, slug=slug)


def test_create_load_and_archive_workspace(tmp_path: Path) -> None:
    manager = WorkspaceManager(tmp_path)
    project = _sample_project("alpha-service")

    workspace_dir = manager.create_workspace(project)
    assert workspace_dir.parent == tmp_path.resolve()
    assert (workspace_dir / "project.json").is_file()

    loaded = manager.load_all_metadata()
    assert len(loaded) == 1
    assert loaded[0].slug == "alpha-service"
    assert loaded[0].status == "active"

    archived = manager.archive_workspace(project)
    assert archived.status == "archived"
    assert archived.archived_at is not None

    reloaded = manager.load_all_metadata()
    assert reloaded[0].status == "archived"
    assert reloaded[0].archived_at is not None


def test_is_writable_returns_true_for_temp_dir(tmp_path: Path) -> None:
    manager = WorkspaceManager(tmp_path)
    assert manager.is_writable() is True
