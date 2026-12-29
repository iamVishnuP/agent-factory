> [!NOTE] Historical Archive — Superseded by [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md), the current phased execution guide.

# AI-AGENT-SYSTEM — Master Technical Documentation

**Project Name**: AI Software Factory (`AI-AGENT-SYSTEM`)
**Document Version**: 1.0 (Definitive Engineering Blueprint)
**Last Updated**: 2026-12-28
**Target Audience**: Both core developers, technical reviewers, and interview evaluators

---

## Supporting Documentation Map

This Master Documentation is the authoritative index and complete specification. Detailed deep-dives, schemas, and Mermaid diagrams live in the modular supporting documents below:

- **Architecture**: [System](../architecture/SYSTEM_ARCHITECTURE.md) · [Agents](../architecture/AGENT_ARCHITECTURE.md) · [LLM Gateway](../architecture/LLM_GATEWAY_ARCHITECTURE.md) · [RAG](../architecture/RAG_ARCHITECTURE.md) · [Database](../architecture/DATABASE_ARCHITECTURE.md) · [Frontend](../architecture/FRONTEND_ARCHITECTURE.md) · [Security](../architecture/SECURITY_ARCHITECTURE.md)
- **Design & UX**: [UI/UX Guidelines](../design/UI_UX_GUIDELINES.md) · [Design System](../design/DESIGN_SYSTEM.md) · [Animation & 3D Strategy](../design/ANIMATION_AND_3D_STRATEGY.md)
- **Development**: [Roadmap](DEVELOPMENT_ROADMAP.md) · [Phase 0 Guide](PHASE_0_IMPLEMENTATION.md) · [Environment Setup](../reference/ENVIRONMENT_SETUP.md) · [Contributing](../development/CONTRIBUTING.md) · [Git Workflow](../reference/GIT_WORKFLOW.md)
- **Research**: [Repository Analysis](../research/REPOSITORY_ANALYSIS.md) · [Technology Comparison](../research/TECHNOLOGY_COMPARISON.md) · [Free LLM Providers](../research/FREE_LLM_PROVIDER_RESEARCH.md) · [Learning Resources](../research/LEARNING_RESOURCES.md)
- **Diagrams**: [System Overview](../diagrams/SYSTEM_OVERVIEW.md) · [Agent Workflow](../diagrams/AGENT_WORKFLOW.md) · [Database ERD](../diagrams/DATABASE_ERD.md) · [LLM Gateway Flow](../diagrams/LLM_GATEWAY_FLOW.md)

---

## Section 1 — Executive Summary

### 1.1 Project Introduction
**AI-AGENT-SYSTEM** is an open-source, multi-agent **AI Software Factory** built from scratch. Users describe a software requirement in natural language, and the platform coordinates a structured team of specialized AI agents to produce a **specification, task plan, source code, executed test results, security-checked code review, and project documentation**.

### 1.2 Vision & Problem Statement
Single-prompt code generators fail on multi-file software projects because they lack architectural memory, cannot verify whether their code actually compiles or passes tests, and hallucinate success. Conversely, naive "agent swarms" (9+ agents chatting freely) suffer from context rot, merge conflicts, infinite loops, and runaway API costs.

AI-AGENT-SYSTEM solves this by combining **deterministic software engineering primitives** (state machines, Git worktrees, Docker sandboxes, Tree-sitter AST maps, real `pytest` execution) with **bounded LLM reasoning**—all engineered to run on a **$0 budget** using free hosted LLM tiers and CPU-compatible local models.

### 1.3 Dual Objectives
1. **Functional Platform**: Deliver a working, inspectable AI Software Factory with a polished AI engineering command-centre UI.
2. **Deep AI Engineering Mastery**: Implement and understand every core AI Engineering pillar—LLM routing, context engineering, structured outputs, tool calling, stateful multi-agent orchestration, hybrid RAG, MCP, OpenTelemetry observability, and 4-layer evaluation—so both developers can defend every architectural choice in technical interviews.

### 1.4 Target Users & Portfolio Value
- **Target Users**: Developers prototyping backend/full-stack services, CSE students learning agentic systems, and technical interviewers evaluating production AI engineering skills.
- **Portfolio Differentiation**: Demonstrates real systems engineering (hardened sandboxing, `429` failover, SQL hybrid search, durable HITL checkpoints, reproducible evaluation benchmarks) rather than wrapper-level prompt demos.

---

## Section 2 — Project Scope

### 2.1 In Scope
- Natural-language requirement ingestion → typed `ProjectSpec` & architecture blueprint.
- Stateful multi-agent orchestration (1 LangGraph Orchestrator + 5 logical roles + `SKILL.md` profiles).
- Provider-independent LLM Gateway (`LiteLLM Router`) supporting Gemini Free, Groq Free, OpenRouter `:free`, and local Ollama (`qwen2.5-coder:3b` / `7b`).
- Controlled workspace & hardened Docker sandbox for real test/linter execution.
- Human-in-the-Loop (HITL) approval gates with Proof-Backed Review Cards.
- Real-time Next.js command-centre UI with interactive `@xyflow/react` workflow graphs, SSE log streaming, Motion animations, and a selective lightweight 3D orchestration hub.
- Hybrid RAG (`pgvector` + `tsvector` + RRF) for ADRs, coding standards, framework docs, and past error memory.
- OpenTelemetry + Arize Phoenix tracing and Pytest + DeepEval + Ragas evaluation suites.

