# Contributing Guidelines — AI-AGENT-SYSTEM

> Execution Plan: [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md) · Team Split: [TEAM_RESPONSIBILITIES.md](../../TEAM_RESPONSIBILITIES.md) · Git Workflow: [GIT_WORKFLOW.md](../reference/GIT_WORKFLOW.md) · Environment Setup: [ENVIRONMENT_SETUP.md](../reference/ENVIRONMENT_SETUP.md)

## 1. Engineering Standards

### Python (`backend/`)
- **Python 3.12+** with full type annotations (`from __future__ import annotations`).
- **Formatting & Linting**: `uv run ruff check src tests` and `uv run ruff format --check src tests` must pass with zero warnings.
- **Validation**: All cross-module data contracts must be **Pydantic v2** `BaseModel` classes—never pass untyped `dict[str, Any]` between agents or API layers.
- **Provider Isolation**: Never import `google`, `groq`, `ollama`, or `litellm` SDKs outside `backend/src/ai_factory/llm/`.
- **Secret Hygiene**: Never log raw secrets or chain unredacted provider exceptions; route logs through `SecretRedactingFilter` and raise redacted `LLMGatewayError` `from None`.
- **Tests**: Every new feature or bug fix requires unit tests (`pytest`). Mock external LLM HTTP calls in unit tests so CI runs fast with $0 API quota.

### TypeScript (`frontend/`, Phase 1+)
- **Strict TypeScript** (`"strict": true`); no `any` escapes.
- **API Types**: Regenerate from FastAPI `/openapi.json` via `openapi-typescript`—never hand-duplicate backend schemas.
- **Accessibility**: Use shadcn/ui (Radix) primitives and respect `prefers-reduced-motion`.

---

## 2. Pull Request Checklist

- [ ] Targets the active `phase/...` integration branch (or `main` for verified phase release PRs) with a focused diff (< 400 lines preferred).
- [ ] `uv run ruff check src tests`, `uv run ruff format --check src tests`, and `uv run pytest -v` pass locally (plus `pnpm lint`, `pnpm tsc --noEmit`, `pnpm test`, `pnpm build` in Phase 1+).
- [ ] Checked `git diff --cached --name-only` — zero secrets, `.env`, `.venv`, `logs/`, or `.swarm/` files committed.
- [ ] Includes a 2-sentence **"AI Engineering Concept Demonstrated"** note in the PR description for cross-learning.
- [ ] Updates `CHANGELOG.md` and relevant `docs/` if an architectural contract changed.
