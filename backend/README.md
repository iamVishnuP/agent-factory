# AI-AGENT-SYSTEM Backend (`backend/`)

Python 3.12 control plane and provider-independent LLM Gateway managed via `uv` (`backend/.venv`).

## Prerequisites

- Python 3.12 managed by `uv`
- Optional: local Ollama with `qwen2.5-coder:3b` (`ollama pull qwen2.5-coder:3b`)
- Copy root `.env.example` to `.env` and fill in any optional free-tier API keys (`GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`).

## Quick Start (PowerShell)

```powershell
cd backend
uv sync

# Run the FastAPI control plane (no Docker required in Phase 1)
uv run uvicorn ai_factory.api.app:create_app --factory --host 127.0.0.1 --port 8000 --reload
```

## Key Endpoints (Phase 1)

| Method & Path | Purpose |
| :--- | :--- |
| `GET /health` | Liveness probe (`200 OK`) |
| `GET /ready` | Readiness probe (local Ollama reachability + `WORKSPACES_DIR` writability) |
| `GET /api/v1/providers` | Live `LLMGateway` provider status, cooldowns, routing chains, and usage telemetry |
| `GET /api/v1/projects` | List active projects (`?include_archived=true` to include archived) |
| `POST /api/v1/projects` | Create a project and path-jailed workspace directory with atomic `project.json` |
| `GET /api/v1/projects/{id}` | Fetch project details by ID |
| `PATCH /api/v1/projects/{id}` | Update project metadata |
| `DELETE /api/v1/projects/{id}` | Soft-archive a project and update its `project.json` |

All errors follow RFC 7807 `application/problem+json` and include `X-Request-ID` correlation headers.

## OpenAPI Snapshot Export

Export the FastAPI OpenAPI schema to the repository root without starting Uvicorn:

```powershell
cd backend
uv run python ../scripts/export_openapi.py
uv run python ../scripts/export_openapi.py --check
```

## Verification Commands

```powershell
cd backend
uv run ruff check src tests ../scripts/export_openapi.py
uv run ruff format --check src tests ../scripts/export_openapi.py
uv run pytest -v
```

## LLM Gateway CLI

```powershell
cd backend
uv run python -m ai_factory.llm.cli status
uv run python -m ai_factory.llm.cli smoke --alias local --structured
```
