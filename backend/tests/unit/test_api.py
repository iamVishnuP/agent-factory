"""Async HTTP tests for the Phase 1 FastAPI control plane via httpx.ASGITransport."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

import httpx
import pytest

from ai_factory.api.app import create_app
from ai_factory.api.errors import PROBLEM_MEDIA_TYPE
from ai_factory.config import LLMMode, Settings
from ai_factory.llm.gateway import LLMGateway


class _FakeGateway(LLMGateway):
    """Deterministic LLMGateway subclass avoiding live Ollama HTTP calls in unit tests."""

    def __init__(self, settings: Settings, *, ollama_ok: bool = True) -> None:
        super().__init__(settings)
        self._ollama_ok = ollama_ok

    async def check_ollama_health(self) -> tuple[bool, list[str]]:
        if self._ollama_ok:
            return True, ["qwen2.5-coder:3b"]
        return False, []


def _build_test_app(tmp_path: Path, *, ollama_ok: bool = True) -> Any:
    settings = Settings(
        _env_file=None,
        LLM_MODE=LLMMode.CLOUD_FREE,
        GEMINI_API_KEY="AIzaSyTestSecretKey1234567890123456",
        WORKSPACES_DIR=tmp_path / "workspaces",
    )
    gateway = _FakeGateway(settings, ollama_ok=ollama_ok)
    return create_app(settings=settings, gateway=gateway)


@pytest.mark.asyncio
async def test_health_and_request_id_header(tmp_path: Path) -> None:
    app = _build_test_app(tmp_path)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["status"] == "ok"
        assert body["service"] == "ai-factory-api"
        assert resp.headers["X-Request-ID"]

        custom = await client.get("/health", headers={"X-Request-ID": "req-custom-123"})
        assert custom.headers["X-Request-ID"] == "req-custom-123"


@pytest.mark.asyncio
async def test_ready_and_providers_endpoints(tmp_path: Path) -> None:
    app = _build_test_app(tmp_path, ollama_ok=True)
    # Seed a cooldown on gemini to verify cooldown reporting
    app.state.gateway._cooldowns["gemini/gemini-2.5-flash"] = app.state.gateway._clock() + 45.0

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        ready_resp = await client.get("/ready")
        assert ready_resp.status_code == 200
        ready_data = ready_resp.json()
        assert ready_data["ready"] is True
        assert ready_data["status"] == "ready"
        assert ready_data["checks"]["ollama_reachable"] is True
        assert ready_data["checks"]["workspaces_dir_writable"] is True

        prov_resp = await client.get("/api/v1/providers")
        assert prov_resp.status_code == 200
        prov_data = prov_resp.json()
        assert prov_data["llm_mode"] == "CLOUD_FREE"
        by_name = {item["provider"]: item for item in prov_data["providers"]}
        assert set(by_name) == {"gemini", "groq", "openrouter", "ollama"}
        assert by_name["gemini"]["configured"] is True
        assert by_name["gemini"]["cooldown_remaining_seconds"] > 0
        assert by_name["gemini"]["available"] is False
        assert by_name["ollama"]["reachable"] is True
        assert by_name["ollama"]["available"] is True
        assert "reasoning" in prov_data["routing_aliases"]


@pytest.mark.asyncio
async def test_cors_allows_localhost_3000(tmp_path: Path) -> None:
    app = _build_test_app(tmp_path)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.options(
            "/api/v1/projects",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert resp.status_code == 200
        assert resp.headers["access-control-allow-origin"] == "http://localhost:3000"


@pytest.mark.asyncio
async def test_projects_crud_and_workspace_jailing(tmp_path: Path) -> None:
    app = _build_test_app(tmp_path)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Initially empty
        empty = await client.get("/api/v1/projects")
        assert empty.status_code == 200
        assert empty.json() == {"items": [], "total": 0}

        # Create project
        created_resp = await client.post(
            "/api/v1/projects",
            json={
                "name": "Billing Service",
                "description": "FastAPI billing microservice",
                "target_stack": "fastapi",
                "llm_mode": "CLOUD_FREE",
            },
        )
        assert created_resp.status_code == 201
        project = created_resp.json()
        assert project["slug"] == "billing-service"
        assert project["status"] == "active"
        workspace_file = tmp_path / "workspaces" / "billing-service" / "project.json"
        assert workspace_file.is_file()

        # Duplicate slug rejected with 409 problem+json
        dup_resp = await client.post(
            "/api/v1/projects",
            json={"name": "Billing Service"},
        )
        assert dup_resp.status_code == 409
        assert dup_resp.headers["content-type"].startswith(PROBLEM_MEDIA_TYPE)
        assert dup_resp.json()["title"] == "Resource Conflict"

        # Get by ID
        fetched = await client.get(f"/api/v1/projects/{project['id']}")
        assert fetched.status_code == 200
        assert fetched.json()["id"] == project["id"]

        # Update
        patched = await client.patch(
            f"/api/v1/projects/{project['id']}",
            json={"description": "Updated description", "llm_mode": "LOCAL_ONLY"},
        )
        assert patched.status_code == 200
        assert patched.json()["description"] == "Updated description"
        assert patched.json()["llm_mode"] == "LOCAL_ONLY"

        # Archive via DELETE
        archived = await client.delete(f"/api/v1/projects/{project['id']}")
        assert archived.status_code == 200
        assert archived.json()["status"] == "archived"
        assert archived.json()["archived_at"] is not None

        # Default list excludes archived; include_archived=true returns it
        active_list = await client.get("/api/v1/projects")
        assert active_list.json()["total"] == 0
        all_list = await client.get("/api/v1/projects", params={"include_archived": "true"})
        assert all_list.json()["total"] == 1


@pytest.mark.asyncio
async def test_problem_json_for_traversal_not_found_and_validation(tmp_path: Path) -> None:
    app = _build_test_app(tmp_path)
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # Path-traversal name rejected with 422 problem+json
        traversal = await client.post(
            "/api/v1/projects",
            json={"name": "../outside-escape"},
        )
        assert traversal.status_code == 422
        assert traversal.headers["content-type"].startswith(PROBLEM_MEDIA_TYPE)
        body = traversal.json()
        assert body["type"].endswith("/invalid-workspace-path")
        assert body["status"] == 422
        assert body["instance"] == "/api/v1/projects"
        assert body["request_id"]

        # Missing project returns 404 problem+json
        missing = await client.get("/api/v1/projects/does-not-exist")
        assert missing.status_code == 404
        assert missing.headers["content-type"].startswith(PROBLEM_MEDIA_TYPE)
        assert missing.json()["type"].endswith("/not-found")

        # Empty name triggers RequestValidationError -> 422 problem+json with errors array
        invalid = await client.post("/api/v1/projects", json={"name": ""})
        assert invalid.status_code == 422
        assert invalid.headers["content-type"].startswith(PROBLEM_MEDIA_TYPE)
        invalid_body = invalid.json()
        assert invalid_body["type"].endswith("/validation-error")
        assert isinstance(invalid_body["errors"], list)
        assert len(invalid_body["errors"]) >= 1

        # Whitespace-only name with explicit slug is rejected with 422 problem+json
        blank_name = await client.post(
            "/api/v1/projects",
            json={"name": "   ", "slug": "valid-slug"},
        )
        assert blank_name.status_code == 422
        assert blank_name.headers["content-type"].startswith(PROBLEM_MEDIA_TYPE)
        assert blank_name.json()["type"].endswith("/invalid-workspace-path")


@pytest.mark.asyncio
async def test_access_logging_redacts_secrets_in_query(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    app = _build_test_app(tmp_path)
    transport = httpx.ASGITransport(app=app)
    secret_token = "AIzaSyTestSecretKey1234567890123456"
    with caplog.at_level(logging.INFO, logger="ai_factory.api.access"):
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
            resp = await client.get(f"/health?api_key={secret_token}")
            assert resp.status_code == 200

    assert any("[REDACTED]" in rec.getMessage() for rec in caplog.records)
    assert all(secret_token not in rec.getMessage() for rec in caplog.records)
