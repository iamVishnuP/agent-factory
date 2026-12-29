> [!NOTE] Historical Archive — Superseded by [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md), the current phased execution guide.

# Phase 0 Implementation Specification — Environment & LLM Gateway

> Parent Document: [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md)
> Architecture: [LLM_GATEWAY_ARCHITECTURE.md](../architecture/LLM_GATEWAY_ARCHITECTURE.md)

## 1. Scope of Phase 0

Phase 0 delivers the isolated Python foundation and a thoroughly tested, provider-independent **LLM Gateway**. No FastAPI routes, Docker sandboxes, or LangGraph graphs are built yet—focus strictly on getting the LLM layer rock-solid.

---

## 2. Milestones & Files to Implement

| Milestone | Module Path | Responsibilities |
| :--- | :--- | :--- |
| **M0.1** | `backend/pyproject.toml`, `.env.example`, `.gitignore` | Isolated `uv` Python 3.12 project with Phase 0 dependencies (`litellm`, `pydantic`, `pydantic-settings`, `httpx`, `rich`, `pytest`, `pytest-asyncio`, `ruff`). |
| **M0.2** | `backend/src/ai_factory/config.py` | Typed `Settings` via `pydantic-settings` loading `.env` (LLM mode, API keys, Ollama base URL/model, token budgets, cooldowns). |
| **M0.3** | `backend/src/ai_factory/logging_config.py` | Structured console logging with secret redaction helper. |
| **M0.4** | `backend/src/ai_factory/llm/schemas.py` | Pydantic v2 models: `ModelAlias`, `LLMMode`, `ChatMessage`, `TokenUsage`, `LLMResponse[T]`, `ProviderStatus`. |
| **M0.5** | `backend/src/ai_factory/llm/gateway.py` | `LLMGateway` wrapping `litellm.Router` with alias routing, pre-flight Groq 8K TPM guard, `429` cooldown/fallback, local Ollama semaphore (`max=1`), and structured output validation + retry. |
| **M0.6** | `backend/src/ai_factory/llm/cli.py` | Diagnostic CLI (`python -m ai_factory.llm.cli`) to inspect configured providers, test Ollama connectivity, and run a structured-output smoke test. |
| **M0.7** | `backend/tests/unit/test_llm_gateway.py` | Automated pytest unit tests covering config loading, alias routing, Groq TPM promotion, mocked `429` failover, structured output parsing & retry, and local-only mode. |

---

## 3. Acceptance Criteria & Verification

1. `uv sync` creates `backend/.venv` cleanly with zero global Python package changes.
2. `ollama list` confirms `qwen2.5-coder:3b` is installed and responds to a live local completion test.
3. `uv run pytest` passes 100% of unit tests (including simulated `429` fallback and Pydantic validation retry).
4. `uv run ruff check src tests` reports zero lint errors.
5. Secrets in `.env` are gitignored and never printed in logs.
