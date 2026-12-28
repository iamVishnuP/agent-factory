# Team Responsibilities & Module Ownership

**Team Size**: 2 Developers (Developer A & Developer B)
**Coordination Principle**: Clear module boundaries minimize Git merge conflicts while ensuring *both* developers understand the entire AI Engineering stack through mandatory cross-review on Pull Requests.

---

## 1. Module Ownership Matrix

| Domain / Directory | Primary Owner | Secondary Reviewer | Responsibilities |
| :--- | :--- | :--- | :--- |
| `backend/src/ai_factory/llm/` | **Developer A** | Developer B | LiteLLM Router, provider adapters (Gemini, Groq, OpenRouter, Ollama), rate-limit cooldowns, token budgets, structured output helpers. |
| `backend/src/ai_factory/orchestrator/` & `agents/` | **Developer A** | Developer B | LangGraph `StateGraph`, checkpointing, 5 logical agent roles, `SKILL.md` loader, HITL interrupt logic, retry bounds. |
| `backend/src/ai_factory/rag/` & `evals/` | **Developer A** | Developer B | `pgvector` + `tsvector` Hybrid RAG, `fastembed` ingestion, Tree-sitter Repo Map, DeepEval & Ragas evaluation harnesses. |
| `backend/src/ai_factory/api/` & `db/` | **Developer B** | Developer A | FastAPI routes, SSE event streaming, Redis + ARQ background worker wiring, SQLAlchemy 2.0 models, Alembic migrations. |
| `backend/src/ai_factory/sandbox/` & `tools/` | **Developer B** | Developer A | Hardened Docker sandbox runner, filesystem/Git worktree tools, secret redaction, MCP server integrations. |
| `frontend/` (Next.js + TypeScript) | **Developer B** | Developer A | Next.js App Router dashboard, shadcn/ui design system, `@xyflow/react` workflow graph, Motion animations, selective R3F 3D hub, OpenAPI TS codegen. |
| `docs/` & `AGENTS.md` | **Shared** | Both | Architecture Decision Records (ADRs), API contracts, phase checklists, changelog updates. |

> [!IMPORTANT]
> **Shared Core Rule**: Neither developer may unilaterally modify `FactoryState` schemas, database table schemas, or OpenAPI REST/SSE event contracts without opening a short PR or ADR and getting the other developer's sign-off.

---

## 2. Phase-by-Phase Parallel Work Split

| Phase | Developer A Focus | Developer B Focus | Integration Sync Point |
| :--- | :--- | :--- | :--- |
| **Phase 0** | LLM Gateway (`LiteLLM Router`, Gemini/Groq/Ollama, structured outputs) | Config/logging foundation, `.env` validation, pytest fixtures & mock HTTP tests | `pytest tests/unit/test_llm_gateway.py` passes green |
| **Phase 1** | Tool contracts (Pydantic schemas), `SEARCH/REPLACE` editor, Tree-sitter spike | FastAPI skeleton, Postgres/Docker Compose, hardened Docker sandbox runner | Sandbox executes `pytest` via FastAPI endpoint |
| **Phase 2** | LangGraph `StateGraph`, 5 agent nodes, `SKILL.md` loader | `AsyncPostgresSaver` integration, HITL REST endpoints, SSE event publisher | End-to-end CLI & API run pauses/resumes at HITL gate |
| **Phase 3** | OpenTelemetry + Phoenix instrumentation, streaming event payloads | Next.js dashboard, `@xyflow/react` DAG, HITL Review Cards, Motion & R3F Hub | Live browser run streams agent steps & approves spec |
| **Phase 4** | Parallel `Send` fan-out prompts, Code Review & Docs prompts | Git worktree manager, merge conflict detector, full-stack sandbox image | Verified FastAPI app generated & tested end-to-end |
| **Phase 5** | Hybrid RAG SQL (RRF), `fastembed`, chunking, MCP client | RAG Manager UI screen, Knowledge Base upload APIs | Agents retrieve custom coding standards in live run |
| **Phase 6** | Ragas & DeepEval suites, 5-project benchmark dataset | Evaluation Dashboard UI charts, GitHub Actions CI | Published benchmark table comparing free LLM providers |

---

## 3. Communication & Sync Cadence

- **Before starting any feature**: Confirm the contract (Pydantic model / API schema) in `docs/`.
- **PR Size Limit**: Target < 400 lines per PR so the reviewing partner actually learns the code rather than rubber-stamping.
- **Cross-Learning Rule**: Every PR description must include a 2-sentence *"AI Engineering Concept Demonstrated"* note so both developers can explain the entire system in technical interviews.
