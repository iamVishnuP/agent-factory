"""Path-jailed project workspace management with atomic project.json persistence."""

from __future__ import annotations

import os
import re
import uuid
from datetime import UTC, datetime
from pathlib import Path

from ai_factory.api.errors import InvalidWorkspaceError
from ai_factory.api.schemas import ProjectResponse

_SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
_TRAVERSAL_RE = re.compile(r"(?:\.\.|/|\\|\x00)")
_NON_SLUG_CHARS_RE = re.compile(r"[^a-z0-9]+")
_WINDOWS_RESERVED_NAMES = frozenset(
    {
        "con",
        "prn",
        "aux",
        "nul",
        *(f"com{i}" for i in range(1, 10)),
        *(f"lpt{i}" for i in range(1, 10)),
    }
)


class WorkspaceManager:
    """Manage project directories jailed strictly inside WORKSPACES_DIR."""

    METADATA_FILENAME = "project.json"

    def __init__(self, base_dir: Path) -> None:
        self._base_dir = base_dir.resolve()
        self._base_dir.mkdir(parents=True, exist_ok=True)

    @property
    def base_dir(self) -> Path:
        return self._base_dir

    def is_writable(self) -> bool:
        """Return True if WORKSPACES_DIR exists and allows writing."""
        try:
            self._base_dir.mkdir(parents=True, exist_ok=True)
            probe = self._base_dir / f".probe-{uuid.uuid4().hex}"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return True
        except OSError:
            return False

    def validate_and_normalize_slug(self, *, name: str, slug: str | None = None) -> str:
        """Validate user-supplied name/slug against path traversal and reserved names."""
        if not name.strip():
            raise InvalidWorkspaceError("Project name must not be empty or whitespace-only.")
        if _TRAVERSAL_RE.search(name):
            raise InvalidWorkspaceError(
                "Project name must not contain path traversal or directory separator characters."
            )

        if slug is not None:
            raw_slug = slug.strip()
            if not raw_slug or _TRAVERSAL_RE.search(raw_slug) or ":" in raw_slug:
                raise InvalidWorkspaceError(
                    "Workspace slug contains forbidden path or separator characters."
                )
            normalized = raw_slug.lower()
        else:
            cleaned = _NON_SLUG_CHARS_RE.sub("-", name.strip().lower()).strip("-")
            normalized = cleaned[:63].strip("-")

        if not normalized or not _SLUG_RE.match(normalized):
            raise InvalidWorkspaceError(
                "Workspace slug must be 1–63 lowercase alphanumeric characters or hyphens, "
                "starting and ending with an alphanumeric character."
            )

        if normalized in _WINDOWS_RESERVED_NAMES:
            raise InvalidWorkspaceError(
                f"Workspace slug '{normalized}' is a reserved OS device name."
            )

        return normalized

    def resolve_workspace_dir(self, slug: str) -> Path:
        """Resolve and verify that a workspace directory sits strictly inside WORKSPACES_DIR."""
        if _TRAVERSAL_RE.search(slug) or ":" in slug or not _SLUG_RE.match(slug):
            raise InvalidWorkspaceError("Workspace slug failed path-jailing validation.")

        candidate = (self._base_dir / slug).resolve()
        if candidate == self._base_dir or not candidate.is_relative_to(self._base_dir):
            raise InvalidWorkspaceError("Resolved workspace path escapes WORKSPACES_DIR.")
        if candidate.parent != self._base_dir:
            raise InvalidWorkspaceError("Workspace must be a direct child of WORKSPACES_DIR.")
        return candidate

    def create_workspace(self, project: ProjectResponse) -> Path:
        """Create the jailed workspace directory and atomically write project.json."""
        workspace_dir = self.resolve_workspace_dir(project.slug)
        workspace_dir.mkdir(parents=True, exist_ok=True)
        self.write_metadata(project)
        return workspace_dir

    def write_metadata(self, project: ProjectResponse) -> Path:
        """Atomically persist project.json inside the project's jailed workspace."""
        workspace_dir = self.resolve_workspace_dir(project.slug)
        workspace_dir.mkdir(parents=True, exist_ok=True)
        metadata_path = workspace_dir / self.METADATA_FILENAME
        tmp_path = workspace_dir / f".{self.METADATA_FILENAME}.{uuid.uuid4().hex}.tmp"
        tmp_path.write_text(project.model_dump_json(indent=2) + "\n", encoding="utf-8")
        os.replace(tmp_path, metadata_path)
        return metadata_path

    def archive_workspace(self, project: ProjectResponse) -> ProjectResponse:
        """Mark a project as archived and update its workspace project.json atomically."""
        now = datetime.now(UTC)
        archived = project.model_copy(
            update={
                "status": "archived",
                "updated_at": now,
                "archived_at": project.archived_at or now,
            }
        )
        self.write_metadata(archived)
        return archived

    def load_all_metadata(self) -> list[ProjectResponse]:
        """Discover and load all valid project.json metadata files inside WORKSPACES_DIR."""
        projects: list[ProjectResponse] = []
        if not self._base_dir.exists():
            return projects
        for child in sorted(self._base_dir.iterdir()):
            if not child.is_dir():
                continue
            metadata_path = child / self.METADATA_FILENAME
            if not metadata_path.is_file():
                continue
            try:
                resolved = child.resolve()
                if not resolved.is_relative_to(self._base_dir):
                    continue
                projects.append(
                    ProjectResponse.model_validate_json(metadata_path.read_text(encoding="utf-8"))
                )
            except Exception:
                continue
        return projects
