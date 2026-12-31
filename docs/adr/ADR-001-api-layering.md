# ADR-001: FastAPI Control Plane Layering, Lifespan Wiring, and Error Contracts

- **Status:** Accepted
- **Date:** 2026-12-31
- **Phase / Task:** Phase 1 — `P1-D1-01`
- **Owner:** Developer 1 (Full-Stack Track A) · **Reviewer:** Developer 2 (Full-Stack Track B)

## Context

Phase 1 introduces the HTTP control plane for AI-AGENT-SYSTEM (`backend/src/ai_factory/api/`). In Phase 1, projects are stored in memory alongside path-jailed workspace directories on disk so both developers can deliver vertical slices without requiring Docker or PostgreSQL on Day 1. In Phase 2, the persistence backend swaps to PostgreSQL 16 (`pgvector/pgvector:pg16`) via SQLAlchemy 2.0 async.

We need an API architecture that:
1. Avoids global mutable singletons and deprecated `@app.on_event("startup")` hooks.
2. Keeps HTTP concerns isolated from business logic and storage so swapping in-memory storage for PostgreSQL requires zero router changes.
3. Supports fast, deterministic, port-free async tests using `httpx.AsyncClient(transport=ASGITransport(app=app))`.
4. Protects secrets in access logs and returns predictable, machine-readable errors to the Next.js frontend.

## Decision

### 1. Application Factory & Lifespan Singleton Wiring
- Expose `create_app(settings: Settings | None = None, ...) -> FastAPI` in `backend/src/ai_factory/api/app.py`.
- Use FastAPI's `lifespan` async context manager to initialize and attach shared resources to `app.state` (`settings`, `gateway`, `workspace_manager`, `project_repository`, `project_service`), allowing tests to inject overrides cleanly without mutating module-level globals.
- Mount versioned routes under `/api/v1` while keeping operational probes (`/health`, `/ready`) at the root path.
- Enable `CORSMiddleware` strictly for configured local origins (`http://localhost:3000`, `http://127.0.0.1:3000` by default).

### 2. Three-Layer Architecture (`routers → services → repositories`)
- **Routers (`ai_factory/api/routers/`)**: Handle HTTP parsing, Pydantic v2 request/response schemas, status codes, and dependency injection via `Depends`. Routers never perform filesystem I/O or touch storage internals directly.
- **Services (`ai_factory/api/services/`)**: Enforce domain rules (e.g., `WorkspaceManager` slug validation and path jailing inside `WORKSPACES_DIR`, `ProjectService` duplicate-slug checks and lifecycle coordination).
- **Repositories (`ai_factory/api/repositories/`)**: Define a typing `Protocol` (`ProjectRepository`) with an in-memory Phase 1 implementation (`InMemoryProjectRepository`) that loads/persists metadata via `WorkspaceManager`. Phase 2 replaces only the repository implementation via dependency injection.

### 3. Observability, Secret Redaction & RFC 7807 Errors
- **Request-ID & Access Logging Middleware**: Assigns/propagates `X-Request-ID` on every request and response, and logs structured request metadata routed through Phase 0.1's `SecretRedactingFilter` (preventing API keys or tokens in headers/query strings from ever appearing in logs).
- **RFC 7807 `application/problem+json` Envelope**: Register global exception handlers for domain errors, FastAPI `RequestValidationError`, `HTTPException`, and unexpected `Exception` instances so all error responses follow a uniform `ProblemDetail` schema (`type`, `title`, `status`, `detail`, `instance`, `request_id`, optional `errors`).

### 4. Deterministic OpenAPI Export & Async Testing
- Provide `scripts/export_openapi.py` to call `create_app().openapi()` directly without starting Uvicorn and write a deterministic `openapi.json` snapshot at the repository root.
- Test all API routes with `httpx.AsyncClient(transport=ASGITransport(app=app), base_url="http://test")` and `pytest`'s `tmp_path` fixture for isolated workspace directories.

## Consequences

- **Positive:** Zero router churn during Phase 2's PostgreSQL migration; deterministic OpenAPI codegen for the frontend; fast sub-second API test suites with zero live network or Docker dependencies.
- **Trade-offs:** Slightly more boilerplate (protocols + service wrappers) for simple Phase 1 CRUD, justified by Phase 2–15 growth and clean testability.
