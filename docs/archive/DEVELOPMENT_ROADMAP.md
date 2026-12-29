> [!NOTE] Historical Archive — Superseded by [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md), the current phased execution guide.

# Development Roadmap — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)

## MVP vs. Advanced Scope Boundary
- **Phases 0–3 = Core MVP**: End-to-end multi-agent AI Software Factory with $0 LLM Gateway, hardened Docker sandbox, 5-role LangGraph orchestrator, HITL gates, and live Next.js Command Centre generating verified **Python + FastAPI** applications.
- **Phases 4–6 = Advanced AI Engineering**: Parallel Git worktree workers, full-stack **FastAPI + Next.js** generation, Hybrid `pgvector` RAG, MCP tool servers, Arize Phoenix tracing, and DeepEval/Ragas CI benchmarks.

---

## Phase 0 — Environment & Provider-Independent LLM Gateway
- **Objective**: Establish strict project isolation (`uv` + Python 3.12), local Ollama (`qwen2.5-coder:3b`), and a resilient multi-provider LLM Gateway.
- **Features**: Config management (`pydantic-settings`), structured logging, `LiteLLM Router` with Gemini Free + Groq Free + OpenRouter `:free` + Ollama, logical aliases (`reasoning`, `coder`, `fast`, `local`), pre-flight token guard, `429` cooldown/fallback, Pydantic v2 structured output extraction, CLI smoke test.
- **Learning Goals**: LLM inference APIs, structured outputs, rate-limit resilience, token budgeting, local CPU quantization.
- **Exit Criteria**: Isolated `.venv` verified; Ollama `qwen2.5-coder:3b` responds; `pytest` passes 100% including mocked `429` failover and structured output retry tests.

## Phase 1 — Core Backend & Execution Foundation
- **Objective**: Build the FastAPI control plane, PostgreSQL persistence, workspace/Git tools, and hardened Docker sandbox.
- **Features**: FastAPI app skeleton, SQLAlchemy 2.0 + Alembic + PostgreSQL 16 Docker Compose, Project & Workspace manager, path-jailed file tools (`read_file`, `apply_search_replace`), hardened Docker sandbox (`--network=none`, non-root, resource caps) executing `ruff` & `pytest`.
- **Learning Goals**: FastAPI async architecture, ACI tool design, Docker security hardening.
- **Exit Criteria**: API creates a project workspace, writes a sample FastAPI file, runs `pytest` inside Docker with `--network=none`, and returns structured exit code + stdout/stderr.

## Phase 2 — Stateful Agent Orchestration (LangGraph)
- **Objective**: Implement the 1 Orchestrator + 5 logical roles state machine with durable checkpointing and HITL.
- **Features**: LangGraph `StateGraph`, `AsyncPostgresSaver`, `SKILL.md` progressive loader (`backend-fastapi`, `database-sql`), Tree-sitter Repo Map (≤ 2,000 tokens), 5 role nodes, bounded QA retry loop (max 3), HITL `interrupt()` gates.
- **Learning Goals**: State machines vs. autonomous loops, durable checkpointing, context engineering, HITL.
- **Exit Criteria**: End-to-end CLI/API run generates a multi-file FastAPI app, pauses at HITL spec gate, resumes after kill/restart, passes real sandbox `pytest`, and emits a `ReviewCard`.

## Phase 3 — Frontend Command Centre & Live Monitoring *(MVP Complete)*
- **Objective**: Build the Next.js + TypeScript AI Engineering Command Centre with real-time SSE visibility.
- **Features**: Redis + ARQ async workers + SSE event bus; Next.js App Router + Tailwind v4 + shadcn/ui; `@xyflow/react` + ELK.js workflow graph; Motion transitions; selective low-poly R3F 3D Hub; Proof-Backed HITL Review Cards; Code/Diff Viewer; Live SSE terminal.
- **Learning Goals**: SSE vs. WebSockets, OpenAPI TS codegen, visual DAG layout, accessible motion & integrated-GPU 3D optimization.
- **Exit Criteria**: Full browser walkthrough from prompt → live graph & logs → HITL card approval → verified code & diff inspection.

## Phase 4 — Software Generation Mastery & Parallelism
- **Objective**: Harden Python + FastAPI generation, introduce parallel Git worktrees, and extend to full-stack FastAPI + Next.js generation.
- **Features**: LangGraph `Send()` parallel fan-out across isolated Git worktrees, automated merge & integration verification, `frontend-nextjs` `SKILL.md` profile, Node/TSC sandbox image.
- **Exit Criteria**: Parallel Backend + Frontend tasks execute without file collisions, merge cleanly, and pass both `pytest` and `tsc --noEmit`.

## Phase 5 — Hybrid RAG Knowledge Base & MCP Integration
- **Objective**: Ground agents in project standards, ADRs, framework docs, and past error memory via Hybrid RAG and MCP.
- **Features**: Structure-aware Markdown chunker, local `fastembed` (`bge-small-en-v1.5`), PostgreSQL `pgvector` HNSW + `tsvector` GIN + SQL RRF, Knowledge Base Manager UI, MCP Python client/server tool discovery.
- **Exit Criteria**: Agents retrieve and obey a custom coding standard uploaded to the Knowledge Base; MCP tools execute seamlessly inside agent nodes.

## Phase 6 — Observability, Evaluation & Reliability
- **Objective**: Instrument production-grade tracing and run objective multi-provider benchmarks.
- **Features**: OpenTelemetry + Arize Phoenix Docker integration; 5-project canonical benchmark suite; DeepEval tool/trajectory evals; Ragas retrieval diagnostics; Evaluation Dashboard UI; GitHub Actions CI.
- **Exit Criteria**: Reproducible benchmark table comparing Gemini Free vs. Groq Free vs. Ollama `qwen2.5-coder:3b` on deterministic pass@1, latency, and token usage.
