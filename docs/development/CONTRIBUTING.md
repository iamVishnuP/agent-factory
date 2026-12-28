# Contributing Guidelines — AI-AGENT-SYSTEM

> Team Split: [TEAM_RESPONSIBILITIES.md](../../TEAM_RESPONSIBILITIES.md) · [GIT_WORKFLOW.md](GIT_WORKFLOW.md)

## 1. Engineering Standards

### Python (`backend/`)
- **Python 3.12+** with full type annotations (`from __future__ import annotations`).
- **Formatting & Linting**: `ruff check` and `ruff format` must pass with zero warnings.
- **Validation**: All cross-module data contracts must be **Pydantic v2** `BaseModel` classes—never pass untyped `dict[str, Any]` between agents or API layers.
- **Provider Isolation**: Never import `google`, `groq`, or `ollama` SDKs outside `backend/src/ai_factory/llm/`.
- **Tests**: Every new feature or bug fix requires unit tests (`pytest`). Mock external LLM HTTP calls in unit tests so CI runs in <5s with $0 API quota.

### TypeScript (`frontend/`, Phase 3+)
- **Strict TypeScript** (`"strict": true`); no `any` escapes.
- **API Types**: Regenerate from FastAPI `/openapi.json` via `openapi-typescript`—never hand-duplicate backend schemas.
- **Accessibility**: Use shadcn/ui (Radix) primitives and respect `prefers-reduced-motion`.

---

## 2. Pull Request Checklist

- [ ] Targets `develop` (or `main` for release sync) with a focused diff (< 400 lines preferred).
- [ ] `uv run pytest` and `uv run ruff check` pass locally.
- [ ] No secrets or `.env` files committed.
- [ ] Includes a 2-sentence **"AI Engineering Concept Demonstrated"** note in the PR description for cross-learning.
- [ ] Updates `CHANGELOG.md` and relevant `docs/` if an architectural contract changed.