### 2.2 Explicitly Excluded
- Multi-tenant public SaaS billing, user payment systems, or enterprise SSO/RBAC.
- Running 14B/32B/70B local models (exceeds target 16 GB RAM CPU-first laptop).
- Relying on paid APIs or retired/card-gated free tiers (GitHub Models, Mistral API, HF Inference Providers, Cerebras Trial).
- Arbitrary internet-connected code execution inside sandboxes.
- Unbounded autonomous self-modifying swarms with no retry/token caps.

### 2.3 MVP vs. Advanced Boundary
- **MVP (Phases 0–3)**: Isolated environment, multi-provider LLM Gateway, FastAPI backend, hardened Docker sandbox, 5-role sequential LangGraph orchestrator with Postgres checkpoints & HITL, Next.js live dashboard generating and verifying **Python + FastAPI** applications.
- **Advanced (Phases 4–6)**: Parallel execution via Git worktrees, **Python + FastAPI + Next.js** full-stack generation, Hybrid RAG Knowledge Base, MCP tool servers, Arize Phoenix tracing, and automated DeepEval/Ragas regression benchmarks.

---

## Section 3 — Functional Requirements

| ID | Feature | User Story | Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| **FR-01** | Project Creation | As a user, I submit a natural-language app idea so the factory initializes an isolated project workspace. | Creates DB record, unique `project_id`, isolated Git repo, and returns `201 Created`. |
| **FR-02** | Requirement & Architecture Spec | As a user, I want my prompt converted into a concrete technical blueprint before code is written. | Spec Agent outputs Pydantic-validated `ProjectSpec` (stories, endpoints, DB tables, file tree, acceptance criteria). |
| **FR-03** | Human Approval (HITL) | As a user, I want to approve or edit the spec and review major diffs/package installs before execution proceeds. | LangGraph pauses at `interrupt()`; UI renders Proof-Backed Review Card; rejecting loops feedback back to the agent. |
| **FR-04** | Task DAG Planning | As a system, I break the approved spec into ordered tasks with explicit file ownership and skill profiles. | Planner outputs acyclic `TaskDAG` JSON validated by deterministic cycle check; no two parallel tasks share `owned_files`. |
| **FR-05** | Code Generation | As a system, I generate/edit project files using structured edits and skill instructions. | Engineer applies `SEARCH/REPLACE` edits cleanly inside workspace; commits atomic Git revisions. |
| **FR-06** | Deterministic Testing (QA) | As a user, I want tests to actually run inside a sandbox rather than trusting LLM claims. | Sandbox executes `ruff` + `pytest`; exit code `0` required to pass; failures return exact `stderr` for up to 3 bounded retries. |
| **FR-07** | Code Review & Docs | As a user, I want generated code audited for correctness/security and documented. | Reviewer checks `git diff` against `ProjectSpec` and generates `README.md` + `AGENTS.md`. |
| **FR-08** | Knowledge Base (RAG) | As a user, I can upload coding standards, ADRs, or docs that agents must follow. | Hybrid search (`pgvector` + `tsvector` + RRF) retrieves relevant chunks filtered by `project_id`. |
| **FR-09** | Live Command-Centre UI | As a user, I want to watch agents, workflow graphs, logs, diffs, and token usage in real time. | Next.js UI streams SSE events with <500ms latency, updates React Flow node states, and shows provider/token metrics. |
| **FR-10** | Provider Failover | As a developer on a $0 budget, I want automatic failover when a free API hits `429`. | LiteLLM Router cools down rate-limited provider and falls back to secondary cloud provider or local Ollama seamlessly. |

---

## Section 4 — Non-Functional Requirements

- **Reliability**: Every LangGraph super-step is checkpointed to PostgreSQL; worker crashes resume without repeating completed LLM calls. Hard caps prevent infinite loops (`max_agent_steps=10`, `max_qa_retries=3`).
- **Performance & Hardware Fit**: Must run smoothly on **Windows, Intel Core i5 12th Gen, 16 GB RAM, Intel Integrated Graphics**. Local Ollama defaults to `qwen2.5-coder:3b` (single concurrent local request, conservative 4K–8K context window). Frontend 3D canvas clamps `dpr={[1, 1.5]}` and pauses when off-screen.
- **Security**: All generated code runs in non-root Docker containers with `--network=none`, memory/CPU/PID caps, and zero access to host secrets or `/var/run/docker.sock`.
- **Cost Efficiency**: Strictly **$0** operating cost during development and demonstration (free hosted APIs + local Ollama + local ONNX embeddings).
- **Maintainability**: Strict Python type hints (`mypy`/`ruff`), Pydantic v2 contracts, OpenAPI-generated TypeScript types, modular directories, and 100% isolated project environments (`uv` `.venv`).
- **Accessibility**: WCAG 2.1 AA baseline via Radix UI primitives, keyboard navigation, high-contrast dark/light themes, and full `prefers-reduced-motion` support (disabling 3D/heavy animations automatically).

---

## Section 5 — System Architecture

