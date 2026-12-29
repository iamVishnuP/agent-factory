# Technology Stack Reference — AI-AGENT-SYSTEM

> **Canonical Reference** · Execution Plan: [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md) · Setup Guide: [ENVIRONMENT_SETUP.md](ENVIRONMENT_SETUP.md) · Full Rationale Matrix: [TECHNOLOGY_COMPARISON.md](../research/TECHNOLOGY_COMPARISON.md)

Every technology in AI-AGENT-SYSTEM is chosen against three non-negotiable constraints:

1. **$0 API Budget**: Multi-provider free-tier cloud routing paired with local CPU inference—no paid API keys or subscriptions required.
2. **16 GB RAM, CPU-First Laptop**: Target machine is **Windows · Intel Core i5 12th Gen · 16 GB RAM · Intel Integrated Graphics (no dedicated GPU)**—minimal always-on containers and lightweight local models.
3. **Strict Isolation**: Python deps in `backend/.venv` via `uv`, frontend deps in `frontend/node_modules`, untrusted code in `--network=none` Docker containers.

---

## 1. Full-Stack Summary Matrix (At a Glance)

| Layer | Selected Technology | Phase | Why Chosen | Alternatives Rejected |
| :--- | :--- | :--- | :--- | :--- |
| **Python Runtime & Env** | **Python 3.12 + `uv`** | Phase 0 | Fast deterministic lockfiles (`uv.lock`), isolated `backend/.venv`, modern typing | Global `pip`, Conda, Poetry |
| **LLM Gateway** | **LiteLLM Router + Gateway Dispatch** | Phase 0 / 0.1 | Provider-agnostic capability aliases (`reasoning`, `coder`, `fast`, `local`), explicit cooldowns & fallbacks, zero vendor lock-in | Direct vendor SDK coupling |
| **Agent Orchestrator** | **LangGraph (`StateGraph`)** | Phase 4 | Explicit stateful graph, durable `AsyncPostgresSaver` checkpoints, native `interrupt()` HITL | CrewAI (autonomous drift), MS Agent Framework (heavy), OpenAI Agents SDK |
| **Agent Nodes & Contracts** | **PydanticAI + Pydantic v2** | Phase 0 / 5 | Type-safe agent outputs, structured validation retries, clean MCP compatibility (PydanticAI conditional on Phase 5 spike) | Untyped `dict[str, Any]` payloads |
| **Backend API** | **FastAPI + Uvicorn** | Phase 1 | Async-first, native Pydantic v2 OpenAPI generation, clean SSE streaming | Flask, Django |
| **Background Queue & Pub/Sub** | **Redis 7 + ARQ** | Phase 7 | Lightweight async worker queue + real-time SSE event fan-out | Celery (heavy broker/worker footprint) |
| **Database & Hybrid RAG** | **PostgreSQL 16 + `pgvector` + `tsvector` + RRF** | Phase 2 / 11 | Single ACID database for app state, LangGraph checkpoints, HNSW vectors, and lexical search | Chroma (weak hybrid search), Qdrant/LanceDB (extra service not needed yet) |
| **Local Embeddings** | **`fastembed` (`BAAI/bge-small-en-v1.5`)** | Phase 11 | Fast ONNX CPU embeddings (384-dim), $0 cost, runs offline without GPU | Paid OpenAI embeddings, heavy PyTorch stack |
| **Code Intelligence** | **Tree-sitter + NetworkX PageRank Repo Map** | Phase 6 | Structural symbol/reference map capped at 2,000 tokens without wasting context | Raw full-repo file stuffing |
| **Execution Sandbox** | **Hardened Docker (`ai-factory-sandbox:py312`)** | Phase 3 | Real `pytest` / `ruff` / `mypy` execution with `--network=none`, non-root user, resource limits (`node22` image added in Phase 10) | Host `subprocess` execution |
| **Observability** | **OpenTelemetry + Arize Phoenix** | Phase 12 | Single lightweight Docker container, OpenInference traces, modular for future Langfuse | Multi-service heavy APM stacks |
| **Evaluations** | **DeepEval + Ragas** | Phase 13 | Automated `pytest`-compatible agent correctness and RAG faithfulness benchmarks | Ad-hoc manual prompt vibes |
| **Frontend Core** | **Next.js (App Router) + React 19 + Strict TypeScript** | Phase 1 | Clean split-pane command-centre UI, App Router SSR/client boundary, strict typing | Plain SPA without structured routing |
| **UI & Motion** | **Tailwind CSS v4 + shadcn/ui (Radix) + Motion** | Phase 1 | WCAG 2.1 AA keyboard/ARIA primitives, full code ownership, declarative state motion | Paid component kits |
| **Workflow Graph** | **`@xyflow/react` + ELK.js** | Phase 4 | Interactive live LangGraph DAG with nested subflow layout | Dagre (unmaintained), Cytoscape.js |
| **Selective 3D** | **React Three Fiber + Three.js + Drei** | Phase 9 | Main Dashboard hero hub only; clamped `dpr` and reduced-motion SVG fallback | Heavy Spline scenes |
| **API Type Sync** | **`openapi-typescript`** | Phase 1 | Generates TS interfaces directly from FastAPI `/openapi.json` | Hand-duplicated frontend types |

