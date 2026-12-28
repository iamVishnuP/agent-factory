# System Architecture — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)

## 1. Architectural Principles

1. **Deterministic Backbone, Bounded LLM Reasoning**: Control flow, retry counts, token budgets, file ownership, and test verification are enforced by deterministic Python code (LangGraph + Docker). LLMs are invoked only inside well-bounded nodes with typed Pydantic inputs and outputs.
2. **Strict Separation of Planes**: The TypeScript frontend renders state and captures user intent; the Python backend owns all business logic, orchestration, LLM routing, RAG, and security enforcement.
3. **Headless-First Core**: Inspired by `infinitary-labs/infinitary-apps`, the Python orchestration engine (`backend/src/ai_factory/`) runs cleanly from the CLI, pytest, or FastAPI without requiring the web UI.
4. **Hardware-Conscious Design**: Engineered for a Windows Intel Core i5 12th Gen laptop with 16 GB RAM and integrated graphics—minimal always-on services, CPU-first local inference (`qwen2.5-coder:3b`), and lightweight single-container observability.

---

## 2. Three-Plane Architecture

| Plane | Components | Primary Responsibilities |
| :--- | :--- | :--- |
| **Presentation Plane** | Next.js (App Router), React, TypeScript, Tailwind v4, shadcn/ui, `@xyflow/react`, Motion, selective R3F | Project creation, live SSE streaming, interactive workflow DAG, Proof-Backed HITL Review Cards, code/diff viewer, eval & provider dashboards. |
| **Control & Cognitive Plane** | FastAPI, Redis + ARQ, LangGraph, PydanticAI, LiteLLM Router, Tree-sitter Repo Map | REST/SSE APIs, async job scheduling, stateful multi-agent orchestration, `SKILL.md` specialization, multi-provider LLM routing & fallback. |
| **Execution, Data & Telemetry Plane** | Hardened Docker Sandbox, Git Worktrees, PostgreSQL 16 + `pgvector`, Arize Phoenix (OTel) | Isolated untrusted code execution, durable graph checkpoints, hybrid RAG vectors, OpenTelemetry trace waterfalls. |

---

## 3. Data & Control Flow

1. User submits a natural-language requirement in the Next.js UI → `POST /api/v1/projects/{id}/runs`.
2. FastAPI creates a `runs` row in PostgreSQL and enqueues an async job in Redis/ARQ, returning `202 Accepted`.
3. UI opens an SSE stream (`GET /api/v1/runs/{run_id}/events`) backed by Redis Pub/Sub.
4. ARQ worker starts or resumes the LangGraph `StateGraph` using `thread_id = run_id`.
5. Each agent node calls `LLMGateway` (LiteLLM Router), reads/writes typed artifacts, invokes scoped tools (Repo Map, `SEARCH/REPLACE` editor, Docker Sandbox), and emits structured progress events.
6. At HITL checkpoints (`interrupt()`), LangGraph saves state to PostgreSQL and exits the worker cleanly—consuming zero CPU/RAM while waiting for human approval.
7. When the user clicks **Approve** or **Request Changes**, FastAPI persists the decision and enqueues a resume job that loads the exact PostgreSQL checkpoint and continues.

See [SYSTEM_OVERVIEW.md](../diagrams/SYSTEM_OVERVIEW.md) for the full visual diagram.