> Deep-dive specs: [SYSTEM_ARCHITECTURE.md](../architecture/SYSTEM_ARCHITECTURE.md) · [SYSTEM_OVERVIEW.md](../diagrams/SYSTEM_OVERVIEW.md)

The platform follows a **decoupled 3-plane architecture**:
1. **Presentation Plane (TypeScript / Next.js)**: Renders the AI Command Centre, React Flow workflow graph, Proof-Backed HITL Review Cards, code viewer, and selective 3D hub. Contains **zero** AI/business logic.
2. **Control & Cognitive Plane (Python / FastAPI + ARQ + LangGraph + PydanticAI + LiteLLM)**: Manages REST/SSE APIs, async job queuing, stateful multi-agent orchestration, skill loading, and multi-provider LLM routing.
3. **Execution, Knowledge & Telemetry Plane (Docker Sandbox + PostgreSQL/`pgvector` + Redis + Arize Phoenix)**: Runs untrusted code safely, persists durable checkpoints and hybrid RAG vectors, and records OpenTelemetry spans.

```mermaid
flowchart TB
    User["Developer / User"] --> UI["Next.js + React Command Centre (TypeScript)"]
    UI -->|"REST + HITL Decisions"| API["FastAPI Control Plane (Python 3.12)"]
    API -->|"SSE Live Event Stream"| UI

    API --> Queue["Redis 7 + ARQ Async Workers"]
    Queue --> Orch["LangGraph Orchestrator (StateGraph)"]

    subgraph Roles["5 Logical Agent Roles (PydanticAI + SKILL.md)"]
        Spec["1. Spec & Architect"]
        Plan["2. Task Planner"]
        Eng["3. Software Engineer (Backend/Frontend/DB Skills)"]
        QA["4. Verifier & QA"]
        Rev["5. Reviewer & Docs"]
    end

    Orch --> Spec
    Orch --> Plan
    Orch --> Eng
    Orch --> QA
    Orch --> Rev

    Roles --> Gateway["LiteLLM Provider Gateway (Gemini / Groq / OpenRouter / Ollama)"]
    Roles --> Tools["Tool & MCP Layer (File Edit, Git, Tree-sitter Repo Map)"]
    Roles --> RAG["Hybrid RAG Engine (pgvector + tsvector + RRF)"]

    Tools --> Sandbox["Hardened Docker Sandbox (Non-root, No Network)"]

    Orch --> PG[("PostgreSQL 16 + pgvector")]
    RAG --> PG
    API --> PG

    Orch -.->|"OpenTelemetry (OTLP)"| Phoenix["Arize Phoenix (Tracing & Evals)"]
    Gateway -.->|"Token & Latency Spans"| Phoenix
```

---

## Section 6 — Multi-Agent System

> Deep-dive specs: [AGENT_ARCHITECTURE.md](../architecture/AGENT_ARCHITECTURE.md) · [AGENT_WORKFLOW.md](../diagrams/AGENT_WORKFLOW.md)

### 6.1 Why 1 Orchestrator + 5 Logical Roles (Not 9 Separate Agents)
Every inter-agent handoff is a lossy compression step that increases token consumption and contract drift. We separate **logical roles** (distinct responsibilities in the state machine) from **executing instances** (workers instantiated on demand with `SKILL.md` profiles):

| Logical Role | Responsibility | Primary Tools | Structured Output |
| :--- | :--- | :--- | :--- |
| **Orchestrator (LangGraph)** | Deterministic state transitions, retry caps, budget checks, HITL interrupts, parallel fan-out. | StateGraph, Checkpointer | Next node / `interrupt()` |
| **1. Spec & Architect Agent** | Converts user prompt into requirements, API contracts, DB schema, ADRs, and file blueprint. | RAG lookup (standards/docs) | `ProjectSpec` (Pydantic) |
| **2. Task Planner Agent** | Decomposes `ProjectSpec` into a validated Task DAG with `skill_profile` and `owned_files`. | DAG cycle validator | `TaskPlan` (Pydantic) |
| **3. Software Engineer Agent** | Implements tasks using loaded `SKILL.md` (`backend-fastapi`, `frontend-nextjs`, `database-sql`). | Repo Map, `read_file`, `apply_search_replace`, Git | `EditSummary` + Git commit |
| **4. Verifier & QA Agent** | Executes real `ruff`, `mypy`/`tsc`, and `pytest` inside Docker sandbox; diagnoses failures. | `run_sandbox_command`, `read_file` | `VerificationReport` (exit code + parsed failures) |
| **5. Code Reviewer & Docs Agent** | Audits `git diff` against spec & security rules; writes `README.md` and `AGENTS.md`. | `git_diff`, `read_file`, `write_doc` | `ReviewCard` (risks, proof, verdict) |