---

## 2. LLM & Local Inference Stack ($0 Budget Catalog)

Limits below reflect the verified research snapshot in [FREE_LLM_PROVIDER_RESEARCH.md](../research/FREE_LLM_PROVIDER_RESEARCH.md) (late 2026); always verify live provider quotas before major runs.

| Provider | Gateway Role | Active Configuration / Models | Key Free-Tier Constraints & Notes |
| :--- | :--- | :--- | :--- |
| **Google Gemini Free Tier** | Primary `reasoning` & `coder`; secondary `fast` | `gemini/gemini-2.5-flash` (`reasoning`/`coder`), `gemini/gemini-2.5-flash-lite` (`fast`) | ~5–15 RPM Flash, ~250K TPM (resets midnight PT). Prompts may be used for training outside EEA/UK/CH—**never send secrets**. |
| **Groq Free Tier** | Primary `fast`; fallback `coder` | `groq/llama-3.3-70b-versatile` | 30 RPM, 1,000 RPD, **8,000 TPM** cap. Enforced via `LLM_GROQ_MAX_PROMPT_TOKENS=6000` pre-flight & fallback promotion guard. |
| **OpenRouter (`:free`)** | Optional configurable fallback | `LLM_OPENROUTER_FREE_MODEL` (`openrouter/openrouter/free`) + Phase 0.1 `LLM_OPENROUTER_FALLBACK_MODELS` | 20 RPM, **50 RPD** on $0 accounts (failed calls count toward 50 RPD). Explicit fallback list avoids relying solely on rotating auto-router models. |
| **Ollama (Local CPU-First)** | Primary `local`; offline `LOCAL_ONLY` & final fallback | `ollama/qwen2.5-coder:3b` (~2 GB RAM) primary; `ollama/qwen2.5-coder:7b` (~5 GB RAM) optional | `num_ctx=4096`, `LLM_LOCAL_MAX_CONCURRENCY=1` strictly enforced by async semaphore on both direct local calls and cloud-to-local fallbacks. 100% private & offline. |

> [!NOTE]
> **Explicitly Excluded Free Providers (Late 2026 Research)**: **GitHub Models** (retired July 30, 2026), **Mistral API** (no free direct API tier; `HTTP 402`), **Hugging Face Inference Providers** ($0 monthly credits on free accounts), and **Cerebras Cloud** (free trial requires a payment method).

---

## 3. Target Generated Stack (What the Factory Builds)

- **Phases 1–9**: **Python 3.12 + FastAPI** backend projects, verified automatically inside the Docker sandbox with `pytest`, `ruff`, and `mypy`.
- **Phase 10+**: Full-stack **Python + FastAPI + Next.js** applications across coordinated Git worktrees.

---

## 4. Security & Hardware Performance Guardrails

- **Hardened Docker Sandbox (Phase 3+)**: Runs generated code with `--network=none`, `--user 1000:1000`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--read-only`, `--tmpfs /tmp:rw,noexec,nosuid,size=64m`, `--memory=512m`, `--cpus=1.0`, `--pids-limit=64`, and a 60s timeout. Never mounts `/var/run/docker.sock`, host home directories, or `.env`.
- **16 GB RAM & Intel iGPU Discipline**:
  - Keep `qwen2.5-coder:3b` as the daily local model; never pull 14B/32B local models without a dedicated GPU.
  - Lock `LLM_LOCAL_MAX_CONCURRENCY=1` so parallel agent tasks never thrash CPU threads.
  - Load React Three Fiber dynamically (`ssr: false`, `dpr={[1, 1.5]}`), pause `useFrame` when offscreen or `document.hidden` is true, and render a static SVG/CSS fallback when `prefers-reduced-motion: reduce` is enabled.

---

## 5. Where to Learn More

- **Evaluated Alternatives & Tradeoffs**: [TECHNOLOGY_COMPARISON.md](../research/TECHNOLOGY_COMPARISON.md)
- **Provider Quotas & Privacy Notes**: [FREE_LLM_PROVIDER_RESEARCH.md](../research/FREE_LLM_PROVIDER_RESEARCH.md)
- **Core Architecture**: [SYSTEM_ARCHITECTURE.md](../architecture/SYSTEM_ARCHITECTURE.md) · [LLM_GATEWAY_ARCHITECTURE.md](../architecture/LLM_GATEWAY_ARCHITECTURE.md) · [FRONTEND_ARCHITECTURE.md](../architecture/FRONTEND_ARCHITECTURE.md) · [SECURITY_ARCHITECTURE.md](../architecture/SECURITY_ARCHITECTURE.md)