### 6.2 Shared State, Memory & Skill-Based Specialization
- **Structured Artifact Handoffs**: Nodes never pass raw multi-agent chat logs. They read/write typed Pydantic artifacts (`ProjectSpec`, `TaskPlan`, `VerificationReport`, `ReviewCard`) in `FactoryState`.
- **Progressive Disclosure (`SKILL.md`)**: Follows the [Agent Skills Open Standard](https://agentskills.io/). At startup only skill names/descriptions are visible; when a task has `skill_profile="backend-fastapi"`, the orchestrator injects `skills/backend-fastapi/SKILL.md` into the Engineer's context.
- **Sequential → Parallel**: MVP executes tasks sequentially. Phase 4 adds LangGraph `Send()` fan-out where independent tasks run concurrently in separate **Git worktrees**, followed by a deterministic merge & integration test node.

---

## Section 7 — LLM Engineering

> Deep-dive specs: [LLM_GATEWAY_ARCHITECTURE.md](../architecture/LLM_GATEWAY_ARCHITECTURE.md) · [LLM_GATEWAY_FLOW.md](../diagrams/LLM_GATEWAY_FLOW.md)

Agents **never** import `google-genai`, `groq`, or `ollama` directly. Every LLM call passes through our internal **`LLMGateway`** wrapping **`litellm.Router`**.

### Key Engineering Concepts Applied
- **Logical Model Aliases**: Agents request a *capability tier* (`"reasoning"`, `"coder"`, `"fast"`, `"local"`), never a hardcoded vendor model string.
- **Task-Tier Routing**:
  - `"reasoning"` (Spec, Architecture, Code Review) → Primary: Gemini Flash/Pro Free → Fallback: OpenRouter `:free` → Local Ollama.
  - `"fast"` (Triage, JSON formatting, small fixes) → Primary: Groq Free (strictly guarded ≤ 6K tokens to stay under 8K TPM) → Fallback: Gemini Flash-Lite → Local Ollama.
  - `"local"` (Offline dev, unit tests, privacy-sensitive prompts) → Local Ollama `qwen2.5-coder:3b` (optional `7b`).
- **Rate-Limit & Fallback Resilience**: `litellm.Router` tracks `429`/`5xx` errors, puts throttled deployments into a 60s cooldown, honors `Retry-After` headers, and automatically fails over to the next healthy deployment.
- **Structured Outputs**: Enforced via Pydantic v2 models (`response_format` / PydanticAI `output_type`) with automatic schema validation retry (up to 2x).
- **Context & Token Management**: Strict per-call token estimator (`tiktoken` / character heuristic) prevents exceeding Groq's 8K TPM cap or local Ollama's 4K–8K CPU context budget.

---

## Section 8 — Free LLM Providers and Models

> Full verified research table & terms: [FREE_LLM_PROVIDER_RESEARCH.md](../research/FREE_LLM_PROVIDER_RESEARCH.md)

### Verified Viable $0 Providers (Late 2026)
1. **Google Gemini API (Free Tier — Primary Cloud)**: No card required; Flash ~5–15 RPM, Pro ~5 RPM / ~100 RPD, ~250K TPM, resets midnight PT; 128K–1M+ context; strong native tool calling & JSON Schema. *Caveat*: Prompts used for training outside EEA/UK/CH—never send secrets.
2. **Groq API (Free Tier — High-Speed Secondary)**: No card required; ~30 RPM, 1,000 RPD, **8,000 TPM**, 200K TPD on primary open-weight models (`gpt-oss-120b`, `qwen3.8-27b`, etc.); OpenAI-compatible. *Caveat*: 8K TPM requires compact prompts.
3. **OpenRouter (`:free` — Optional Tertiary Fallback)**: No card required; 20 RPM, **50 RPD** on $0 accounts (resets 00:00 UTC); rotating free community models via `openrouter/free`.
4. **Ollama (Local CPU-First — Unlimited Offline)**: `qwen2.5-coder:3b` (~2 GB RAM, fast on i5 12th Gen CPU, 4K–8K context) and optional `qwen2.5-coder:7b` (~5 GB RAM, slower on CPU). OpenAI-compatible at `http://localhost:11434/v1`.

### Explicitly Excluded Providers (Verified Late 2026)
- **GitHub Models**: Officially retired July 30, 2026.
- **Mistral API**: Free Mode no longer permits direct API calls (`HTTP 402`).
- **Hugging Face Inference Providers**: `$0.00` included free credits (requires prepaid credits or $9/mo PRO).
- **Cerebras Cloud**: Free Trial requires a verified payment method.

---

## Section 9 — RAG and Knowledge Engineering

> Deep-dive spec: [RAG_ARCHITECTURE.md](../architecture/RAG_ARCHITECTURE.md)

### Why We Use **Hybrid Code Intelligence** (Not Naive Code RAG)
- **For Live Code Navigation**: Use **Tree-sitter AST parsing + NetworkX Personalized PageRank Repo Map** (adapted from Aider) capped at 2,000 tokens. Vector embeddings destroy call-graph structure; Repo Maps preserve exact signatures and imports.
- **For Engineering Knowledge (Genuine RAG)**: Use **PostgreSQL `pgvector` + `tsvector` + Reciprocal Rank Fusion (RRF)** to index:
  1. Project requirements & Architecture Decision Records (ADRs).
  2. Team coding standards & security checklists.
  3. Framework reference docs (e.g., FastAPI, SQLAlchemy 2.0, Next.js App Router).
  4. Episodic error memory (past sandbox build failures + verified fixes).
- **Zero-Cost Embeddings**: Local `BAAI/bge-small-en-v1.5` (384-dim) via `fastembed` (ONNX CPU, ~130 MB model, zero API quota).
- **Optional Reranking (Phase 5)**: Lightweight local cross-encoder (`flashrank` / `ms-marco-MiniLM-L-6-v2` on CPU) evaluated objectively with Ragas before enabling by default.

---

## Section 10 — AI Agent Evaluation

We evaluate objectively across **4 layers** so every prompt, model, or RAG change is backed by numbers:
1. **Layer 1 — Deterministic Execution Ground Truth ($0)**: Syntax check (`ast.parse`), linting (`ruff`), type checking (`mypy`), and real `pytest` pass rate inside the Docker sandbox.
2. **Layer 2 — Agent Trajectory & Tool Accuracy (DeepEval)**: Measures tool-call schema correctness, step efficiency, and task completion rate in `pytest` CI.
3. **Layer 3 — RAG Diagnostics (Ragas)**: Separates **Retriever** (*Context Precision*, *Context Recall*) from **Generator** (*Faithfulness*, *Answer Relevancy*) on a curated 30-query golden dataset.
4. **Layer 4 — Multi-Provider Regression Benchmark**: Runs 5 canonical specs (e.g., *Todo FastAPI CRUD*, *URL Shortener*, *Notes API with Auth*) across Gemini Free, Groq Free, and Ollama `qwen2.5-coder:3b`, tracking pass@1, latency, token usage, and failure modes.

---

## Section 11 — Observability

- **Standards-First Telemetry**: Instrumented with **OpenTelemetry (`opentelemetry-sdk`)** + **OpenInference** semantic conventions.
- **Primary Backend (MVP)**: **Arize Phoenix** running as a single lightweight local Docker container (`localhost:6006`), capturing hierarchical trace waterfalls: `Run → LangGraph Node → Agent Turn → LLM Call (tokens/latency/provider) → Tool / RAG Span`.
- **Future Portability**: Because we emit standard OTLP spans, migrating to self-hosted **Langfuse** (MIT) in production requires changing only the OTLP collector endpoint—zero agent code rewrites.
- **In-App Live Monitoring**: A lightweight Redis Pub/Sub → FastAPI SSE event stream drives the real-time UI dashboard independently of Phoenix.

---

## Section 12 — Frontend and User Experience

> Deep-dive specs: [FRONTEND_ARCHITECTURE.md](../architecture/FRONTEND_ARCHITECTURE.md) · [UI_UX_GUIDELINES.md](../design/UI_UX_GUIDELINES.md) · [DESIGN_SYSTEM.md](../design/DESIGN_SYSTEM.md) · [ANIMATION_AND_3D_STRATEGY.md](../design/ANIMATION_AND_3D_STRATEGY.md)

### Selected Frontend Stack (Optimized for Integrated Graphics)
- **Framework**: Next.js (App Router) + React + TypeScript.
- **Styling & Accessible Primitives**: Tailwind CSS v4 + **shadcn/ui** (Radix UI, WCAG 2.1 AA) + Lucide icons.
- **Workflow Graph**: **`@xyflow/react` (React Flow)** + **ELK.js** (renders Orchestrator, 5 roles, parallel branches, retry loops, HITL gates, live node status pulses).
- **Motion & Polish**: **Motion (`motion/react`)** for layout transitions, `AnimatePresence`, and status micro-interactions; CSS transitions for lightweight hover/glow effects. *(Respects `prefers-reduced-motion` everywhere).*
- **Selective 3D**: **React Three Fiber + Three.js + Drei** dynamically imported (`ssr: false`, `dpr={[1, 1.5]}`, low-poly `InstancedMesh`) strictly for the **Central Orchestration Neural Hub** on the Main Dashboard hero—never bloated across data/code screens.
- **Data & Code**: TanStack Query (REST cache), TanStack Table (logs/evals), Recharts (token/latency/pass-rate charts), Shiki / Monaco (syntax-highlighted diff & code viewer), `openapi-typescript` (auto-generated API types).

### 13 Core Screens
1. Main Dashboard (Command Centre + 3D Hub) · 2. Project Creation Wizard · 3. Project Workspace · 4. Agent Execution Monitor · 5. Interactive Agent Workflow (`@xyflow/react`) · 6. Code Viewer (with Diff mode) · 7. File Explorer · 8. Terminal / Live Execution Logs (SSE) · 9. Test Results & Proof Cards · 10. Evaluation Dashboard · 11. RAG / Knowledge Base Manager · 12. Model Provider Settings · 13. System Settings (Theme, Reduced Motion, Sandbox Caps).

---

## Section 13 — Backend Architecture

- **Framework**: FastAPI (async) + Uvicorn, structured into clean domain packages (`api/`, `core/`, `llm/`, `orchestrator/`, `agents/`, `sandbox/`, `rag/`, `db/`, `evals/`).
- **Dependency Injection**: FastAPI `Depends()` injects DB sessions, `LLMGateway`, `SandboxRunner`, and `EventBus`—making unit testing with mocks trivial.
- **Async Execution & Streaming**: Long-running LangGraph executions run in **Redis + ARQ** workers (Phase 1/3+) so HTTP workers stay responsive. Real-time progress streams via **Server-Sent Events (SSE)** (`StreamingResponse`, `text/event-stream`), with automatic cancellation on client disconnect.
- **Authentication Consideration**: Single-user / local team mode in MVP (optional local API token header); cleanly isolated behind FastAPI middleware so JWT/OAuth can be added if ever deployed publicly.

---

## Section 14 — Database Design

> Deep-dive specs: [DATABASE_ARCHITECTURE.md](../architecture/DATABASE_ARCHITECTURE.md) · [DATABASE_ERD.md](../diagrams/DATABASE_ERD.md)

- **Single Primary Store**: **PostgreSQL 16 + `pgvector`** holds relational metadata (`projects`, `runs`, `tasks`, `artifacts`, `approval_gates`, `llm_call_logs`, `eval_results`), LangGraph `checkpoints`, and `knowledge_chunks` (`vector(384)` + `tsvector`).
- **Ephemeral Broker**: **Redis 7** handles ARQ job queues and live SSE Pub/Sub events.
- **Anti-Bloat Storage Policy**: We **do not** store full raw chat transcripts in relational tables. Only structured artifacts, concise LLM call telemetry (tokens/latency/provider/status), and LangGraph checkpoint snapshots are persisted.

---

## Section 15 — Code Execution and Security

> Deep-dive spec: [SECURITY_ARCHITECTURE.md](../architecture/SECURITY_ARCHITECTURE.md)

- **Threat Model**: Untrusted LLM-generated code, prompt injection via uploaded docs, infinite loops/fork bombs, host filesystem escape, and API key leakage.
- **Hardened Docker Sandbox**:
  - `--user 1000:1000` (non-root)
  - `--network=none` (no outbound network during test/lint runs)
  - `--memory=512m --cpus=1 --pids-limit=64` + 60s hard timeout
  - `--cap-drop=ALL --security-opt=no-new-privileges`
  - Mounts *only* the isolated project Git worktree—never host `$HOME`, `.env`, or `/var/run/docker.sock`.
- **Human-in-the-Loop Security Gates**: Mandatory human approval before installing external dependencies, running non-allowlisted shell commands, or merging diffs into `main`.

---

## Section 16 — Technology Stack

> Complete comparison & links: [TECHNOLOGY_COMPARISON.md](../research/TECHNOLOGY_COMPARISON.md)

| Technology | Layer | Language | License | Phase Introduced | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Python 3.12 + `uv`** | Runtime & Env | Python | PSF / MIT | Phase 0 | Required |
| **LiteLLM** | LLM Gateway & Router | Python | MIT | Phase 0 | Required |
| **Pydantic v2 + pydantic-settings** | Schemas & Config | Python | MIT | Phase 0 | Required |
| **Ollama (`qwen2.5-coder:3b`)** | Local Inference | Go/C++ | MIT | Phase 0 | Required |
| **Pytest + Ruff** | Testing & Linting | Python | MIT | Phase 0 | Required |
| **FastAPI + Uvicorn** | Backend API & SSE | Python | MIT | Phase 1 | Required |
| **Docker + Docker Compose** | Sandboxing & Services | Go | Apache 2.0 | Phase 1 | Required |
| **PostgreSQL 16 + `pgvector`** | DB + Vector Store | C | PostgreSQL | Phase 1 / 5 | Required |
| **LangGraph + PydanticAI** | Orchestration & Agents | Python | MIT | Phase 2 | Required |
| **Tree-sitter + NetworkX** | Code Repo Map | C / Python | MIT / BSD | Phase 2 | Required |
| **Redis 7 + ARQ** | Async Queue & Pub/Sub | Python / C | MIT | Phase 3 | Required |
| **Next.js + React + TypeScript** | Frontend Framework | TypeScript | MIT | Phase 3 | Required |
| **Tailwind v4 + shadcn/ui (Radix)** | UI & Design System | CSS / TS | MIT | Phase 3 | Required |
| **`@xyflow/react` + ELK.js** | Workflow Graph | TypeScript | MIT / EPL | Phase 3 | Required |
| **Motion (`motion/react`)** | UI Animation | TypeScript | MIT | Phase 3 | Required |
| **React Three Fiber + Three.js + Drei** | Selective 3D Hub | TypeScript | MIT | Phase 3 | Optional / Selective |
| **`fastembed`** | Local ONNX Embeddings | Python | Apache 2.0 | Phase 5 | Required (Phase 5) |
| **MCP Python SDK** | Tool Protocol | Python | MIT | Phase 5 | Required (Phase 5) |
| **OpenTelemetry + Arize Phoenix** | Observability | Python | Apache 2.0 / ELv2 | Phase 6 | Required (Phase 6) |
| **DeepEval + Ragas** | Agent & RAG Evals | Python | Apache 2.0 | Phase 6 | Required (Phase 6) |

---

## Section 17 — Development Workflow and Collaboration

> Full guides: [TEAM_RESPONSIBILITIES.md](../../TEAM_RESPONSIBILITIES.md) · [GIT_WORKFLOW.md](../reference/GIT_WORKFLOW.md) · [CONTRIBUTING.md](../development/CONTRIBUTING.md)

- **Branching**: `main` (protected, always passing tests) ← `develop` ← `feat/<area>-<slug>` / `fix/<area>-<slug>`.
- **Commits**: Conventional Commits (`feat(llm): add groq rate-limit cooldown`).
- **PR Rules**: Mandatory review by the other developer, green `ruff` + `pytest` checks, and a 2-sentence AI Engineering learning summary.
- **Ownership Split**: Developer A leads AI Core (`llm/`, `orchestrator/`, `agents/`, `rag/`, `evals/`); Developer B leads Platform & UI (`api/`, `db/`, `sandbox/`, `frontend/`). Both review shared schemas.

---

## Section 18 — Development Roadmap

> Detailed phase tasks & exit criteria: [DEVELOPMENT_ROADMAP.md](DEVELOPMENT_ROADMAP.md) · [PHASE_0_IMPLEMENTATION.md](PHASE_0_IMPLEMENTATION.md)

- **Phase 0**: Isolated `uv` env, Ollama `qwen2.5-coder:3b`, LiteLLM Router (Gemini, Groq, Ollama, OpenRouter), fallbacks, structured outputs, unit tests.
- **Phase 1**: FastAPI control plane, workspace manager, hardened Docker sandbox, Git tools, Postgres setup.
- **Phase 2**: LangGraph `StateGraph`, 5 logical roles, `SKILL.md` profiles, checkpointing, HITL interrupts, Tree-sitter Repo Map.
- **Phase 3 (MVP Complete)**: Next.js Command Centre, `@xyflow/react` DAG, SSE streaming, Proof-Backed HITL cards, Motion + selective 3D Hub.
- **Phase 4**: Verified FastAPI generation → Parallel Git worktrees → Full-stack FastAPI + Next.js generation.
- **Phase 5**: Hybrid RAG (`pgvector` + `tsvector` + RRF), local `fastembed`, MCP integration.
- **Phase 6**: Arize Phoenix + OpenTelemetry tracing, DeepEval & Ragas CI benchmark suite.

---

## Section 19 — Environment Setup and Developer Guide

> Full Windows automation & troubleshooting guide: [ENVIRONMENT_SETUP.md](../reference/ENVIRONMENT_SETUP.md)

- **Strict Isolation**: `uv` manages Python 3.12 and `.venv` strictly inside the repo. `frontend/node_modules` stays local. Secrets live in `.env` (gitignored), with `.env.example` committed.
- **Zero-Manual Goal**: ORCA inspects and automates setup steps wherever possible, verifying every tool and model download before proceeding.

---

## Section 20 — Project Directory Structure

```text
AI-AGENT-SYSTEM/
├── README.md
├── CHANGELOG.md
├── PROJECT_STATUS.md
├── TEAM_RESPONSIBILITIES.md
├── .gitignore
├── .env.example
├── docker-compose.yml              # Phase 1+: Postgres (pgvector), Redis, Arize Phoenix
├── docs/                           # Complete documentation package
│   ├── AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md
│   ├── architecture/
│   ├── development/
│   ├── design/
│   ├── research/
│   └── diagrams/
├── skills/                         # Phase 2+: Reusable SKILL.md agent profiles
│   ├── backend-fastapi/SKILL.md
│   ├── frontend-nextjs/SKILL.md
│   └── database-sql/SKILL.md
├── backend/                        # Python 3.12 isolated uv project
│   ├── pyproject.toml
│   ├── uv.lock
│   ├── src/ai_factory/
│   │   ├── config.py               # Pydantic-settings configuration
│   │   ├── logging_config.py       # Structured logging
│   │   ├── llm/                    # Phase 0: LiteLLM Router, aliases, structured outputs
│   │   ├── api/                    # Phase 1+: FastAPI routes & SSE streaming
│   │   ├── sandbox/                # Phase 1+: Hardened Docker execution runner
│   │   ├── tools/                  # Phase 1+: File edit, Git worktree, Repo Map
│   │   ├── orchestrator/           # Phase 2+: LangGraph StateGraph & checkpointer
│   │   ├── agents/                 # Phase 2+: 5 logical role implementations
│   │   ├── db/                     # Phase 1+: SQLAlchemy models & Alembic migrations
│   │   ├── rag/                    # Phase 5+: Hybrid pgvector + tsvector RAG
│   │   └── evals/                  # Phase 6+: DeepEval & Ragas harnesses
│   └── tests/
│       ├── unit/
│       └── integration/
└── frontend/                       # Phase 3+: Next.js + TypeScript Command Centre
    ├── package.json
    ├── src/
    │   ├── app/
    │   ├── components/
    │   ├── features/
    │   └── lib/api/                # OpenAPI-generated TS client
    └── public/
```

---

## Section 21 — API and Integration Design

### Core REST & SSE Endpoints (Introduced Phase 1–3)
- `POST /api/v1/projects` — Create project & initialize workspace.
- `GET /api/v1/projects/{project_id}` — Fetch project metadata, files, and runs.
- `POST /api/v1/projects/{project_id}/runs` — Start a LangGraph factory run (`202 Accepted` + `run_id`).
- `GET /api/v1/runs/{run_id}/events` — **SSE stream** emitting typed JSON events (`node_start`, `node_end`, `tool_call`, `log_line`, `hitl_required`, `run_complete`, `error`).
- `POST /api/v1/runs/{run_id}/gates/{gate_id}` — Submit HITL decision (`approved` / `rejected` / `edited` + feedback) and resume checkpoint.
- `GET /api/v1/runs/{run_id}/artifacts` — Retrieve `ProjectSpec`, `TaskPlan`, diffs, `VerificationReport`, and `ReviewCard`.
- `POST /api/v1/projects/{project_id}/knowledge` *(Phase 5)* — Upload/index standards or ADRs into Hybrid RAG.
- `GET /api/v1/evals/runs` *(Phase 6)* — Fetch evaluation benchmark results and provider comparisons.

### Internal Python Interfaces
- `LLMGateway.complete(tier, messages, response_model=None) -> LLMResponse[T]`
- `SandboxRunner.execute(worktree_path, command, timeout_s=60) -> ExecutionResult`
- `HybridRetriever.search(project_id, query, doc_types=None, top_k=5) -> list[RetrievedChunk]`

---

## Section 22 — Risks and Technical Challenges

| Risk | Severity | Concrete Mitigation |
| :--- | :--- | :--- |
| **Free API `429` Rate Limits** | High | Multi-provider LiteLLM Router + 60s cooldowns + Groq ≤6K token guard + local Ollama fallback. |
| **Weak Local 3B Model Tool Calling** | High | Use `qwen2.5-coder:3b` for offline smoke tests & simple edits; route complex architecture/multi-file coding to Gemini Free / Groq Free. |
| **Integrated GPU 3D Lag** | Medium | Clamp R3F `dpr={[1, 1.5]}`, low-poly instancing, pause on tab hidden, auto-disable on `prefers-reduced-motion`. |
| **Context Overflow / Rot** | High | Structured artifact handoffs (never raw chat histories), Tree-sitter Repo Map (≤2K tokens), `SEARCH/REPLACE` diffs. |
| **Agent Infinite Loops** | High | Deterministic state-machine caps (`max_qa_retries=3`, `max_agent_steps=10`), escalate to HITL on exhaustion. |
| **Sandbox Security Escape** | High | Non-root Docker, `--network=none`, `--cap-drop=ALL`, memory/CPU/PID limits, no Docker socket mount. |
| **Parallel Merge Conflicts** | Medium | Explicit `owned_files` per DAG task + isolated Git worktrees + deterministic post-merge test re-run. |

---

## Section 23 — Learning Roadmap

> Curated courses, blogs & newsletters: [LEARNING_RESOURCES.md](../research/LEARNING_RESOURCES.md)

- **Phase 0**: Tokenization, inference APIs, structured outputs, rate-limit backoff, quantization (why 3B Q4 fits 16 GB RAM CPU).
- **Phase 1**: Agent-Computer Interfaces (ACI), `SEARCH/REPLACE` diffs, Docker isolation primitives (namespaces, cgroups, capabilities).
- **Phase 2**: State machines vs. autonomous loops, durable checkpointing, HITL interrupts, context engineering, `SKILL.md` progressive disclosure.
- **Phase 3**: Async job queues (ARQ), SSE vs. WebSockets, OpenAPI codegen, React Flow + ELK.js layout engines, accessible motion.
- **Phase 4**: Fan-out/fan-in parallelism (`Send`), Git worktree concurrency, merge verification.
- **Phase 5**: Structure-aware chunking, dense vs. sparse retrieval, Reciprocal Rank Fusion (RRF), Model Context Protocol (MCP).
- **Phase 6**: OpenTelemetry spans, error analysis, deterministic vs. LLM-as-a-judge evals, Ragas retrieval diagnostics.

---

## Section 24 — Resume and Demonstration Strategy

- **Live Demo Flow (5 Minutes)**:
  1. Open Command Centre UI → submit *"Build a FastAPI Book Tracker API with SQLite and pytest tests"*.
  2. Show the live React Flow graph advancing to **Spec & Architect** → pause at the **HITL Spec Card** → approve.
  3. Watch live SSE logs as **Engineer** writes code, **QA** runs `pytest` inside Docker (intentionally showing a failing test caught and auto-fixed on retry 2!).
  4. Open **Arize Phoenix** trace waterfall and the **Provider Benchmark** chart (Gemini vs. Groq vs. Ollama 3B).
- **Strict Honesty Rule**: Only list capabilities on your resume that are implemented, tested, and demonstrable in the repository.

---

## Section 25 — Glossary

- **ACI (Agent-Computer Interface)**: The set of tools and output formats designed specifically for an LLM to inspect and edit code reliably (coined by SWE-agent).
- **ADR (Architecture Decision Record)**: A short document capturing *why* a technical decision was made and its tradeoffs.
- **Checkpointing**: Persisting graph state after every step so long-running workflows survive crashes and support human-in-the-loop pauses.
- **Context Engineering**: Deliberately curating, compacting, and structuring what enters an LLM's context window to maximize signal and prevent context rot.
- **HITL (Human-in-the-Loop)**: Controlled workflow pauses requiring human review/approval before proceeding.
- **Hybrid Search (RRF)**: Combining semantic vector similarity (`pgvector`) and exact keyword search (`tsvector`/BM25) using Reciprocal Rank Fusion.
- **MCP (Model Context Protocol)**: Open standard (JSON-RPC) for connecting AI agents to external tools, resources, and prompts.
- **OpenInference / OpenTelemetry**: Open standards for capturing structured execution traces and spans across LLM and agent pipelines.
- **Progressive Disclosure (`SKILL.md`)**: Loading only lightweight skill metadata at startup and injecting full domain instructions only when needed.
- **Repo Map**: A token-budgeted structural skeleton of a codebase built via Tree-sitter AST parsing and Personalized PageRank.
