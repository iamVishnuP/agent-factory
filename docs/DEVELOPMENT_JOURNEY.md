# AI-AGENT-SYSTEM — Unified Two-Developer Development Journey

> **Single Daily Source of Truth**: This document is the canonical execution guide for our two-developer **AI Software Factory** team from Phase 0 through `v1.0.0` (Phase 15).
> Every phase number, duration, branch name, task ID, hour estimate, deliverable, and acceptance criterion here is designed for sustained, balanced, beginner-friendly execution on our real hardware and `$0` API budget.

---

## 1. Executive Purpose

`docs/DEVELOPMENT_JOURNEY.md` answers four questions for both developers every single day:

1. **Where are we right now?** (Completed foundations, active phase branch, and upcoming milestone.)
2. **What am I building today?** (Exact tasks, technical context, dependencies, and expected outputs for Developer 1 and Developer 2.)
3. **When do our pieces connect?** (Shared contract freezes, integration checkpoints, and cross-review expectations.)
4. **How do we know we are done?** (Objective, verifiable acceptance criteria and a phase completion checklist.)

For deeper architectural specifications, consult the supporting documentation rather than duplicating it:
- **System & Module Architecture**: [System](architecture/SYSTEM_ARCHITECTURE.md) · [Agents](architecture/AGENT_ARCHITECTURE.md) · [Database](architecture/DATABASE_ARCHITECTURE.md) · [Frontend](architecture/FRONTEND_ARCHITECTURE.md) · [LLM Gateway](architecture/LLM_GATEWAY_ARCHITECTURE.md) · [RAG](architecture/RAG_ARCHITECTURE.md) · [Security](architecture/SECURITY_ARCHITECTURE.md)
- **Operational References**: [Technology Stack](reference/TECHNOLOGY_STACK.md) · [Environment Setup](reference/ENVIRONMENT_SETUP.md) · [Git Workflow](reference/GIT_WORKFLOW.md) · [Contributing](development/CONTRIBUTING.md)
- **Live Status & Team Split**: [Project Status](../PROJECT_STATUS.md) · [Team Responsibilities](../TEAM_RESPONSIBILITIES.md) · [Changelog](../CHANGELOG.md)
- **Historical Context**: [Phase 0.1 Stabilization Report](PHASE_0_1_STABILIZATION_REPORT.md) · [Historical v1.0 Blueprint](archive/AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)

---

## 2. How Both Developers Use This Document Daily

Follow this lightweight daily rhythm so neither developer is blocked and integration surprises never accumulate:

1. **Start of Phase (Day 1 — Shared Kickoff `S-01`)**:
   - The **Phase Integrator** (alternating: Developer 1 on odd phases, Developer 2 on even phases) cuts the phase branch (e.g., `phase/phase-1-api-frontend-foundation`) from up-to-date `main` and pushes it to `origin`.
   - Both developers freeze the phase's **shared contracts** (OpenAPI paths/schemas, `RunEvent` payloads, Pydantic models, or Alembic migrations) in a small Contract PR (< 100 LOC) before writing dependent implementation code.
2. **Daily Work Session**:
   - Pull the latest phase branch: `git fetch origin` and merge `origin/<active-phase-branch>` into your feature branch (`feature/<area>-<slug>`).
   - Pick your next unblocked task (`P<phase>-D1-<nn>` or `P<phase>-D2-<nn>`) from the active phase section.
   - Read its **Technical explanation** and **Expected output** first; if it is a Research (`R`) task, strictly respect the timebox and write a short ADR or spike note in `docs/`.
   - Keep PRs small (< 400 LOC), labeled with estimated vs. actual hours (`est:Nh`, `act:Nh`), and include the 2-sentence *"AI Engineering Concept Demonstrated"* cross-learning note.
3. **Parallel Execution vs. Integration Checkpoints**:
   - Work independently during parallel blocks using frozen contracts and **MSW (Mock Service Worker)** mocks (a browser/Node network-interception layer that simulates backend API responses before the real endpoints are finished).
   - Stop for **Integration Checkpoints (IC-1, IC-2, and `S-02`)** on schedule to connect the real Next.js frontend to the real FastAPI backend and fix any contract drift immediately.
4. **Cross-Developer PR Reviews**:
   - Review your partner's PRs within 24 hours. Reviewing is budgeted explicitly as a dedicated `D` task in every phase—never treat it as invisible extra work.
5. **End of Phase (`S-03` / `S-04` Demo, Retro & Status Sync)**:
   - Run every check in the **Phase completion checklist**, demo the acceptance criteria together, record actual vs. estimated hours, and update [PROJECT_STATUS.md](../PROJECT_STATUS.md) and [CHANGELOG.md](../CHANGELOG.md) before merging the phase branch to `main`.

---

## 3. Architecture Direction & Hardware Constraints

### 3.1 Preserved Technical Stack & Architectural Baselines

Our factory is organized into three cleanly separated planes (see [SYSTEM_ARCHITECTURE.md](architecture/SYSTEM_ARCHITECTURE.md)):

- **Control & Cognitive Plane (Backend & AI)**: **Python 3.12** (`uv` virtual environment in `backend/.venv`), **FastAPI + Uvicorn**, **LangGraph** (`StateGraph` + `AsyncPostgresSaver`), **LiteLLM Router** (`LLMGateway` with `CLOUD_FREE` and `LOCAL_ONLY` modes), **Pydantic v2** typed contracts (plus **PydanticAI** if validated in the Phase 5 spike), **Tree-sitter + NetworkX Personalized PageRank** Repo Map, and **MCP** (Model Context Protocol).
- **Execution, Persistence & Telemetry Plane**: **Docker Desktop (WSL2)** running **PostgreSQL 16 + `pgvector`** (SQLAlchemy 2.0 async + `asyncpg` + Alembic), **Redis 7 + ARQ** (introduced in Phase 7 when HITL interrupts require worker exit/resume), hardened **Docker Sandbox** containers (`--network=none`, `--read-only`, `--cap-drop=ALL`, non-root UID 1000), local **fastembed** (`BAAI/bge-small-en-v1.5`, 384-dim CPU ONNX), **OpenTelemetry + Arize Phoenix** (optional Compose profile), and **DeepEval + Ragas** for evaluation.
- **Presentation Plane (Frontend)**: **Next.js (App Router)**, **React 19**, **TypeScript** (strict mode), **Tailwind CSS v4**, **shadcn/ui (Radix UI)**, **Lucide** icons, **Motion** (`MotionConfig` with `reducedMotion="user"`), **TanStack Query + TanStack Table**, **Zustand** (isolated high-frequency SSE store), **`@xyflow/react` + ELK.js** (live workflow DAG), selective **React Three Fiber + Three.js + Drei** (dashboard hero only, with automatic static SVG fallback), **`openapi-typescript` + `openapi-fetch`**, **MSW**, **Vitest + React Testing Library**, and **Playwright**.
- **LLM Budget Policy ($0 Target)**: Primary cloud free tiers (**Google Gemini AI Studio** for `reasoning`/`coder`, **Groq** for `fast` with a 6,000-token prompt guard below its 8K TPM cap, **OpenRouter `:free`** as configurable fallback) paired with local **Ollama `qwen2.5-coder:3b`** (`1.9 GB`, `num_ctx=4096`) for offline work and guaranteed fallback. Live provider limits are snapshots—verify current terms in [FREE_LLM_PROVIDER_RESEARCH.md](research/FREE_LLM_PROVIDER_RESEARCH.md).

### 3.2 Hardware Constraints (Non-Negotiable Laptop Budget)

Every architectural decision is designed to run comfortably on our target development laptop:

- **Target Hardware**: Windows 10/11 · **Intel Core i5 12th Gen** · **16 GB RAM** · **Intel Integrated Graphics (no dedicated GPU)** · **CPU-first local inference**.
- **Local Model Rule**: **`qwen2.5-coder:3b`** is preserved as our primary local model (`~2 GB` RAM, `num_ctx=4096`). Larger `14B`/`32B` models are permanently excluded, and `qwen2.5-coder:7b` is strictly optional. Local concurrency is locked to **`LLM_LOCAL_MAX_CONCURRENCY=1`** via an async semaphore across both direct calls and cloud-to-local fallbacks.
- **Docker & Memory Discipline**: Docker and PostgreSQL are introduced in Phase 2 (with `.wslconfig` capped at `memory=6GB`, `processors=4`), Redis/ARQ in Phase 7 (`maxmemory 128mb`), and Arize Phoenix in Phase 12 behind an opt-in Compose profile (`observability`).
- **Lightweight, Accessible Frontend**: 3D rendering is restricted to the Phase 9 dashboard hero (`ssr: false`, `dpr={[1, 1.5]}`, `frameloop="demand"`, offscreen pause, and static SVG fallback for `prefers-reduced-motion` or Low-Power Mode). All screens target WCAG 2.1 AA keyboard accessibility and `>= 4.5:1` contrast.

### 3.3 Technology Introduction Timeline

Technologies are introduced **just-in-time**—only in the phase that genuinely needs them—to keep the laptop fast and complexity manageable:

| Phase | Technologies Introduced | Why Introduced Here (Just-in-Time Rationale) |
| :--- | :--- | :--- |
| **Phase 0 / 0.1** ✅ | `uv`, Python 3.12, LiteLLM Router, Pydantic v2, `pydantic-settings`, `pytest`, `ruff`, Ollama `qwen2.5-coder:3b`, usage tracking, recursive secret redaction | Establishes an isolated Python environment and a reliable, secret-safe `$0` LLM gateway before building any API or agent logic. |
| **Phase 1** | FastAPI, Uvicorn; Node.js 22 LTS + `pnpm`, Next.js App Router, React 19, TypeScript strict, Tailwind v4, shadcn/ui, Lucide, Motion (`MotionConfig`), TanStack Query, `openapi-typescript`, `openapi-fetch`, MSW, Vitest + RTL, Playwright, GitHub Actions CI | Delivers the HTTP control plane and contract-first Next.js shell immediately (using an in-memory repository) so no Docker install is needed on Day 1 and CI protects every PR from Phase 1 onward. |
| **Phase 2** | Docker Desktop (WSL2), Docker Compose, PostgreSQL 16 (`pgvector/pgvector:pg16`), SQLAlchemy 2.0 async, `asyncpg`, Alembic, Schemathesis, `react-hook-form` + `zod`, TanStack Table | First phase requiring durable relational persistence. Using the `pgvector` Postgres image from Day 1 avoids a later SQLite-to-Postgres or image migration. |
| **Phase 3** | Docker SDK for Python, `ai-factory-sandbox:py312` image, Git CLI integration, `SEARCH/REPLACE` editor, Shiki code viewer, diff viewer, ANSI log renderer | Agents need jailed file tools and isolated container execution (`--network=none`) before any autonomous orchestration begins. |
| **Phase 4** | LangGraph (`StateGraph`), `langgraph-checkpoint-postgres` (`AsyncPostgresSaver`), `sse-starlette`, in-process event bus, `@xyflow/react`, ELK.js, Zustand, `@tanstack/react-virtual` | Proves durable graph execution, Postgres crash-resume, and live browser DAG streaming on deterministic stub nodes before introducing LLM nondeterminism. |
| **Phase 5** | `networkx` (DAG validation), Jinja2 prompt templates, LLM record/replay cassettes, PydanticAI *(conditional on spike)* | Enables real LLM-backed Spec & Planning agents with cycle/file-overlap validation and deterministic `$0`-quota CI replay testing. |
| **Phase 6** | `tree-sitter` + language pack, Personalized PageRank, `SKILL.md` progressive loader, `react-markdown` + `remark-gfm`, Recharts | Fits large workspace context cleanly into small-model context windows (`<= 2,000` token Repo Map) and makes token budgets visible in the UI. |
| **Phase 7** | **Redis 7 + ARQ** worker, Redis Pub/Sub + Streams, LangGraph `interrupt()` / `Command(resume=...)` | First phase that genuinely requires an external job queue: HITL approval pauses must let the worker exit (0 CPU/RAM) and resume cleanly across processes. |
| **Phase 8** | JUnit XML parsing (`junitparser`), `mypy` sandbox stage, bounded QA correction loop, Code Reviewer agent | Grounds QA in real sandbox exit codes (`exit_code == 0`), automates bounded self-repair (`max_qa_retries=3`), and produces Proof-Backed Review Cards. |
| **Phase 9** 🏁 | React Three Fiber, Three.js, Drei (selective hero only), `@axe-core/playwright`, `@next/bundle-analyzer` / Lighthouse CI | Completes the MVP Command Centre with selective iGPU-safe 3D visualization, automated accessibility checks, and bundle budgets. |
| **Phase 10** | Git worktrees, LangGraph `Send()` fan-out, `ai-factory-sandbox:node22`, `frontend-nextjs` skill, Tree-sitter TypeScript grammar | Enables conflict-free parallel backend + frontend code generation and TypeScript verification inside an offline-capable Node sandbox. |
| **Phase 11** | `fastembed` (`BAAI/bge-small-en-v1.5`), pgvector HNSW, `tsvector` GIN, SQL RRF (`k=60`), optional `flashrank`, `mcp` SDK | Adds hybrid document RAG and MCP tool integration after full-stack generation and episodic error memory exist to index and evaluate. |
| **Phase 12** | OpenTelemetry SDK + OTLP, OpenInference, **Arize Phoenix** (`observability` profile), `@vercel/otel`, `web-vitals` | Adds end-to-end distributed tracing on top of existing logs/events via an opt-in Compose profile so Phoenix never consumes RAM during earlier phases. |
| **Phase 13** | DeepEval, Ragas, benchmark runner, `eval_results` table, GitHub Actions eval workflow | Benchmarks multi-provider generation and RAG retrieval quality using traces from Phase 12 and corpora built incrementally since Phase 5. |
| **Phase 14** | Trivy, `pip-audit`, `pnpm audit`, Next.js CSP/security headers, local API-token auth, Next.js standalone image, Compose `full` profile, `pg_dump` | Hardens reliability, container supply chain, accessibility, and one-command local production deployment based on real evaluation findings. |
| **Phase 15** | None new (reuses Phase 5 cassettes & Phase 7 event streams for offline `DEMO_MODE`) | Packages `v1.0.0` with zero-quota demo replay, clean-machine verification, video walkthrough, and portfolio case study. |

---

## 4. Two-Developer Ownership & Workload Balance Methodology

### 4.1 Developer Role Definitions

> [!IMPORTANT]
> **Equal Full-Stack Ownership Model**: Both developers work equally on **both backend/AI and frontend/product** across every phase (`~50%` Backend/AI + `~50%` Frontend/UI each). This supersedes the earlier single-layer split (where Dev 1 handled only backend and Dev 2 handled only frontend) so both developers gain end-to-end full-stack mastery, eliminate single-point-of-failure bottlenecks, and own vertical feature slices from API/agent to UI. See [TEAM_RESPONSIBILITIES.md](../TEAM_RESPONSIBILITIES.md).

| Role | Full-Stack Track Ownership | Equal Backend & Frontend Responsibilities |
| :--- | :--- | :--- |
| **Developer 1 — Full-Stack AI Engineer (Track A)** | **~50% Backend/AI + ~50% Frontend/UI** in every phase (`269 h` BE + `257 h` FE across Phases 1–15) | Owns end-to-end vertical slices and alternating backend/frontend subsystems (e.g., FastAPI core + OKLCH design system/shell in P1; DB models + Project Workspace UI in P2; Spec Agent + Spec Viewer in P5; Repo Map backend + Repo Map UI in P6; QA Agent + Verification Report UI in P8; Hybrid Retrieval + Retrieval Playground in P11; Resilience BE + FE in P14). Cross-reviews Track B PRs across both stacks. |
| **Developer 2 — Full-Stack AI Engineer (Track B)** | **~50% Backend/AI + ~50% Frontend/UI** in every phase (`257 h` BE + `270 h` FE across Phases 1–15) | Owns complementary end-to-end vertical slices and alternating backend/frontend subsystems (e.g., Workspace/Projects CRUD + Next.js scaffold/API client/screens in P1; Postgres/Alembic + Creation Wizard in P2; Task Planner/Engineer v0 + TaskPlan DAG UI in P5; `SKILL.md` backend + Skills Library UI in P6; Code Reviewer + Review Card UI in P8; Dashboard Metrics API + Main Dashboard in P9; KB Ingestion/MCP + KB Manager/MCP UI in P11; Security BE + FE in P14). Cross-reviews Track A PRs across both stacks. |

### 4.2 Cadence, Task Types & Workload Balance Rules

- **Weekly Commitment**: **30 hours/week per developer** (sustainable part-time pace across 23 weeks = 690 committed hours each).
- **90% Planned Capacity**: Each phase plans ~90% of committed hours, leaving a **10% unplanned buffer** (`3 h` per 1-week phase, `4–5 h` per 1.5-week phase, `6 h` per 2-week phase) for WSL2/Docker quirks, quota waits, and learning overhead:
  - **1-week phase** (30 h committed): **27 h planned** (`~22 h` individual + `5 h` shared).
  - **1.5-week phase** (45 h committed): **40–41 h planned** (`34–35 h` individual + `6 h` shared).
  - **2-week phase** (60 h committed): **54 h planned** (`46 h` individual + `8 h` shared).
- **Task Sizing & Types**: Every task is **1–9 hours** (S = 1–3 h, M = 4–5 h, L = 6–8 h). Every phase ensures both developers practice all five engineering activities:
  - `R` = Research / Spike / ADR (timeboxed 2–4 h)
  - `I` = Implementation (code, UI, infra)
  - `T` = Testing & Verification
  - `D` = Documentation & Cross-PR Review
  - `X` = Integration / Cross-Stack Contract Work
- **Shared Tasks & Balance Formula**: Shared tasks (`S-01`, `S-02`, etc.) are attended by both developers, so their hours count once for each developer:
  $$\text{phase\_total}(\text{dev}) = \sum \text{individual hours}(\text{dev}) + \sum \text{shared hours}$$
  $$\text{variance \%} = \frac{|\text{Dev1\_total} - \text{Dev2\_total}|}{\max(\text{Dev1\_total}, \text{Dev2\_total})} \times 100$$
  - **Target Variance**: $\le 10\%$ per phase and overall (**Hard Limit**: $15\%$). Every phase in this plan achieves **$\le 2.4\%$** total variance (and $\le 2.9\%$ individual-only variance), with **0.16%** overall variance across all 15 future phases (`619 h` vs `620 h`).
- **Swing Tasks (`⇄`)**: Tasks marked `⇄` are cross-stack items (contract tests, corpora, CI scripts, joint debugging) that can move between developers at a phase retrospective if actual logged hours (`act:Nh`) drift by $> 10\%$.

### 4.3 Master Phase Summary Table (Phase 0 through Phase 15)

| Phase | Title | Duration (Cum. Wks) | Primary Milestone | Dev 1 Hrs | Dev 2 Hrs | Variance % | Key Technologies Introduced | Branch Name |
| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :--- | :--- |
| **0** | Environment & Provider-Independent LLM Gateway | ✅ Done | Isolated `.venv` + LiteLLM Router + Ollama 3B | — | — | — | `uv`, Python 3.12, LiteLLM, Pydantic v2, pytest, ruff, Ollama `qwen2.5-coder:3b` | `main` (merged) |
| **0.1** | Final LLM Gateway Stabilization & Two-Developer Planning | ✅ Done & Verified | Concurrency, deterministic resilience, redaction & unified plan | — | — | — | Local semaphore fix, deterministic cooldown tests, token estimator, OpenRouter config, DB-less usage tracker, recursive redaction | `phase/phase-0.1-stabilization-and-journey` |
| **1** | Backend API Foundation, Project Workspaces & Frontend Foundation | 1.5 wk (0 → 1.5) | FastAPI control plane + Next.js shell + CI | 40 h | 40 h | 0.0% | FastAPI, Uvicorn, Node 22 + pnpm, Next.js App Router, React 19, Tailwind v4, shadcn/ui, Motion, TanStack Query, `openapi-typescript`, MSW, Vitest, Playwright, GitHub Actions | `phase/phase-1-api-frontend-foundation` |
| **2** | Database Architecture & Persistence | 1.5 wk (1.5 → 3.0) | Durable PostgreSQL persistence + Wizard + Schemathesis | 40 h | 40 h | 0.0% | Docker Desktop (WSL2), Docker Compose, PostgreSQL 16 (`pgvector`), SQLAlchemy 2.0 async, `asyncpg`, Alembic, Schemathesis, `react-hook-form` + `zod`, TanStack Table | `phase/phase-2-database-persistence` |
| **3** | Secure File Operations & Isolated Docker Sandbox | 1.5 wk (3.0 → 4.5) | Path-jailed tools, `SEARCH/REPLACE`, hardened Python sandbox | 41 h | 40 h | 2.4% | Docker SDK for Python, `ai-factory-sandbox:py312`, Git CLI, `SEARCH/REPLACE`, Shiki viewer, diff viewer, ANSI renderer | `phase/phase-3-secure-files-sandbox` |
| **4** | LangGraph Orchestration Foundation & Live Event Streaming | 1.5 wk (4.5 → 6.0) | 5-node stub `StateGraph`, Postgres checkpoint resume, live SSE DAG | 40 h | 41 h | 2.4% | LangGraph, `AsyncPostgresSaver`, `sse-starlette`, in-process event bus, `@xyflow/react`, ELK.js, Zustand, `@tanstack/react-virtual` | `phase/phase-4-langgraph-foundation` |
| **5** | Specialized Agent Roles & Task Delegation | 1.5 wk (6.0 → 7.5) | LLM Spec + Planner agents, DAG validator, Engineer v0, cassettes | 41 h | 40 h | 2.4% | `networkx`, Jinja2 templates, record/replay cassettes, PydanticAI *(conditional)* | `phase/phase-5-agent-roles-delegation` |
| **6** | Skill-Based Engineering Capabilities (`SKILL.md` & Repo Map) | 1.5 wk (7.5 → 9.0) | Engineer v1 with `SKILL.md` loader + ≤2K-token Tree-sitter Repo Map | 40 h | 41 h | 2.4% | `tree-sitter`, personalized PageRank, `SKILL.md` loader, `react-markdown` + `remark-gfm`, Recharts | `phase/phase-6-skills-repo-map` |
| **7** | Human Approval (HITL) & Workflow Control | 1.5 wk (9.0 → 10.5) | Redis/ARQ durable interrupts, Proof-Backed approval cards, inbox | 41 h | 40 h | 2.4% | Redis 7 + ARQ, Redis Pub/Sub + Streams, LangGraph `interrupt()` / `Command(resume=...)` | `phase/phase-7-hitl-workflow-control` |
| **8** | Automated Testing, Self-Correction & Code Review | 1.5 wk (10.5 → 12.0) | Execution-grounded QA (`exit_code == 0`), retry loop, Reviewer | 40 h | 41 h | 2.4% | `junitparser`, `mypy` sandbox stage, bounded correction loop, Reviewer agent | `phase/phase-8-qa-correction-review` |
| **9** | FastAPI Generation End-to-End & MVP Command Centre 🏁 | 1.5 wk (12.0 → 13.5) | **MVP (`v0.9.0-mvp`)**: Verified FastAPI apps + Dashboard + 3D Hub | 40 h | 41 h | 2.4% | React Three Fiber, Three.js, Drei (hero only), `@axe-core/playwright`, bundle analyzer / Lighthouse CI | `phase/phase-9-fastapi-generation-mvp` |
| **10** | Full-Stack Generation (FastAPI + Next.js) & Parallel Worktrees | 2.0 wk (13.5 → 15.5) | Parallel Git worktrees (`Send()`), Node sandbox, full-stack generation | 54 h | 54 h | 0.0% | Git worktrees, LangGraph `Send()`, `ai-factory-sandbox:node22`, `frontend-nextjs` skill, TS Tree-sitter | `phase/phase-10-fullstack-parallel-worktrees` |
| **11** | RAG Knowledge Base & MCP Integration | 2.0 wk (15.5 → 17.5) | Hybrid RAG (`pgvector` + `tsvector` + RRF) + MCP client/server | 54 h | 54 h | 0.0% | `fastembed` (`bge-small-en-v1.5`), pgvector HNSW, `tsvector` GIN, SQL RRF, optional `flashrank`, `mcp` SDK | `phase/phase-11-rag-mcp` |
| **12** | Observability, Tracing & Performance Monitoring | 1.0 wk (17.5 → 18.5) | Browser → LLM OTel traces in Arize Phoenix + 200-node UI perf | 27 h | 27 h | 0.0% | OpenTelemetry SDK + OTLP, OpenInference, Arize Phoenix (`observability` profile), `@vercel/otel`, `web-vitals` | `phase/phase-12-observability` |
| **13** | Agent & RAG Evaluation | 1.5 wk (18.5 → 20.0) | 4-layer evals + multi-provider pass@1 & Ragas benchmark report | 40 h | 40 h | 0.0% | DeepEval, Ragas, benchmark runner, `eval_results` table, GitHub Actions eval workflow | `phase/phase-13-evaluation` |
| **14** | Reliability, Security & Production Readiness | 1.5 wk (20.0 → 21.5) | Chaos recovery, Trivy/audit scans, CSP, a11y, Compose `full` profile | 41 h | 41 h | 0.0% | Trivy, `pip-audit`, `pnpm audit`, Next.js CSP, local token auth, standalone web image, `pg_dump` | `phase/phase-14-reliability-security` |
| **15** | Final Integration, Demonstration & Portfolio | 1.5 wk (21.5 → 23.0) | **`v1.0.0` Release**: Zero-quota demo mode, video, portfolio case study | 40 h | 40 h | 0.0% | Demo replay mode (reuses P5 cassettes + P7 Redis event streams) | `phase/phase-15-final-demo-portfolio` |
| **Total** | **Phases 1–15 (Future Execution)** | **23.0 weeks** | **Full AI Software Factory (`v1.0.0`)** | **619 h** | **620 h** | **0.16%** | *(Phases 1–8 subtotal: 323 h / 323 h · Phases 9–15 subtotal: 296 h / 297 h)* | — |

### 4.4 Baseline Workstream Mapping & Reordering Rationale

All 16 baseline architectural workstreams map cleanly across Phases 1–15 without dropping any requirement:

| Workstream | Primary Phase(s) | Threaded Through | Key Reordering Decision & Why |
| :--- | :---: | :---: | :--- |
| **1. Backend foundation & workspaces** | P1 | P2 (Postgres swap) | Split from DB (P2) using an in-memory `ProjectRepository` so P1 ships immediately without Docker. |
| **2. Database architecture & persistence** | P2 | P4, P11, P13 | Introduced in P2 using `pgvector/pgvector:pg16` from Day 1; SQLite rejected to avoid a double migration. |
| **3. Secure file ops & Docker sandbox** | P3 | P10 (Node), P14 | Built *before* LangGraph (P4) and agents (P5) so agents always act through jailed, tested tools. |
| **4. LangGraph orchestration foundation** | P4 | P7 (HITL), P10 (`Send`) | Proven with deterministic stub nodes first, isolating checkpoint/resume bugs from LLM nondeterminism. |
| **5. Specialized agent roles & delegation** | P5 | P8 (QA/Review), P10 | Split by dependency (Spec/Planner/Engineer v0 in P5; skills in P6; QA/Reviewer in P8) so every phase stays $\le 2$ weeks. |
| **6. Skill-based capabilities (`SKILL.md`, Repo Map)** | P6 | P10 (`frontend-nextjs`, TS) | Applied immediately after Engineer v0 so prompt quality and context budgets are measured against v0 baselines. |
| **7. HITL & workflow control** | P7 | P8, P9, P10 | Redis + ARQ deferred from P3 to P7—the first phase where `interrupt()` requires worker exit and cross-process Pub/Sub. |
| **8. Generated software (FastAPI → full-stack)** | P9, P10 | — | Split into verified FastAPI MVP (P9) then full-stack + worktrees (P10), after P8's execution-grounded QA exists. |
| **9. Automated testing, correction & review** | P8 | P9 (smoke check) | Placed right after P7 so QA escalation gates can trigger real HITL interrupts. |
| **10. Next.js frontend & dashboard** | **P1 onward** | Every phase (P9 MVP) | **Moved from Phase 3 to Phase 1** via contract-first OpenAPI + MSW so both developers ship full-stack vertical slices from Day 1 and every backend feature ships with its UI. |
| **11. Real-time workflow visualization** | P4 | P5, P7, P8, P9, P10, P12 | Threaded incrementally as backend capabilities grow, letting both developers debug live agent graphs from P5 onward. |
| **12. RAG & knowledge management (+ MCP)** | P11 | P8 (error memory) | Placed after P10 so P8 error memory exists and P13 can measure before/after impact on full-stack generation. |
| **13. Agent & RAG evaluation** | P13 | P5/P8/P11 corpora | Placed *after* Observability (P12) because DeepEval trajectory metrics and failure triage rely on OTel traces. |
| **14. Observability, tracing & performance** | P12 | P2 (`llm_call_logs`), P9 | Placed before P13; Arize Phoenix runs under an opt-in profile so it saves ~1 GB RAM during Phases 1–11. |
| **15. Reliability, security & prod readiness** | P14 | P3, P7 | Hardens the system against real failure modes uncovered by P13 benchmarks; baseline sandbox/redaction security is already live from P0.1/P3. |
| **16. Final integration, demo & portfolio** | P15 | — | Packages zero-quota `DEMO_MODE`, final cross-provider benchmarks, walkthrough video, and `v1.0.0` release. |

---

## 5. Completed Foundation Summary

### Phase 0 — Environment & Provider-Independent LLM Gateway *(Completed)*

- **What was built**: Established the isolated Python 3.12 workspace (`uv` inside `backend/.venv`), pulled and verified Ollama `qwen2.5-coder:3b` (`1.9 GB`, CPU-first), and implemented the provider-independent `LLMGateway` in `backend/src/ai_factory/llm/` using LiteLLM Router, Pydantic v2 `BaseModel` schemas, and `pydantic-settings`.
- **Key capabilities delivered**: Capability-based routing aliases (`reasoning`, `coder`, `fast`, `local`), `CLOUD_FREE` vs. `LOCAL_ONLY` execution modes, Groq 6,000-token prompt promotion guard, structured JSON extraction with corrective retries, Rich CLI diagnostics (`status`, `smoke`), and baseline unit tests (`9/9` passing).
- **Historical Archive**: [Phase 0 Implementation Plan](archive/PHASE_0_IMPLEMENTATION.md)

### Phase 0.1 — Final LLM Gateway Stabilization & Two-Developer Planning *(Completed & Verified)*

- **What was hardened**: Closed all six Phase 0 gateway stability and safety gaps while consolidating project documentation into this unified two-developer plan:
  1. **Target-Level Ollama Concurrency Guard**: Moved fallback traversal into `LLMGateway` so `self._local_semaphore` (`max_concurrency=1`) strictly gates *both* direct `local` calls and `CLOUD_FREE` → `local` fallbacks.
  2. **Deterministic Resilience & Cooldowns**: Explicit error classification (`429`, `500`, `503`, timeouts, auth, bad requests), shared model cooldown tracking, and deterministic `FakeRouter` + fake-clock test coverage.
  3. **Code-Aware Token Estimation**: Replaced naive `chars / 3.5` with a code/JSON/CJK/emoji-aware estimator and separated actual provider usage from estimated token counts in `TokenUsage`.
  4. **Explicit OpenRouter Free Configuration**: Added configurable primary and secondary OpenRouter `:free` fallback models with clear `.env.example` documentation.
  5. **Database-Less Usage Tracking**: Added lightweight in-memory + optional append-only JSONL usage telemetry (`logs/llm_usage.jsonl`) ready to swap into Postgres `llm_call_logs` in Phase 2.
  6. **Recursive Secret Redaction**: Upgraded `SecretRedactingFilter` and `LLMGatewayError` to scrub keys recursively across nested dicts/lists, exception chains, headers (`Authorization`, `x-api-key`, `x-goog-api-key`), and URL query strings.
- **Verification & Reference**: [Phase 0.1 Stabilization Report](PHASE_0_1_STABILIZATION_REPORT.md)

---

## 6. Detailed Phase-by-Phase Execution Plan (Phases 1–8)

### Phase 1 — Backend API Foundation, Project Workspaces & Frontend Foundation

#### Duration
**1.5 weeks** (Cumulative weeks: `0 → 1.5`) · **Branch**: `phase/phase-1-api-frontend-foundation`

#### Objective
Deliver a versioned FastAPI HTTP control plane that manages projects and path-jailed workspace directories on disk, alongside a production-grade Next.js command-centre shell consuming it through OpenAPI-generated TypeScript types, with GitHub Actions CI green from the very first pull request.

#### Why this phase matters
- **Contract-first velocity**: Freezing an OpenAPI schema on Day 1 and generating TypeScript clients + MSW mocks means Developer 2 builds real UI flows immediately without waiting for backend routes to finish.
- **No Day-1 Docker blocker**: Using an in-memory `ProjectRepository` behind a clean Python `Protocol` lets both developers validate API layering, CORS, error envelopes, and workspace filesystem safety before installing Docker and PostgreSQL in Phase 2.
- **Early CI safety net**: Two developers merging daily need automated `ruff`, `pytest`, ESLint, `tsc --noEmit`, and Vitest checks from PR #1.

#### Prerequisites
- Phase 0 is complete and Phase 0.1 stabilization is implemented (`uv run pytest -v` passing in `backend/`; final verification report pending).
- Node.js 22 LTS and `pnpm` available locally for **both developers** (project-local `frontend/node_modules`).
- Active repository access on GitHub (`iamVishnuP/agent-factory`) with Phase Integrator (**Developer 1**) cutting `phase/phase-1-api-frontend-foundation` from `main`.

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 18 h Backend/AI + 16 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P1-D1-01` | Research FastAPI app-factory, lifespan, DI, and async testing; write ADR-001 "API layering (routers → services → repositories)" | R | 3 | Phase 0.1 |
| `P1-D1-02` | FastAPI app factory `ai_factory/api/app.py`, lifespan wiring `Settings` + `LLMGateway` singleton, CORS for `localhost:3000`, `/api/v1` router | I | 5 | `P1-D1-01` |
| `P1-D1-03` | Middleware: request-ID, structured access logging through the P0.1 recursive redactor, RFC 7807 `problem+json` error envelope | I | 4 | `P1-D1-02` |
| `P1-D1-04` | System endpoints `/health`, `/ready`, `/api/v1/providers` (gateway `ProviderStatus` + P0.1 usage tracker) | I | 3 | `P1-D1-02` |
| `P1-D1-05` | Design system: Tailwind v4 `@theme` OKLCH tokens from `DESIGN_SYSTEM.md` (dark default + light), shadcn primitives (Button, Card, Dialog, Input, Table, Badge, Toast) | I | 6 | `P1-D2-05` |
| `P1-D1-06` | Command-centre app shell: sidebar for the 13 planned screens (placeholders), theme provider, `<MotionConfig reducedMotion="user">` | I | 4 | `P1-D1-05` |
| `P1-D1-07` | MSW mock server with handlers and fixtures for projects/providers/health | I | 3 | `P1-D2-06` |
| `P1-D1-08` | Vitest + RTL component tests; Playwright smoke (shell renders; create project via MSW and via real API) | T | 3 | `P1-D2-07` |
| `P1-D1-09` | Review Dev 2's Track B full-stack PRs (Projects API, codegen, CI); update `backend/README.md` | D | 2 | `P1-D2-06`, `P1-D2-09` |
| `P1-D1-10` | ⇄ `scripts/export_openapi.py` committing an `openapi.json` snapshot; fix drift found by Dev 2 | X | 1 | `P1-D2-03` |
| | **Developer 1 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 1)**:
  - **`P1-D1-01` (3 h | R)**:
    - *Technical explanation*: Explore FastAPI's `lifespan` async context manager (replacing deprecated `on_event` hooks), dependency injection via `Depends`, and `httpx.AsyncClient(transport=ASGITransport(app=app))` for fast in-process async tests. Document the 3-layer separation (HTTP routers → business services → repository protocols) so swapping in-memory storage for PostgreSQL in Phase 2 requires zero router changes.
    - *Expected output*: `docs/adr/ADR-001-api-layering.md` approved by Developer 2.
  - **`P1-D1-02` (5 h | I)**:
    - *Technical explanation*: Build `create_app()` in `backend/src/ai_factory/api/app.py` that initializes `Settings` and a single shared `LLMGateway` instance on `app.state`, enables CORS strictly for `http://localhost:3000`, and mounts versioned `/api/v1` routers.
    - *Expected output*: Runnable FastAPI app factory serving via `uv run uvicorn ai_factory.api.app:create_app --factory`.
  - **`P1-D1-03` (4 h | I)**:
    - *Technical explanation*: Add HTTP middleware generating a `X-Request-ID` correlation header per request, emitting structured access logs scrubbed by Phase 0.1's `SecretRedactingFilter`, and catching domain/validation errors into standard RFC 7807 `application/problem+json` payloads (`type`, `title`, `status`, `detail`, `instance`).
    - *Expected output*: Request-ID + logging middleware and global exception handlers returning consistent `problem+json` responses.
  - **`P1-D1-04` (3 h | I)**:
    - *Technical explanation*: Expose `/health` (liveness), `/ready` (readiness including local Ollama probe status), and `GET /api/v1/providers` surfacing live `ProviderStatus` (cooldown remaining, model aliases, availability) and Phase 0.1 usage tracker summaries.
    - *Expected output*: System & provider status routes with Pydantic v2 response schemas.
  - **`P1-D1-05` (6 h | I)**:
    - *Technical explanation*: Configure Tailwind v4 `@theme` OKLCH color tokens (dark engineering-console default plus accessible light theme) matching [DESIGN_SYSTEM.md](design/DESIGN_SYSTEM.md), and install/style core accessible shadcn/ui Radix primitives (Button, Card, Dialog, Input, Table, Badge, Toast).
    - *Expected output*: Design tokens CSS and reusable `components/ui/` primitives with WCAG AA contrast.
  - **`P1-D1-06` (4 h | I)**:
    - *Technical explanation*: Build the persistent command-centre shell with a collapsible sidebar listing the 13 planned screens (marking upcoming routes cleanly), dark/light theme provider, and global `<MotionConfig reducedMotion="user">` wrapper honoring OS accessibility settings.
    - *Expected output*: App layout and navigation shell across desktop (`>= 1280px`), tablet, and mobile viewports.
  - **`P1-D1-07` (3 h | I)**:
    - *Technical explanation*: Configure **MSW (Mock Service Worker)** handlers and realistic fixtures for `/health`, `/api/v1/providers`, and `/api/v1/projects`, gated by an env toggle so frontend dev and Playwright tests work offline.
    - *Expected output*: `frontend/src/mocks/` handlers and browser/Node test worker setup.
  - **`P1-D1-08` (3 h | T)**:
    - *Technical explanation*: Write Vitest + React Testing Library unit tests for form validation and status rendering, plus Playwright smoke tests verifying shell navigation and project creation against both MSW and the live FastAPI backend.
    - *Expected output*: Passing `pnpm test` (Vitest) and Playwright smoke spec.
  - **`P1-D1-09` (2 h | D)**:
    - *Technical explanation*: Review Developer 2's OpenAPI codegen, MSW mock setup, and GitHub Actions CI PRs for backend accuracy; document backend startup and OpenAPI export commands.
    - *Expected output*: PR reviews completed and `backend/README.md` updated.
  - **`P1-D1-10` (1 h | X | ⇄ Swing)**:
    - *Technical explanation*: Create `scripts/export_openapi.py` to dump FastAPI's generated OpenAPI JSON deterministically without running a live server, and resolve any schema drift flagged by Developer 2's TypeScript client.
    - *Expected output*: `scripts/export_openapi.py` and committed `openapi.json` snapshot.

- **Developer 1 Total Hours**: `34 h` individual (`18 h` BE + `16 h` FE) + `6 h` shared = **`40 h`**

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 16 h Backend/AI + 18 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P1-D2-01` | Research App Router conventions (server vs client components for a streaming dashboard), pnpm, Tailwind v4 + shadcn setup, low-RAM dev settings; ADR-002 | R | 3 | Phase 0.1 |
| `P1-D2-02` | Workspace manager service: slugging, `WORKSPACES_DIR` setting, create/list/archive workspace directories with `project.json` metadata | I | 6 | `P1-D1-02` |
| `P1-D2-03` | Projects CRUD API with `ProjectRepository` protocol + in-memory implementation (Postgres swap in P2) | I | 5 | `P1-D2-02`, `P1-S-01` |
| `P1-D2-04` | pytest: API tests through httpx `ASGITransport`, workspace tests with `tmp_path`, error-envelope tests; ruff clean | T | 5 | `P1-D1-03, P1-D1-04, P1-D2-02, P1-D2-03` |
| `P1-D2-05` | Scaffold `frontend/` (Next.js, TS strict, ESLint, Prettier, path aliases, `NEXT_PUBLIC_API_BASE_URL`) | I | 3 | `P1-D2-01` |
| `P1-D2-06` | API pipeline: `openapi-typescript` + `openapi-fetch` client generated from `openapi.json`, `pnpm gen:api`, TanStack Query provider | I | 4 | `P1-S-01`, `P1-D1-10` |
| `P1-D2-07` | Screens: Projects list + create dialog; Provider Status page (per-provider cooldown, usage, availability) | I | 5 | `P1-D1-06, P1-D2-06, P1-D1-07` |
| `P1-D2-08` | Review Dev 1's Track A full-stack PRs (FastAPI core, design system, MSW); update `frontend/README.md` | D | 1 | `P1-D2-03` |
| `P1-D2-09` | ⇄ GitHub Actions CI: backend job (`uv sync`, ruff, pytest) + frontend job (lint, `tsc --noEmit`, vitest) with caching | X | 2 | `P1-D2-05` |
| | **Developer 2 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 2)**:
  - **`P1-D2-01` (3 h | R)**:
    - *Technical explanation*: Evaluate Next.js App Router boundaries (keeping layout/shell in Server Components and interactive SSE/query panels in `'use client'` boundaries), Tailwind v4 CSS-first `@theme` config, and Turbopack memory behavior on 16 GB Windows RAM.
    - *Expected output*: `docs/adr/ADR-002-frontend-foundation.md`.
  - **`P1-D2-02` (6 h | I)**:
    - *Technical explanation*: Implement `WorkspaceManager` with `WORKSPACES_DIR` configuration, safe slug normalization (preventing `..` or OS-reserved characters), directory creation/listing/archiving, and atomic `project.json` metadata persistence inside each workspace.
    - *Expected output*: `backend/src/ai_factory/api/services/workspace_manager.py` guaranteeing all project folders remain inside `WORKSPACES_DIR`.
  - **`P1-D2-03` (5 h | I)**:
    - *Technical explanation*: Define a `ProjectRepository` Python `Protocol` (interface) and an in-memory implementation backed by `WorkspaceManager`, powering `POST/GET/PATCH/DELETE /api/v1/projects`.
    - *Expected output*: Projects CRUD router, service, and repository protocol ready for Phase 2's PostgreSQL swap.
  - **`P1-D2-04` (5 h | T)**:
    - *Technical explanation*: Write fast unit/API tests using `httpx.ASGITransport` (no live port binding needed) and `pytest`'s `tmp_path` fixture for workspace isolation, verifying `problem+json` payloads and `ruff` cleanliness.
    - *Expected output*: Passing `pytest` suite covering API routes, workspace slugging/jailing, and error envelopes; `ruff check` and `ruff format --check` pass with 0 errors.
  - **`P1-D2-05` (3 h | I)**:
    - *Technical explanation*: Initialize `frontend/` with Node 22 LTS, `pnpm`, Next.js App Router, React 19, strict TypeScript (`"strict": true`, `"noUncheckedIndexedAccess": true`), ESLint, Prettier, `@/*` path aliases, and `.env.local.example` defining `NEXT_PUBLIC_API_BASE_URL`.
    - *Expected output*: Clean `frontend/` scaffold compiling with `pnpm tsc --noEmit`.
  - **`P1-D2-06` (4 h | I)**:
    - *Technical explanation*: Wire `openapi-typescript` to generate `src/lib/api/schema.d.ts` from `openapi.json` via `pnpm gen:api`, create a typed `openapi-fetch` client, and configure a root `QueryClientProvider` (TanStack Query).
    - *Expected output*: Zero-manual-types API client pipeline (`pnpm gen:api`) and TanStack Query setup.
  - **`P1-D2-07` (5 h | I)**:
    - *Technical explanation*: Implement the Projects list page with a Create Project modal dialog, and the Provider Status screen displaying per-provider cooldown timers, token/request usage, and availability badges.
    - *Expected output*: Functional Projects and Provider Status pages backed by TanStack Query hooks.
  - **`P1-D2-08` (1 h | D)**:
    - *Technical explanation*: Review Developer 1's FastAPI PRs from a frontend consumer perspective (checking field names, pagination shapes, and `problem+json` error messages) and document frontend setup/scripts.
    - *Expected output*: PR reviews logged and `frontend/README.md` created.
  - **`P1-D2-09` (2 h | X | ⇄ Swing)**:
    - *Technical explanation*: Author `.github/workflows/ci.yml` running parallel `backend` (`uv sync`, `ruff check`, `ruff format --check`, `pytest`) and `frontend` (`pnpm lint`, `tsc --noEmit`, `vitest`) jobs with `uv` and `pnpm` store caching.
    - *Expected output*: Green GitHub Actions CI workflow running automatically on PRs.

- **Developer 2 Total Hours**: `34 h` individual (`16 h` BE + `18 h` FE) + `6 h` shared = **`40 h`** · **Workload Balance**: `40 h` vs `40 h` = **`0.0%` variance** ✔

#### Shared tasks
*(Hours count once for each developer — **6 h each**)*

| ID | Shared Activity | Hrs | Participants & Outcome |
| :--- | :--- | :---: | :--- |
| `P1-S-01` | Kickoff & OpenAPI v0 contract freeze | 2 | Both developers agree on exact `/health`, `/ready`, `/api/v1/providers`, and `/api/v1/projects` schemas + `problem+json` error format before parallel implementation. |
| `P1-S-02` | Integration checkpoint: real UI ↔ real API | 2 | Run Next.js (`localhost:3000`) directly against Uvicorn (`localhost:8000`); verify CORS headers, create/list project round-trips, and fix any OpenAPI drift. |
| `P1-S-03` | Phase demo, retrospective & doc updates | 2 | Demo live project creation + provider status, record `est:Nh` vs `act:Nh` hours, and update `PROJECT_STATUS.md` and `CHANGELOG.md`. |

#### Parallel work

- **Developer 1 (Track A — Full-Stack)** builds the FastAPI app factory, request-ID/redaction/`problem+json` middleware, `/health`/`/ready`/`/providers` endpoints, and `export_openapi.py` on the backend, alongside the Tailwind v4 OKLCH design system, shadcn/ui primitives, command-centre app shell, MSW mock server, and Vitest/Playwright smoke tests on the frontend.
- **Developer 2 (Track B — Full-Stack)** builds `WorkspaceManager`, the `ProjectRepository` protocol + Projects CRUD API, and backend `pytest`/`httpx` tests, alongside the Next.js `frontend/` scaffold, `openapi-typescript` + TanStack Query pipeline, Projects & Provider Status screens, and GitHub Actions CI.
- Both developers unblock each other via the Day 1 frozen OpenAPI v0 contract (`P1-S-01`) and MSW mocks.

#### Integration checkpoints
- **IC-1 (End of Week 1 / Day 5)**: `scripts/export_openapi.py` produces `openapi.json`, and Developer 2 runs `pnpm gen:api`—generated TypeScript types compile cleanly with zero manual edits.
- **IC-2 (`P1-S-02` / Day 7)**: MSW is turned off and the real Projects page creates and reads jailed workspace directories through the live FastAPI API.

#### Weekly / Day-by-Day Schedule
*(1.5 weeks = 8 working days at ~5 hrs/day ≈ 40 h planned)*

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Joint / Checkpoint |
| :--- | :--- | :--- | :--- |
| **Day 1 (Mon W1)** | Cut phase branch; `P1-D1-01` FastAPI/lifespan research & ADR-001 (3h) | `P1-D2-01` App Router/Tailwind v4 research & ADR-002 (3h) | **`P1-S-01`** Kickoff & OpenAPI v0 freeze (2h) |
| **Day 2 (Tue W1)** | `P1-D1-02` FastAPI app factory + lifespan + CORS (5h) | `P1-D2-05` Scaffold `frontend/` (3h); start `P1-D2-09` CI workflow (2h) | Async Contract PR review |
| **Day 3 (Wed W1)** | `P1-D1-03` Request-ID, redaction & `problem+json` middleware (4h); start `P1-D1-04` (1h); `P1-D1-05` Tailwind v4 OKLCH tokens + shadcn primitives (5h) | — | — |
| **Day 4 (Thu W1)** | Finish `P1-D1-04` `/health`, `/ready`, `/providers` (2h); Finish `P1-D1-05` (1h); `P1-D1-06` Command-centre shell + sidebar + MotionConfig (4h) | start `P1-D2-02` WorkspaceManager (3h) | — |
| **Day 5 (Fri W1)** | — | Finish `P1-D2-02` (3h); `P1-D2-03` Projects CRUD (2h); `P1-D2-06` `openapi-typescript` + TanStack Query (4h) | **IC-1**: `export_openapi.py` compiles with `pnpm gen:api` |
| **Day 6 (Mon W2)** | `P1-D1-10` `export_openapi.py` drift fix (1h); `P1-D1-07` MSW mock handlers (3h) | Finish `P1-D2-03` (3h); start `P1-D2-04` tests (1h); start `P1-D2-07` Projects + Providers UI (2h) | — |
| **Day 7 (Tue W2)** | `P1-D1-08` Vitest + Playwright smoke (2h) | Finish `P1-D2-04` pytest/httpx/ruff tests (4h); Finish `P1-D2-07` (3h) | **`P1-S-02` / IC-2**: Live UI ↔ API integration (2h) |
| **Day 8 (Wed W2)** | `P1-D1-09` Review Dev 2 PRs + `backend/README.md` (2h); Finish `P1-D1-08` Playwright live check (1h) | `P1-D2-08` Review + `frontend/README.md` (1h) | **`P1-S-03`** Phase demo, retro & `main` PR (2h) |


#### Deliverables
- Backend: `backend/src/ai_factory/api/` (app factory, middleware, system/provider/project routers, `WorkspaceManager`, `ProjectRepository`), `scripts/export_openapi.py`, `openapi.json`, `backend/README.md`, `docs/adr/ADR-001-api-layering.md`.
- Frontend: `frontend/` (Next.js App Router shell, OKLCH design tokens, shadcn/ui primitives, `openapi-fetch` + TanStack Query client, MSW handlers, Projects & Provider Status pages, Vitest + Playwright smoke), `frontend/README.md`, `docs/adr/ADR-002-frontend-foundation.md`.
- Automation: `.github/workflows/ci.yml` running backend + frontend checks on every PR.

#### Acceptance criteria
1. `uv run uvicorn ai_factory.api.app:create_app --factory` starts without Docker and responds `200 OK` on `/health`.
2. `POST /api/v1/projects` creates a validated workspace directory strictly inside `WORKSPACES_DIR` with a `project.json` file; path-traversal names are rejected with `problem+json`.
3. `pnpm dev` renders the command-centre shell, displays real projects from FastAPI, and shows live Gateway `ProviderStatus`.
4. GitHub Actions CI passes all jobs (`ruff check`, `ruff format --check`, `pytest`, `pnpm lint`, `tsc --noEmit`, `vitest`), and the Playwright smoke test passes against the real API.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters FastAPI lifespan singletons, RFC 7807 error envelopes, secret-redacting access logging, Tailwind v4 OKLCH design tokens, accessible shadcn/ui primitives, MSW mocking, and Vitest/Playwright testing.
- **Developer 2 (Full-Stack Track B)**: Masters path-jailed workspace management, repository protocols for clean DB swapping, `httpx.ASGITransport` testing, Next.js App Router scaffolding, `openapi-typescript` codegen, TanStack Query, and dual-stack GitHub Actions CI.

#### Risks and blockers
- **OpenAPI drift between Python schemas and TypeScript client**: *Mitigation*: Run `scripts/export_openapi.py` + `pnpm gen:api` at IC-1 and fail CI if `openapi.json` is stale.
- **CORS / localhost port mismatches on Windows**: *Mitigation*: Explicitly allow `http://localhost:3000` and `http://127.0.0.1:3000` in FastAPI CORS config and document `NEXT_PUBLIC_API_BASE_URL` in `.env.local.example`.
- **1.5-week overrun buffer**: *Mitigation*: Per de-scope order, trim Provider Status visual polish first—never cut the OpenAPI codegen pipeline or CI.

#### GitHub workflow
- **Phase branch**: `phase/phase-1-api-frontend-foundation` (cut from `main` by Developer 1).
- **Feature branches**: `feature/api-app-factory`, `feature/api-workspaces-projects`, `feature/ui-design-system-shell`, `feature/ui-openapi-msw-pages`, `chore/github-actions-ci`.
- **Merge sequence**: Contract PR (`P1-S-01` OpenAPI v0) → CI PR (`P1-D2-09`) → parallel backend/frontend feature PRs (squashed into phase branch after partner approval + green CI) → final `phase/phase-1-api-frontend-foundation` → `main` PR reviewed by Developer 2.

#### Phase completion checklist
- [ ] `ADR-001` and `ADR-002` committed and reviewed.
- [ ] `/health`, `/ready`, `/api/v1/providers`, and `/api/v1/projects` CRUD tested with `httpx.ASGITransport`.
- [ ] `openapi.json` exported and `pnpm gen:api` runs with zero diff.
- [ ] MSW mocks and live API mode both verified by Playwright smoke tests.
- [ ] GitHub Actions CI green on the phase branch with zero secrets committed.
- [ ] `PROJECT_STATUS.md` and `CHANGELOG.md` updated; phase branch merged into `main`.

---

### Phase 2 — Database Architecture & Persistence

#### Duration
**1.5 weeks** (Cumulative weeks: `1.5 → 3.0`) · **Branch**: `phase/phase-2-database-persistence`

#### Objective
Replace Phase 1's in-memory store with durable **PostgreSQL 16 (`pgvector/pgvector:pg16`)** persistence via SQLAlchemy 2.0 async and Alembic migrations covering projects, runs, tasks, artifacts, approval gates, and LLM call logs—paired with a real-DB test harness, Schemathesis contract testing, and persistent multi-step Project Creation & Workspace screens.

#### Why this phase matters
- **Why Docker + PostgreSQL arrive here**: Phase 1's in-memory repository loses all projects on server restart, Phase 4 requires LangGraph's `AsyncPostgresSaver`, and Phase 3 needs Docker anyway. Starting directly with `pgvector/pgvector:pg16` (instead of SQLite) avoids a painful second database migration later when `pgvector` and `JSONB` columns are required.
- **Hardware protection early**: Installing Docker Desktop (WSL2) while the stack only runs Postgres lets us tune `.wslconfig` (`memory=6GB`, `processors=4`) immediately on our 16 GB RAM laptop.

#### Prerequisites
- Phase 1 merged into `main` with green CI.
- **Docker Desktop (WSL2 backend)** installed on Windows with `.wslconfig` memory cap configured.

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 17 h Backend/AI + 17 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P2-D1-01` | Research TanStack Query pagination/optimistic updates and Schemathesis; review the ERD from the screens' query needs and give index feedback | R | 3 | Phase 1 |
| `P2-D1-02` | `ai_factory/db/`: engine/session factory, models `projects`, `runs`, `tasks`, `artifacts`, `approval_gates`, `llm_call_logs` with the indexes from `DATABASE_ARCHITECTURE.md` | I | 7 | `P2-D2-02` |
| `P2-D1-03` | Alembic setup + initial migration (incl. `CREATE EXTENSION vector`) | I | 3 | `P2-D1-02` |
| `P2-D1-04` | Async sink persisting the P0.1 usage tracker into `llm_call_logs` (DB-less mode kept as fallback) | I | 4 | `P2-D1-03` |
| `P2-D1-05` | Project Workspace page `projects/[id]` (tabs: Overview, Files, Runs, Settings) + run history table (TanStack Table, server pagination) | I | 7 | `P2-D2-05` |
| `P2-D1-06` | Optimistic mutations; loading/empty/error states; toasts mapped from `problem+json` | I | 4 | `P2-D1-05` |
| `P2-D1-07` | Update `DATABASE_ARCHITECTURE.md` and `DATABASE_ERD.md` to as-built; review Dev 2 PRs | D | 2 | `P2-D2-04` |
| `P2-D1-08` | ⇄ `scripts/seed_demo.py` loading Dev 2's shared fixture dataset | X | 1 | `P2-D2-07` |
| `P2-D1-09` | ⇄ `scripts/dev.ps1` (start db → migrate → backend → frontend) + CI Postgres service configuration | X | 3 | `P2-D1-03` |
| | **Developer 1 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 1)**:
  - **`P2-D1-01` (3 h | R)**:
    - *Technical explanation*: Research TanStack Query `keepPreviousData` server pagination and optimistic cache updates, plus **Schemathesis** (property-based API fuzzing against an OpenAPI spec). Audit Developer 1's ERD against UI query patterns (e.g., sorting runs by `created_at` per `project_id`) to request needed composite indexes early.
    - *Expected output*: Short spike note + ERD index feedback shared in `P2-S-01`.
  - **`P2-D1-02` (7 h | I)**:
    - *Technical explanation*: Implement `backend/src/ai_factory/db/` containing the async engine/sessionmaker and ORM models (`projects`, `runs`, `tasks`, `artifacts`, `approval_gates`, `llm_call_logs`) with all foreign keys, `JSONB` columns, and indexes defined in [DATABASE_ARCHITECTURE.md](architecture/DATABASE_ARCHITECTURE.md).
    - *Expected output*: Cleanly typed SQLAlchemy 2.0 declarative models matching the ERD.
  - **`P2-D1-03` (3 h | I)**:
    - *Technical explanation*: Initialize Alembic with async `env.py`, enable `CREATE EXTENSION IF NOT EXISTS vector`, and generate the initial `0001_initial_schema` migration.
    - *Expected output*: `backend/alembic/` configuration and reversible `0001` migration passing `upgrade head` and `downgrade base`.
  - **`P2-D1-04` (4 h | I)**:
    - *Technical explanation*: Add an async telemetry sink that writes Phase 0.1 `UsageRecord` events into `llm_call_logs` when a DB session is configured, while keeping the Phase 0.1 DB-less in-memory/JSONL mode intact for CLI and unit tests.
    - *Expected output*: `llm_call_logs` populated automatically on gateway calls when running under FastAPI.
  - **`P2-D1-05` (7 h | I)**:
    - *Technical explanation*: Implement the `projects/[id]` workspace route with persistent Overview, Files (placeholder for Phase 3), Runs, and Settings tabs, plus a TanStack Table Run History view wired to server-side pagination/sorting.
    - *Expected output*: Dynamic workspace pages rendering real project metadata and paginated run history.
  - **`P2-D1-06` (4 h | I)**:
    - *Technical explanation*: Add optimistic UI updates on project edits/deletions with rollback on error, skeleton loading states, empty-state illustrations, and user-friendly toast notifications parsed from FastAPI's `problem+json` responses.
    - *Expected output*: Polished mutation feedback and error mapping across all Phase 2 UI routes.
  - **`P2-D1-07` (2 h | D)**:
    - *Technical explanation*: Reconcile [DATABASE_ARCHITECTURE.md](architecture/DATABASE_ARCHITECTURE.md) and [DATABASE_ERD.md](diagrams/DATABASE_ERD.md) with actual column types/indexes, and review Developer 2's wizard, workspace, and CI PRs.
    - *Expected output*: Updated DB docs and PR approvals.
  - **`P2-D1-08` (1 h | X | ⇄ Swing)**:
    - *Technical explanation*: Write `scripts/seed_demo.py` to idempotently insert Developer 2's shared JSON demo fixtures into PostgreSQL for local dev and demos.
    - *Expected output*: Idempotent seed script runnable via `uv run python scripts/seed_demo.py`.
  - **`P2-D1-09` (3 h | X | ⇄ Swing)**:
    - *Technical explanation*: Create `scripts/dev.ps1` for Windows PowerShell to orchestrate `docker compose up -d db`, `alembic upgrade head`, Uvicorn, and Next.js dev server in one workflow, and add the Postgres `services:` block to CI.
    - *Expected output*: `scripts/dev.ps1` and Postgres-enabled CI runner.

- **Developer 1 Total Hours**: `34 h` individual (`17 h` BE + `17 h` FE) + `6 h` shared = **`40 h`**

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 17 h Backend/AI + 17 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P2-D2-01` | Research SQLAlchemy 2.0 async sessions, Alembic autogenerate pitfalls, asyncpg on Windows; ADR-003 "Postgres-only persistence" | R | 3 | Phase 1 |
| `P2-D2-02` | `docker-compose.yml` `db` service (`mem_limit`, healthcheck, named volume, `127.0.0.1` bind), DB vars in `.env.example`, `.wslconfig` guidance | I | 3 | `P2-D2-01` |
| `P2-D2-03` | Postgres `ProjectRepository` + `RunRepository`, DI swap from in-memory, pagination/filtering | I | 5 | `P2-D1-03` |
| `P2-D2-04` | Integration tests against disposable Postgres (per-test transaction rollback), migration up/down test | T | 6 | `P2-D2-03`, `P2-D1-04` |
| `P2-D2-05` | Project Creation Wizard (name/description → target stack [full-stack disabled until P10] → LLM mode `CLOUD_FREE`/`LOCAL_ONLY` → review) with zod validation | I | 7 | `P2-S-01` |
| `P2-D2-06` | Playwright: wizard → project persisted → survives backend restart; Vitest for wizard validation | T | 4 | `P2-D1-06` |
| `P2-D2-07` | Shared demo fixture dataset (JSON) used by MSW and the seed script; review Dev 1 DB PRs | D | 2 | `P2-D1-02` |
| `P2-D2-08` | ⇄ Schemathesis contract-test job against API + Postgres service container in CI | T | 4 | `P2-D2-03` |
| | **Developer 2 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 2)**:
  - **`P2-D2-01` (3 h | R)**:
    - *Technical explanation*: Research SQLAlchemy 2.0 `AsyncSession` lifecycle rules (`expire_on_commit=False` to prevent implicit lazy-load errors), `asyncpg` behavior on Windows/WSL2, and Alembic `env.py` async configuration. Record why SQLite is rejected in ADR-003.
    - *Expected output*: `docs/adr/ADR-003-postgres-persistence.md`.
  - **`P2-D2-02` (3 h | I)**:
    - *Technical explanation*: Create root `docker-compose.yml` defining the `db` service (`pgvector/pgvector:pg16`) bound strictly to `127.0.0.1:5432`, capped with `mem_limit: 768m`, healthchecked with `pg_isready`, and backed by a named volume. Update `.env.example` and `.wslconfig` documentation in [ENVIRONMENT_SETUP.md](reference/ENVIRONMENT_SETUP.md).
    - *Expected output*: Working `docker compose up -d db` staying well within RAM limits.
  - **`P2-D2-03` (5 h | I)**:
    - *Technical explanation*: Implement `PostgresProjectRepository` and `PostgresRunRepository` honoring Phase 1's `ProjectRepository` protocol, wire FastAPI DI to use them, and add offset/limit pagination and status filtering.
    - *Expected output*: Persistent CRUD + paginated list endpoints surviving API restarts.
  - **`P2-D2-04` (6 h | T)**:
    - *Technical explanation*: Build a `pytest` Postgres integration fixture using per-test transaction rollbacks so tests stay fast and isolated, plus an Alembic up/down round-trip verification test.
    - *Expected output*: Passing DB integration suite marked cleanly for CI Postgres service execution.
  - **`P2-D2-05` (7 h | I)**:
    - *Technical explanation*: Build a 4-step Project Creation Wizard using `react-hook-form` + `zod` schema validation: (1) Name & description, (2) Target stack (`FastAPI` active; `Full-Stack` visibly disabled with a Phase 10 badge), (3) LLM mode (`CLOUD_FREE` vs `LOCAL_ONLY`), and (4) Review & submit.
    - *Expected output*: Accessible multi-step wizard component integrated into the Projects flow.
  - **`P2-D2-06` (4 h | T)**:
    - *Technical explanation*: Write Vitest tests for `zod` wizard validation rules and a Playwright test verifying that a project created through the wizard persists across a simulated backend restart.
    - *Expected output*: Passing Vitest + Playwright persistence test suite.
  - **`P2-D2-07` (2 h | D)**:
    - *Technical explanation*: Author a canonical JSON fixture dataset (sample projects, runs, and provider logs) consumed identically by MSW handlers and Developer 1's `seed_demo.py`; review Developer 1's SQLAlchemy/Alembic PRs.
    - *Expected output*: Shared `fixtures/demo_seed.json` and PR reviews.
  - **`P2-D2-08` (4 h | T | ⇄ Swing)**:
    - *Technical explanation*: Add a Schemathesis fuzzing step to GitHub Actions that spins up FastAPI against the CI Postgres container and validates every endpoint against `openapi.json` for 500s or schema mismatches.
    - *Expected output*: Automated Schemathesis job in `.github/workflows/ci.yml`.

- **Developer 2 Total Hours**: `34 h` individual (`17 h` BE + `17 h` FE) + `6 h` shared = **`40 h`** · **Workload Balance**: `40 h` vs `40 h` = **`0.0%` variance** ✔

#### Shared tasks
*(Hours count once for each developer — **6 h each**)*

| ID | Shared Activity | Hrs | Participants & Outcome |
| :--- | :--- | :---: | :--- |
| `P2-S-01` | Kickoff: DB schema & pagination contract freeze | 2 | Agree on SQLAlchemy tables/indexes, pagination query params (`limit`, `offset`, `total`), and updated OpenAPI types. |
| `P2-S-02` | Integration checkpoint: live Postgres persistence | 2 | Run `scripts/dev.ps1`, create projects through the wizard, restart Uvicorn, and confirm persistence + `llm_call_logs` writes. |
| `P2-S-03` | Phase demo, retrospective & doc updates | 2 | Demo full persistence + Schemathesis green CI, review `est:Nh` vs `act:Nh`, update `PROJECT_STATUS.md` and `CHANGELOG.md`. |

#### Parallel work

- **Developer 1 (Track A — Full-Stack)** builds the SQLAlchemy 2.0 ORM models, `llm_call_logs` async usage sink, and `seed_demo.py` on the backend, alongside the Project Workspace `projects/[id]` page (TanStack Table), optimistic mutations/`problem+json` toasts, and `scripts/dev.ps1` + CI Postgres config.
- **Developer 2 (Track B — Full-Stack)** configures Docker Compose `db`, Alembic migrations (with `CREATE EXTENSION vector`), Postgres `ProjectRepository`/`RunRepository`, and rollback-isolated DB integration tests on the backend, alongside the Project Creation Wizard (`react-hook-form` + `zod`), Schemathesis CI job, and Playwright persistence tests.

#### Integration checkpoints
- **IC-1 (End of Week 1 / Day 5)**: Alembic migration `0001` runs cleanly and Schemathesis validates the Postgres-backed API with zero schema violations.
- **IC-2 (`P2-S-02` / Day 7)**: `scripts/dev.ps1` boots the entire stack; a project created in the browser wizard survives a backend restart.

#### Weekly / Day-by-Day Schedule
*(1.5 weeks = 8 working days)*

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Joint / Checkpoint |
| :--- | :--- | :--- | :--- |
| **Day 1 (Mon W1)** | `P2-D1-01` TanStack Query/Schemathesis research & ERD audit (3h) | `P2-D2-01` Async SQLAlchemy/Alembic research & ADR-003 (3h) | **`P2-S-01`** Schema & contract freeze (2h) |
| **Day 2 (Tue W1)** | start `P2-D1-02` models (2h) | `P2-D2-02` Compose `db` + `.wslconfig` docs (3h); `P2-D2-05` Project Creation Wizard steps & zod schemas (5h) | — |
| **Day 3 (Wed W1)** | Finish `P2-D1-02` ORM models & indexes (5h); start `P2-D1-05` `projects/[id]` tabs (3h) | Finish `P2-D2-05` (2h) | Review ORM PR |
| **Day 4 (Thu W1)** | `P2-D1-03` Alembic init + `0001` migration (3h); Finish `P2-D1-05` + TanStack Table (4h) | start `P2-D2-03` Postgres repos (2h); `P2-D2-07` demo fixtures (1h) | — |
| **Day 5 (Fri W1)** | `P2-D1-04` `llm_call_logs` sink (2h); `P2-D1-09` `dev.ps1` + CI Postgres (3h) | Finish `P2-D2-03` (3h); start `P2-D2-08` Schemathesis (2h) | **IC-1**: Schemathesis passes against real API + DB |
| **Day 6 (Mon W2)** | Finish `P2-D1-04` (2h); `P2-D1-06` optimistic mutations & error toasts (3h) | `P2-D2-04` Postgres rollback tests (3h); Finish `P2-D2-08` (2h) | — |
| **Day 7 (Tue W2)** | `P2-D1-08` `seed_demo.py` (1h); Finish `P2-D1-06` (1h) | Finish `P2-D2-04` (3h); `P2-D2-06` Vitest + Playwright persistence (4h) | **`P2-S-02` / IC-2**: Full wizard → DB → restart check (2h) |
| **Day 8 (Wed W2)** | `P2-D1-07` Update DB docs + review Dev 2 PRs (2h) | Finish `P2-D2-07` review Dev 1 DB PRs (1h) | **`P2-S-03`** Demo, retro & `main` PR (2h) |


#### Deliverables
- `docker-compose.yml` (`db` service), `backend/src/ai_factory/db/` (engine, models, Postgres repositories, usage sink), `backend/alembic/` (`0001` migration), `scripts/seed_demo.py`, `docs/adr/ADR-003-postgres-persistence.md`.
- `frontend/` Project Creation Wizard, `projects/[id]` workspace route, paginated TanStack Table, optimistic mutations, `fixtures/demo_seed.json`, `scripts/dev.ps1`, Schemathesis CI job.

#### Acceptance criteria
1. `docker compose up -d db` and `uv run alembic upgrade head` succeed cleanly on Windows; `downgrade base` → `upgrade head` round-trips without errors.
2. Projects created in the UI persist across backend server restarts, and gateway calls write rows to `llm_call_logs`.
3. Schemathesis reports zero OpenAPI schema violations or unhandled `500` errors.
4. Total Docker container RAM usage stays $\le 1.5\text{ GB}$ on the 16 GB laptop.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters async SQLAlchemy 2.0 ORM modeling, non-blocking telemetry sinks (`llm_call_logs`), TanStack Table server pagination, optimistic UI mutations with `problem+json` error handling, and full-stack dev orchestration scripts.
- **Developer 2 (Full-Stack Track B)**: Masters Docker Compose Postgres/pgvector setup, reversible Alembic migrations, repository DI swapping, rollback-isolated DB tests, multi-step `react-hook-form` + `zod` wizards, Schemathesis contract fuzzing, and Playwright persistence testing.

#### Risks and blockers
- **Windows WSL2 RAM spike from Docker Desktop**: *Mitigation*: Apply `.wslconfig` (`memory=6GB`, `processors=4`) and Compose `mem_limit: 768m` during `P2-D2-02`.
- **`asyncpg` vs `psycopg` driver quirks with future LangGraph**: *Mitigation*: Keep SQLAlchemy on `asyncpg` in `ai_factory/db/` and reserve `psycopg` for Phase 4's `AsyncPostgresSaver` if required by `langgraph-checkpoint-postgres`.
- **1.5-week overrun buffer**: *Mitigation*: Trim `seed_demo.py` polish first; never cut migrations or real-DB tests.

#### GitHub workflow
- **Phase branch**: `phase/phase-2-database-persistence` (cut from `main` by **Developer 2** as Phase Integrator).
- **Feature branches**: `feature/db-compose-models`, `feature/db-postgres-repos`, `feature/ui-project-wizard`, `feature/ui-workspace-table`, `chore/ci-schemathesis`.
- **Merge sequence**: Contract & ERD freeze PR → Compose + Models + Alembic PR → Postgres Repos & UI Wizard PRs → Schemathesis CI PR → `phase/phase-2-database-persistence` → `main` PR reviewed by Developer 1.

#### Phase completion checklist
- [ ] `ADR-003` committed and reviewed.
- [ ] `docker compose up -d db` healthy; `mem_limit` and `127.0.0.1` binding verified.
- [ ] Alembic `upgrade head` and `downgrade base` tested in CI.
- [ ] Postgres integration tests and Schemathesis green in CI.
- [ ] Playwright persistence test passes across backend restart.
- [ ] `PROJECT_STATUS.md` and `CHANGELOG.md` updated; phase branch merged into `main`.

---

### Phase 3 — Secure File Operations & Isolated Docker Sandbox

#### Duration
**1.5 weeks** (Cumulative weeks: `3.0 → 4.5`) · **Branch**: `phase/phase-3-secure-files-sandbox`

#### Objective
Build path-jailed file tools, an Aider-style `SEARCH/REPLACE` editor, per-workspace Git automation, and a hardened Docker execution sandbox (`--network=none`, read-only rootfs, non-root UID 1000) running `pytest`, `ruff`, and `mypy`, alongside a full File Explorer, Code/Diff Viewer, Sandbox Console, and adversarial red-team test corpus.

#### Why this phase matters
- **Deterministic backbone before agents**: Autonomous coding agents (Phase 5) are only safe and reliable if they operate exclusively through jailed file tools and real container execution built and battle-tested first.
- **Adversarial verification early**: Having Developer 2 write a red-team corpus attacking Developer 1's tools catches path traversal, symlink escapes, and fork bombs in Week 4 instead of after LLM integration.

#### Prerequisites
- Phase 2 merged into `main`; Docker Desktop (WSL2) running reliably.

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 17 h Backend/AI + 18 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P3-D1-01` | Spike code/diff viewers (Shiki, CodeMirror 6 read-only, Monaco), measuring bundle size and memory on the iGPU laptop; ADR-005 (Monaco rejected unless it is justified) | R | 3 | Phase 2 |
| `P3-D1-02` | Jailed file tools `read_file`, `list_files`, `create_file`, `delete_file` (`Path.resolve().is_relative_to`, symlink + size limits, binary detection) | I | 5 | `P3-D2-01` |
| `P3-D1-03` | Sandbox Dockerfile (`python:3.12-slim`, uid 1000, pinned pytest/ruff/mypy) + build script | I | 3 | `P3-D2-01` |
| `P3-D1-04` | `SandboxRunner`: hardened `docker run` flags from `SECURITY_ARCHITECTURE.md`, command allowlist, 60 s timeout + kill, output truncation + secret scrubbing, `SandboxResult` model | I | 7 | `P3-D1-03` |
| `P3-D1-05` | Virtualized file explorer tree with keyboard navigation (Workspace → Files tab) | I | 5 | `P3-S-01` |
| `P3-D1-06` | Unified/split diff viewer for workspace `git diff` | I | 4 | `P3-D1-01` |
| `P3-D1-07` | Playwright: create project → write sample FastAPI file + test → run `pytest` in sandbox from UI → green; Vitest for viewers | T | 4 | `P3-D2-04` |
| `P3-D1-08` | MSW handlers for files/sandbox/diff; regenerate typed client | X | 2 | `P3-S-01` |
| `P3-D1-09` | Update `SECURITY_ARCHITECTURE.md` as-built; review Dev 2 PRs | D | 1 | `P3-D2-05` |
| `P3-D1-10` | ⇄ Integrate Dev 2's red-team corpus into the CI security suite and fix findings | X | 1 | `P3-D2-09` |
| | **Developer 1 Individual Subtotal** | | **35** | |

- **Task-by-Task Technical Breakdown (Developer 1)**:
  - **`P3-D1-01` (3 h | R)**:
    - *Technical explanation*: Benchmark Shiki, read-only CodeMirror 6, and Monaco Editor on the 16 GB iGPU laptop, measuring JS bundle impact and tab memory. Prefer lightweight **Shiki** (rejecting heavy Monaco unless strictly needed) and record the decision in ADR-005.
    - *Expected output*: `docs/adr/ADR-005-code-diff-viewer.md`.
  - **`P3-D1-02` (5 h | I)**:
    - *Technical explanation*: Implement `read_file`, `list_files`, `create_file`, and `delete_file` in `ai_factory/tools/file_tools.py`, canonicalizing every path with `Path.resolve().is_relative_to(workspace_root)`, rejecting symlinks escaping the jail, enforcing max file size limits, and blocking binary reads.
    - *Expected output*: Path-jailed file tool module with typed Pydantic inputs/outputs.
  - **`P3-D1-03` (3 h | I)**:
    - *Technical explanation*: Author `sandbox/python/Dockerfile` based on `python:3.12-slim` running as non-root UID `1000` with pinned `pytest`, `ruff`, and `mypy`, plus a cross-platform build script producing `ai-factory-sandbox:py312`.
    - *Expected output*: `sandbox/python/Dockerfile` and `scripts/build_sandbox.py`.
  - **`P3-D1-04` (7 h | I)**:
    - *Technical explanation*: Implement `SandboxRunner` in `ai_factory/sandbox/runner.py` invoking `ai-factory-sandbox:py312` via Docker SDK with `--network=none`, `--read-only`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--memory=512m`, `--cpus=1.0`, `--pids-limit=64`, `--tmpfs /tmp:rw,noexec,nosuid,size=64m`, command allowlist enforcement, 60-second kill timeout, stdout/stderr truncation, and secret scrubbing into `SandboxResult`.
    - *Expected output*: Hardened `SandboxRunner` guaranteeing zero network/host access and bounded resource usage.
  - **`P3-D1-05` (5 h | I)**:
    - *Technical explanation*: Build a virtualized workspace file tree under `projects/[id]` → Files tab supporting folder expand/collapse, file-type icons, and full arrow-key keyboard navigation.
    - *Expected output*: Accessible file explorer component handling large workspace trees smoothly.
  - **`P3-D1-06` (4 h | I)**:
    - *Technical explanation*: Implement a unified and split Git diff viewer rendering additions/deletions cleanly for `GET /projects/{id}/diff`.
    - *Expected output*: Diff viewer panel integrated into the workspace Files/Diff view.
  - **`P3-D1-07` (4 h | T)**:
    - *Technical explanation*: Write Vitest unit tests for the code/diff/ANSI renderers and an end-to-end Playwright test that creates a project, writes a sample FastAPI file + test, runs `pytest` inside the Docker sandbox from the UI, and asserts exit code `0`.
    - *Expected output*: Passing Vitest and Playwright sandbox E2E tests.
  - **`P3-D1-08` (2 h | X)**:
    - *Technical explanation*: Regenerate the typed API client (`pnpm gen:api`) for files/sandbox/diff routes and add MSW handlers for offline frontend development.
    - *Expected output*: Updated `schema.d.ts` and MSW handlers.
  - **`P3-D1-09` (1 h | D)**:
    - *Technical explanation*: Update [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) with verified WSL2 Docker flags and review Developer 2's viewer/sandbox UI PRs.
    - *Expected output*: Updated security doc and PR reviews.
  - **`P3-D1-10` (1 h | X | ⇄ Swing)**:
    - *Technical explanation*: Wire Developer 2's parametrized red-team test suite into `pytest` / CI and patch any edge cases exposed by adversarial payloads.
    - *Expected output*: Red-team suite 100% green in CI.

- **Developer 1 Total Hours**: `35 h` individual (`17 h` BE + `18 h` FE) + `6 h` shared = **`41 h`**

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 18 h Backend/AI + 16 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P3-D2-01` | Research Aider `SEARCH/REPLACE` format and fuzzy matching; check which Docker hardening flags work on Docker Desktop/WSL2; ADR-004 | R | 3 | Phase 2 |
| `P3-D2-02` | `apply_search_replace` parser/applier (exact + whitespace-tolerant matching, ambiguity errors, atomic writes) | I | 5 | `P3-D1-02` |
| `P3-D2-03` | Git tools: init per workspace, `git_commit_task`, `git_diff` against base, fixed bot identity | I | 4 | `P3-D1-02` |
| `P3-D2-04` | API: `/projects/{id}/files` (tree/read/write via search-replace), `/projects/{id}/sandbox/runs`, `/projects/{id}/diff` | I | 3 | `P3-D2-02`, `P3-D2-03`, `P3-D1-04` |
| `P3-D2-05` | Security tests: traversal, symlink escape, network blocked, timeout kill, pid-limit fork bomb (marked `docker`) | T | 3 | `P3-D1-04` |
| `P3-D2-06` | Code viewer: lazy-loaded syntax highlighter, line numbers, line anchors | I | 4 | `P3-D1-01` |
| `P3-D2-07` | Sandbox console: run allowlisted command, exit-code badge, duration, ANSI stdout/stderr, truncation notice | I | 5 | `P3-D1-05` |
| `P3-D2-08` | Threat-model review of Dev 1's Track A sandbox/file-jail PRs; user doc "Sandbox safety" | D | 2 | `P3-D1-04` |
| `P3-D2-09` | ⇄ Red-team corpus as parametrized pytest fixtures: traversal payloads (`..\\`, UNC, URL-encoded, symlinks), oversized files, malicious `SEARCH/REPLACE` blocks, escape scripts (network, fork bomb, writes outside `/workspace`) | T | 5 | `P3-D1-02` |
| | **Developer 2 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 2)**:
  - **`P3-D2-01` (3 h | R)**:
    - *Technical explanation*: Study Aider's `SEARCH/REPLACE` diff block grammar (exact match → indentation-tolerant fallback → clear ambiguity errors) and test Docker Desktop/WSL2 support for `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--read-only`, `--tmpfs /tmp`, and `--pids-limit 64`.
    - *Expected output*: `docs/adr/ADR-004-sandbox-and-file-tools.md`.
  - **`P3-D2-02` (5 h | I)**:
    - *Technical explanation*: Build `apply_search_replace` to parse one or more `<<<<<<< SEARCH / ======= / >>>>>>> REPLACE` blocks, perform exact then whitespace-normalized matching, fail loudly on missing or ambiguous matches, and write atomically via temp file + rename.
    - *Expected output*: Deterministic, testable `SEARCH/REPLACE` editor in `ai_factory/tools/editor.py`.
  - **`P3-D2-03` (4 h | I)**:
    - *Technical explanation*: Wrap Git CLI subprocesses (`init`, `git_commit_task`, `git_diff` against base branch) inside each project workspace with a fixed bot author (`ai-factory-bot`), timeout guards, and zero host `.gitconfig` mutation.
    - *Expected output*: `ai_factory/tools/git_tools.py` managing clean per-workspace commits and diffs.
  - **`P3-D2-04` (3 h | I)**:
    - *Technical explanation*: Expose REST endpoints `GET/POST /api/v1/projects/{id}/files`, `POST /api/v1/projects/{id}/sandbox/runs`, and `GET /api/v1/projects/{id}/diff`.
    - *Expected output*: FastAPI routes exposing workspace files, sandbox execution, and Git diffs.
  - **`P3-D2-05` (3 h | T)**:
    - *Technical explanation*: Write security integration tests (marked `@pytest.mark.docker`) attempting path traversal, symlink escape, outbound `curl`/socket access, infinite-loop timeout, and `:(){ :|:& };:` fork bombs to verify containment.
    - *Expected output*: Automated security test suite proving container and path-jail boundaries.
  - **`P3-D2-06` (4 h | I)**:
    - *Technical explanation*: Build the code viewer using lazy-loaded Shiki grammars, gutter line numbers, copy button, and shareable `#L<n>` line anchors (used later by QA failure links in Phase 8).
    - *Expected output*: Lazy-loaded syntax-highlighted code viewer component.
  - **`P3-D2-07` (5 h | I)**:
    - *Technical explanation*: Build the Sandbox Console allowing users to trigger allowlisted commands (`pytest`, `ruff`, `mypy`), showing exit-code badges, execution duration, ANSI-colored stdout/stderr logs, and output truncation warnings.
    - *Expected output*: Interactive Sandbox Console panel inside the workspace.
  - **`P3-D2-08` (2 h | D)**:
    - *Technical explanation*: Perform a peer threat-model review on Developer 1's `SandboxRunner` PR and write a clear user guide explaining how sandbox isolation protects the host machine.
    - *Expected output*: Security PR review and `docs/guides/SANDBOX_SAFETY.md`.
  - **`P3-D2-09` (5 h | T | ⇄ Swing)**:
    - *Technical explanation*: Author a comprehensive red-team pytest fixture corpus covering Windows backslash traversal (`..\\`), UNC paths, URL-encoded paths, symlinks, oversized files, malformed `SEARCH/REPLACE` blocks, and sandbox escape scripts (outbound network, fork bomb, host write attempts).
    - *Expected output*: `backend/tests/security/test_red_team_corpus.py`.

- **Developer 2 Total Hours**: `34 h` individual (`18 h` BE + `16 h` FE) + `6 h` shared = **`40 h`** · **Workload Balance**: `41 h` vs `40 h` = **`2.4%` variance** ✔

#### Shared tasks
*(Hours count once for each developer — **6 h each**)*

| ID | Shared Activity | Hrs | Participants & Outcome |
| :--- | :--- | :---: | :--- |
| `P3-S-01` | Kickoff: files, `SEARCH/REPLACE`, sandbox & diff OpenAPI contract freeze | 2 | Freeze API routes and `SandboxResult` / file tree schemas so UI and backend develop in parallel. |
| `P3-S-02` | Integration checkpoint: browser-triggered Docker sandbox | 2 | Trigger `pytest` and `ruff` from the Next.js Sandbox Console against a real container and verify diffs + ANSI output. |
| `P3-S-03` | Phase demo, retrospective & doc updates | 2 | Demo red-team containment + UI sandbox execution, compare `est:Nh` vs `act:Nh`, update status docs. |

#### Parallel work

- **Developer 1 (Track A — Full-Stack)** builds the path-jailed file tools (`read_file`/`list_files`/`create_file`/`delete_file`), hardened `SandboxRunner`, and CI security integration on the backend, alongside the code/diff viewer spike (ADR-005), virtualized file explorer tree, unified/split diff viewer, MSW handlers, and Playwright/Vitest suite on the frontend.
- **Developer 2 (Track B — Full-Stack)** builds `apply_search_replace`, Git workspace tools, the Python sandbox Dockerfile, the `/files`/`/sandbox`/`/diff` APIs, and Docker security tests on the backend, alongside the lazy-loaded Shiki code viewer, Sandbox Console UI, and red-team security corpus.

#### Integration checkpoints
- **IC-1 (End of Week 1 / Day 5)**: Developer 2's red-team corpus runs against Developer 1's file tools and sandbox in CI/local Docker.
- **IC-2 (`P3-S-02` / Day 7)**: Browser-triggered sandbox `pytest` returns structured exit code, duration, and ANSI stdout/stderr.

#### Weekly / Day-by-Day Schedule
*(1.5 weeks = 8 working days)*

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Joint / Checkpoint |
| :--- | :--- | :--- | :--- |
| **Day 1 (Mon W1)** | `P3-D1-01` Shiki/CodeMirror/Monaco benchmark + ADR-005 (3h) | `P3-D2-01` `SEARCH/REPLACE` & Docker WSL2 flag spike + ADR-004 (3h) | **`P3-S-01`** Files/Sandbox/Diff contract freeze (2h) |
| **Day 2 (Tue W1)** | `P3-D1-02` Jailed file tools (5h); `P3-D1-08` MSW handlers + regen client (2h); start `P3-D1-05` file tree (3h) | — | — |
| **Day 3 (Wed W1)** | Finish `P3-D1-05` (2h) | `P3-D2-02` `apply_search_replace` parser/applier (5h); `P3-D2-06` Shiki code viewer (3h) | — |
| **Day 4 (Thu W1)** | `P3-D1-03` Sandbox Dockerfile (1h); `P3-D1-06` Diff viewer (4h) | `P3-D2-03` Git workspace tools (4h); Finish `P3-D2-06` (1h) | — |
| **Day 5 (Fri W1)** | Finish `P3-D1-03` (2h); start `P3-D1-04` `SandboxRunner` (3h) | `P3-D2-09` Red-team pytest corpus (5h) | **IC-1**: Red-team corpus runs against tools/sandbox |
| **Day 6 (Mon W2)** | Finish `P3-D1-04` (4h) | `P3-D2-04` API routes (1h); `P3-D2-07` Sandbox Console UI (5h) | — |
| **Day 7 (Tue W2)** | `P3-D1-07` Vitest + Playwright sandbox E2E (3h) | Finish `P3-D2-04` (2h); `P3-D2-05` Security tests (3h) | **`P3-S-02` / IC-2**: Live UI → Docker `pytest` (2h) |
| **Day 8 (Wed W2)** | `P3-D1-10` Fix red-team findings (1h); `P3-D1-09` Docs & review (1h); Finish `P3-D1-07` (1h) | `P3-D2-08` Threat review + Sandbox guide (2h) | **`P3-S-03`** Demo, retro & `main` PR (2h) |


#### Deliverables
- `backend/src/ai_factory/tools/` (file tools, `SEARCH/REPLACE`, Git tools), `backend/src/ai_factory/sandbox/`, `sandbox/python/Dockerfile` (`ai-factory-sandbox:py312`), files/sandbox/diff endpoints, `backend/tests/security/`, `docs/adr/ADR-004-sandbox-and-file-tools.md`.
- `frontend/` file explorer, Shiki code viewer, diff viewer, Sandbox Console, `docs/adr/ADR-005-code-diff-viewer.md`, `docs/guides/SANDBOX_SAFETY.md`.

#### Acceptance criteria
1. The API creates a workspace, writes a sample FastAPI app via `apply_search_replace`, runs `pytest` inside Docker with `--network=none`, and returns exit code `0` + scrubbed stdout/stderr.
2. All red-team path traversal, symlink escape, and malicious `SEARCH/REPLACE` payloads are rejected cleanly.
3. Outbound `curl`/network connections inside the sandbox fail, and a fork bomb is contained by `--pids-limit 64`.
4. The browser File Explorer, Code/Diff Viewer, and Sandbox Console complete a full `pytest` run cleanly.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters canonical path jailing (`Path.resolve().is_relative_to`), defense-in-depth Docker container sandboxing (`--network=none`, `--cap-drop=ALL`), bundle-budget evaluation for code viewers, virtualized file trees, and unified/split diff UIs.
- **Developer 2 (Full-Stack Track B)**: Masters atomic `SEARCH/REPLACE` diff parsing, programmatic Git workspace tooling, non-root sandbox image authoring, lazy-loaded Shiki syntax highlighting, ANSI terminal rendering, and adversarial red-team test design.

#### Risks and blockers
- **Windows path separators & CRLF line endings breaking `SEARCH/REPLACE` or Docker mounts**: *Mitigation*: Normalize workspace-relative paths to POSIX `/` and enforce LF normalization inside `apply_search_replace` tests.
- **Docker `--read-only` failing if `pytest`/`ruff` try writing caches**: *Mitigation*: Mount `--tmpfs /tmp:rw,noexec,nosuid,size=64m` and configure `PYTHONDONTWRITEBYTECODE=1` + `RUFF_CACHE_DIR=/tmp/.ruff_cache` + `pytest -p no:cacheprovider`.
- **1.5-week overrun buffer**: *Mitigation*: Cut split-view diff (keep unified diff) before cutting any sandbox hardening flags or red-team tests.

#### GitHub workflow
- **Phase branch**: `phase/phase-3-secure-files-sandbox` (cut from `main` by **Developer 1**).
- **Feature branches**: `feature/tools-file-git`, `feature/sandbox-docker-runner`, `feature/ui-file-code-diff`, `feature/ui-sandbox-console`, `test/red-team-corpus`.
- **Merge sequence**: Contract PR → File/Git Tools + File Explorer PRs → Sandbox Runner + Red-Team Corpus PRs → Sandbox Console + Playwright PR → `phase/phase-3-secure-files-sandbox` → `main` PR reviewed by Developer 2.

#### Phase completion checklist
- [ ] `ADR-004` and `ADR-005` committed and reviewed.
- [ ] `ai-factory-sandbox:py312` builds reproducibly as UID 1000.
- [ ] All `@pytest.mark.docker` containment tests and red-team fixtures pass.
- [ ] Shiki code viewer lazy-loads without bloating initial JS bundle.
- [ ] `SECURITY_ARCHITECTURE.md` updated to as-built; `PROJECT_STATUS.md` and `CHANGELOG.md` updated; phase branch merged into `main`.

---

### Phase 4 — LangGraph Orchestration Foundation & Live Event Streaming

#### Duration
**1.5 weeks** (Cumulative weeks: `4.5 → 6.0`) · **Branch**: `phase/phase-4-langgraph-foundation`

#### Objective
Implement a durable LangGraph `StateGraph` containing 5 deterministic stub role nodes backed by PostgreSQL checkpoints (`AsyncPostgresSaver`), prove crash-resume recovery, and stream typed `RunEvent` updates over SSE (`sse-starlette`) into a live `@xyflow/react` + ELK.js workflow graph and virtualized log terminal.

#### Why this phase matters
- **Isolating orchestration bugs from LLM randomness**: Testing graph state transitions, retry bounds, Postgres checkpoint serialization, and SSE `Last-Event-ID` reconnection on fast deterministic stubs guarantees our backbone is rock-solid before spending a single LLM token in Phase 5.
- **Visual debugging from Day 1 of agents**: Once Phase 4 finishes, Developer 1 and Developer 2 can watch every future agent transition live in the browser.

#### Prerequisites
- Phases 2 and 3 merged into `main` (PostgreSQL 16 running cleanly).

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 17 h Backend/AI + 17 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P4-D1-01` | Research SSE clients (native `EventSource` vs fetch-based, reconnection, Last-Event-ID) and React Flow + ELK performance on iGPU; ADR-007 | R | 4 | Phase 3 |
| `P4-D1-02` | `FactoryState` + artifact model skeletons (`ProjectSpec`, `TaskPlan`, `VerificationReport`, `ReviewCard`) in `orchestrator/state.py` | I | 4 | `P4-D2-01`, `P4-S-01` |
| `P4-D1-03` | StateGraph with 5 deterministic stub role nodes + conditional QA retry edge (`max_qa_retries`), compiled with `AsyncPostgresSaver` | I | 6 | `P4-D1-02` |
| `P4-D1-04` | Tests: transitions, retry bound, crash → resume from Postgres checkpoint, SSE stream test | T | 4 | `P4-D2-03` |
| `P4-D1-05` | Workflow graph: custom agent nodes (status, duration, retries), ELK layout hook, animated edges for active handoff, live status from store | I | 8 | `P4-D2-05` |
| `P4-D1-06` | MSW SSE mock replaying fixture streams; Vitest for store reducers; Playwright: start run → nodes reach `completed` | T | 5 | `P4-D2-07` |
| `P4-D1-07` | Review Dev 2 PRs; orchestration doc update | D | 2 | — |
| `P4-D1-08` | ⇄ Contract test of the SSE stream against Dev 2's fixture events; joint live debugging | X | 1 | `P4-D1-06` |
| | **Developer 1 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 1)**:
  - **`P4-D1-01` (4 h | R)**:
    - *Technical explanation*: Compare native `EventSource` vs `@microsoft/fetch-event-source` (reconnection backoff, custom headers for future auth, `Last-Event-ID` handling) and profile `@xyflow/react` + ELK.js layout performance on Intel integrated graphics.
    - *Expected output*: `docs/adr/ADR-007-sse-and-workflow-graph.md`.
  - **`P4-D1-02` (4 h | I)**:
    - *Technical explanation*: Define `FactoryState` and typed Pydantic v2 artifact skeletons (`ProjectSpec`, `TaskPlan`, `VerificationReport`, `ReviewCard`) in `backend/src/ai_factory/orchestrator/state.py`.
    - *Expected output*: Strongly typed orchestration state and artifact contracts.
  - **`P4-D1-03` (6 h | I)**:
    - *Technical explanation*: Build the 5-node deterministic stub graph (`spec_architect`, `task_planner`, `software_engineer`, `verifier_qa`, `code_reviewer`) with a conditional QA retry edge bounded by `max_qa_retries`, compiled against `AsyncPostgresSaver`.
    - *Expected output*: `backend/src/ai_factory/orchestrator/graph.py` executing end-to-end stubs and saving checkpoints to Postgres.
  - **`P4-D1-04` (4 h | T)**:
    - *Technical explanation*: Test state transitions, retry bounds, simulated mid-run crash followed by resume from the Postgres checkpoint (`thread_id`), and SSE `Last-Event-ID` replay behavior.
    - *Expected output*: Deterministic orchestrator & SSE test suite.
  - **`P4-D1-05` (8 h | I)**:
    - *Technical explanation*: Build the live `@xyflow/react` workflow graph using custom agent node cards (role icon, status badge, elapsed duration, retry counter), an ELK.js automatic layout hook, and subtle animated edges for active node handoffs.
    - *Expected output*: Reusable live Workflow Graph component reacting smoothly to Zustand updates.
  - **`P4-D1-06` (5 h | T)**:
    - *Technical explanation*: Build an MSW `ReadableStream` SSE mock replaying fixture `RunEvent` streams, Vitest unit tests for Zustand event reducers, and a Playwright test starting a stub run and asserting all 5 nodes reach `completed`.
    - *Expected output*: Passing Vitest reducer suite and Playwright SSE graph test.
  - **`P4-D1-07` (2 h | D)**:
    - *Technical explanation*: Review Developer 2's SSE hook, Zustand store, and `@xyflow/react` graph PRs, and update orchestration diagrams/docs.
    - *Expected output*: PR reviews and updated [AGENT_WORKFLOW.md](diagrams/AGENT_WORKFLOW.md) notes.
  - **`P4-D1-08` (1 h | X | ⇄ Swing)**:
    - *Technical explanation*: Validate live backend SSE payloads directly against Developer 2's OpenAPI `RunEvent` fixtures and pair on any stream reconnection edge cases.
    - *Expected output*: Verified live SSE ↔ UI contract parity.

- **Developer 1 Total Hours**: `34 h` individual (`17 h` BE + `17 h` FE) + `6 h` shared = **`40 h`**

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 17 h Backend/AI + 18 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P4-D2-01` | Research StateGraph, reducers, checkpointers, `thread_id`, interrupt preview; ADR-006 orchestration design | R | 4 | Phases 2, 3 |
| `P4-D2-02` | Run service: `POST /projects/{id}/runs` (row with `thread_id = run_id`), background asyncio execution, status transitions, `GET /runs/{id}` | I | 5 | `P4-D1-03` |
| `P4-D2-03` | Typed `RunEvent` publishing from nodes, in-process pub/sub, `GET /runs/{id}/events` SSE with Last-Event-ID replay from a per-run ring buffer | I | 6 | `P4-D2-02`, `P4-D2-09` |
| `P4-D2-04` | Headless CLI `python -m ai_factory.orchestrator.cli run` printing events with Rich | I | 2 | `P4-D2-02` |
| `P4-D2-05` | `useRunEventStream` hook (auto-reconnect, backoff, Last-Event-ID) + Zustand run store kept separate from TanStack Query | I | 6 | `P4-D2-09` |
| `P4-D2-06` | Virtualized live log terminal (level filters, autoscroll lock, search) | I | 4 | `P4-D2-05` |
| `P4-D2-07` | Run detail route `projects/[id]/runs/[runId]` (graph + logs split) + start-run action | I | 3 | `P4-D1-05`, `P4-D2-06` |
| `P4-D2-08` | Review Dev 1 orchestration PRs; doc "Run event contract" | D | 2 | `P4-D2-03` |
| `P4-D2-09` | ⇄ Co-own the `RunEvent` contract: discriminated union in OpenAPI components, generated TS types, example event fixtures | X | 3 | `P4-S-01` |
| | **Developer 2 Individual Subtotal** | | **35** | |

- **Task-by-Task Technical Breakdown (Developer 2)**:
  - **`P4-D2-01` (4 h | R)**:
    - *Technical explanation*: Research LangGraph `StateGraph` state reducers (`Annotated[list, operator.add]`), `AsyncPostgresSaver` setup/table creation, `thread_id` checkpoint mapping, and upcoming Phase 7 `interrupt()` requirements so our state schema needs no breaking refactor later.
    - *Expected output*: `docs/adr/ADR-006-langgraph-orchestration.md`.
  - **`P4-D2-02` (5 h | I)**:
    - *Technical explanation*: Implement `RunService` powering `POST /api/v1/projects/{id}/runs` (creating a `runs` row with `thread_id = run_id` and launching an in-process `asyncio.Task`—no Redis yet!) and `GET /api/v1/runs/{id}`.
    - *Expected output*: Run creation/status API and lifecycle state machine (`queued` → `running` → `completed`/`failed`).
  - **`P4-D2-03` (6 h | I)**:
    - *Technical explanation*: Emit typed `RunEvent` payloads from each graph node into an in-process pub/sub event bus with a bounded per-run ring buffer, exposed via `sse-starlette` at `GET /api/v1/runs/{id}/events` with `Last-Event-ID` replay support.
    - *Expected output*: Reconnect-safe SSE endpoint streaming live node, log, and state events.
  - **`P4-D2-04` (2 h | I)**:
    - *Technical explanation*: Add a headless Rich CLI (`python -m ai_factory.orchestrator.cli run`) to execute stub graphs and print live `RunEvent` output without needing the browser.
    - *Expected output*: Headless orchestrator CLI proving backend independence.
  - **`P4-D2-05` (6 h | I)**:
    - *Technical explanation*: Implement `useRunEventStream` (exponential-backoff reconnect, `Last-Event-ID` tracking, clean unmount teardown) feeding a dedicated **Zustand** store strictly separated from TanStack Query server cache so high-frequency SSE events never trigger full-tree React re-renders.
    - *Expected output*: `useRunEventStream` hook and `useRunStreamStore` Zustand slice.
  - **`P4-D2-06` (4 h | I)**:
    - *Technical explanation*: Build a `@tanstack/react-virtual` log terminal supporting high-throughput SSE logs with severity filters (`INFO`/`WARN`/`ERROR`), smart autoscroll lock (pauses when user scrolls up), and text search.
    - *Expected output*: Virtualized Live Log Terminal component.
  - **`P4-D2-07` (3 h | I)**:
    - *Technical explanation*: Assemble `projects/[id]/runs/[runId]` with a responsive split-pane view (Workflow Graph + Live Log Terminal) and wire the "Start Run" button on the Project Workspace page.
    - *Expected output*: Live Run Detail screen.
  - **`P4-D2-08` (2 h | D)**:
    - *Technical explanation*: Review Developer 1's LangGraph state, checkpoint, and SSE PRs; write concise reference documentation describing every `RunEvent` type and field.
    - *Expected output*: PR reviews and `docs/reference/RUN_EVENT_CONTRACT.md` (or section in `FRONTEND_ARCHITECTURE.md`).
  - **`P4-D2-09` (3 h | X | ⇄ Swing)**:
    - *Technical explanation*: Co-author the typed `RunEvent` discriminated union in OpenAPI components (`node_started`, `node_completed`, `log`, `retry`, `run_completed`, `run_failed`), regenerate TypeScript types, and export canonical JSON stream fixtures.
    - *Expected output*: Frozen `RunEvent` OpenAPI union, generated TS types, and fixture event files.

- **Developer 2 Total Hours**: `35 h` individual (`17 h` BE + `18 h` FE) + `6 h` shared = **`41 h`** · **Workload Balance**: `40 h` vs `41 h` = **`2.4%` variance** ✔

#### Shared tasks
*(Hours count once for each developer — **6 h each**)*

| ID | Shared Activity | Hrs | Participants & Outcome |
| :--- | :--- | :---: | :--- |
| `P4-S-01` | Kickoff: `FactoryState` & `RunEvent` contract freeze | 2 | Freeze the discriminated `RunEvent` schema, sequence IDs, and `POST/GET /runs` payloads. |
| `P4-S-02` | Integration checkpoint: live stub run → SSE → React Flow | 2 | Trigger a real stub run from the UI, verify nodes animate live via SSE, and test disconnect/reconnect replay. |
| `P4-S-03` | Phase demo, retrospective & doc updates | 2 | Demo crash-resume + live graph animation, review `est:Nh` vs `act:Nh`, update `PROJECT_STATUS.md` and `CHANGELOG.md`. |

#### Parallel work

- **Developer 1 (Track A — Full-Stack)** builds the 5-node stub `StateGraph` + `AsyncPostgresSaver`, crash-resume/SSE tests, and SSE contract test on the backend, alongside the SSE/React Flow spike (ADR-007), `@xyflow/react` + ELK.js workflow graph, and MSW SSE + Playwright tests on the frontend.
- **Developer 2 (Track B — Full-Stack)** builds `FactoryState` + artifact skeletons, `RunService` + run APIs, the `RunEvent` pub/sub bus + SSE `Last-Event-ID` endpoint, and headless Rich CLI on the backend, alongside the `RunEvent` OpenAPI contract, `useRunEventStream` + Zustand store, virtualized log terminal, and Run Detail split route.

#### Integration checkpoints
- **IC-1 (End of Week 1 / Day 5)**: `RunEvent` contract is frozen in OpenAPI and validated against Developer 2's JSON fixtures by both backend and frontend tests.
- **IC-2 (`P4-S-02` / Day 7)**: A real backend stub run animates all 5 nodes live in the browser without dropped or duplicate events on reconnect.

#### Weekly / Day-by-Day Schedule
*(1.5 weeks = 8 working days)*

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Joint / Checkpoint |
| :--- | :--- | :--- | :--- |
| **Day 1 (Mon W1)** | `P4-D1-01` SSE & React Flow iGPU research & ADR-007 (4h) | `P4-D2-01` LangGraph/checkpoint research & ADR-006 (4h) | **`P4-S-01`** `FactoryState` & `RunEvent` freeze (2h) |
| **Day 2 (Tue W1)** | `P4-D1-02` `FactoryState` & artifact skeletons (4h); start `P4-D1-03` (1h) | `P4-D2-09` `RunEvent` OpenAPI union & fixtures (3h); start `P4-D2-05` SSE hook (2h) | — |
| **Day 3 (Wed W1)** | Finish `P4-D1-03` 5-node stub `StateGraph` + `AsyncPostgresSaver` (5h); start `P4-D1-05` graph (1h) | Finish `P4-D2-05` hook + Zustand store (4h) | — |
| **Day 4 (Thu W1)** | Continue `P4-D1-05` custom nodes + ELK layout (5h) | `P4-D2-02` `RunService` & run APIs (5h) | — |
| **Day 5 (Fri W1)** | Finish `P4-D1-05` (2h) | `P4-D2-03` `RunEvent` bus & SSE `Last-Event-ID` (4h); `P4-D2-06` virtualized log terminal (3h) | **IC-1**: `RunEvent` contract & fixtures validated by both sides |
| **Day 6 (Mon W2)** | start `P4-D1-04` (1h); start `P4-D1-06` (1h) | Finish `P4-D2-03` (2h); `P4-D2-04` Rich CLI (2h); Finish `P4-D2-06` (1h); `P4-D2-07` Run detail split route (3h) | — |
| **Day 7 (Tue W2)** | Finish `P4-D1-04` crash-resume + SSE tests (3h); `P4-D1-08` contract test (1h); Finish `P4-D1-06` MSW SSE + Playwright (4h) | — | **`P4-S-02` / IC-2**: Live stub run animates browser graph (2h) |
| **Day 8 (Wed W2)** | `P4-D1-07` Review Dev 2 PRs + orchestration docs (2h) | `P4-D2-08` Review Dev 1 PRs + `RunEvent` docs (2h) | **`P4-S-03`** Demo, retro & `main` PR (2h) |


#### Deliverables
- `backend/src/ai_factory/orchestrator/` (`state.py`, `graph.py`, `cli.py`, event bus), run & SSE APIs, `docs/adr/ADR-006-langgraph-orchestration.md`.
- `frontend/` `useRunEventStream`, Zustand run store, `@xyflow/react` + ELK workflow graph, `@tanstack/react-virtual` log terminal, `projects/[id]/runs/[runId]` screen, `docs/adr/ADR-007-sse-and-workflow-graph.md`.

#### Acceptance criteria
1. A stub run executes all 5 nodes cleanly via both the headless Rich CLI and `POST /api/v1/projects/{id}/runs`.
2. Killing the API mid-run and restarting resumes cleanly from the PostgreSQL checkpoint (`thread_id = run_id`).
3. Refreshing or reconnecting the browser sends `Last-Event-ID` and replays missed events with zero duplicates.
4. The workflow graph and virtualized log terminal render smoothly at interactive frame rates on Intel integrated graphics.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters LangGraph `StateGraph` reducers, `AsyncPostgresSaver` crash-resume checkpoints, SSE client reconnection semantics (ADR-007), `@xyflow/react` + ELK.js DAG layouts on iGPU, and MSW streaming test harnesses.
- **Developer 2 (Full-Stack Track B)**: Masters typed graph state contracts (`FactoryState`), `sse-starlette` `Last-Event-ID` ring-buffer replay, headless Rich CLIs, separating high-frequency Zustand streaming state from TanStack Query caches, and DOM log virtualization.

#### Risks and blockers
- **`AsyncPostgresSaver` Windows event-loop / `psycopg` compatibility**: *Mitigation*: Test `psycopg` (`SelectorEventLoop` policy on Windows if needed) during `P4-D2-01` before writing `P4-D1-03`.
- **High-frequency SSE re-renders stalling React Flow on iGPU**: *Mitigation*: Keep streaming state in Zustand with fine-grained node selectors so only affected nodes re-render.
- **1.5-week overrun buffer**: *Mitigation*: Cut log terminal search first; never cut Postgres checkpoint resume or `Last-Event-ID` replay.

#### GitHub workflow
- **Phase branch**: `phase/phase-4-langgraph-foundation` (cut from `main` by **Developer 2**).
- **Feature branches**: `feature/orchestrator-state-graph`, `feature/api-runs-sse`, `feature/ui-sse-zustand`, `feature/ui-workflow-graph-logs`.
- **Merge sequence**: `RunEvent` OpenAPI Contract PR → StateGraph + SSE Store PRs → SSE Endpoint + Workflow Graph PRs → Integration & Playwright PR → `phase/phase-4-langgraph-foundation` → `main` PR reviewed by Developer 1.

#### Phase completion checklist
- [ ] `ADR-006` and `ADR-007` committed and reviewed.
- [ ] 5-node stub run passes via CLI and FastAPI.
- [ ] Crash-resume test passes against real PostgreSQL checkpoints.
- [ ] SSE `Last-Event-ID` replay verified in pytest and Playwright.
- [ ] `PROJECT_STATUS.md` and `CHANGELOG.md` updated; phase branch merged into `main`.

---

### Phase 5 — Specialized Agent Roles & Task Delegation

#### Duration
**1.5 weeks** (Cumulative weeks: `6.0 → 7.5`) · **Branch**: `phase/phase-5-agent-roles-delegation`

#### Objective
Replace the Phase 4 stub nodes with real LLM-backed **Spec & Architecture** and **Task Planning** agents, add deterministic DAG validation (`networkx`) plus a topological task dispatcher driving **Software Engineer v0**, introduce **record/replay cassettes** for `$0`-quota deterministic CI testing, and visualize generated `ProjectSpec` artifacts and `TaskPlan` DAGs in the UI.

#### Why this phase matters
- **Structured plans before coding**: Small models (`qwen2.5-coder:3b`) and free-tier cloud models perform dramatically better when an upfront Spec & Task Plan isolates each task to exclusive `owned_files` with verified dependencies.
- **Zero-quota deterministic CI**: Recording real cloud/local LLM responses into replay cassettes solves the free-tier rate-limit bottleneck—full E2E agent tests run in seconds offline in GitHub Actions.
- **Contract-driven grading**: Developer 2 builds the 5-prompt benchmark corpus and property-check script in parallel, giving objective pass/fail grading for Developer 1's prompts.

#### Prerequisites
- Phase 4 merged into `main` (LangGraph `StateGraph`, `AsyncPostgresSaver`, SSE, and Workflow Graph working on stubs).
- Valid `LLM_MODE` configuration (`CLOUD_FREE` keys in `.env` and/or Ollama `qwen2.5-coder:3b` running locally).

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 19 h Backend/AI + 16 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P5-D1-01` | Research structured spec/plan prompting on small models (3B local vs Gemini Flash); PydanticAI spike; ADR-008 | R | 4 | Phase 4 |
| `P5-D1-02` | Full `ProjectSpec` / `TaskPlan` models (`skill_profile`, `dependencies`, `owned_files`), prompt templates, `/runs/{id}/artifacts` endpoint | I | 4 | `P5-D1-01`, `P5-S-01` |
| `P5-D1-03` | Spec & Architecture agent node (`reasoning` alias, structured-output retry, token budget accounting) | I | 5 | `P5-D1-02` |
| `P5-D1-04` | Tests: validator units, agent nodes on cassettes, E2E "todo API" run with stubbed QA/Review | T | 3 | `P5-D2-03`, `P5-D2-04` |
| `P5-D1-05` | ProjectSpec viewer: user stories, acceptance criteria, endpoint table, DB tables, target file tree, ADR list | I | 7 | `P5-S-01` |
| `P5-D1-06` | Typed artifact renderers + version selector on `/runs/{id}/artifacts` | I | 3 | `P5-D1-02` |
| `P5-D1-07` | Property-check script (Python) asserting specs cover expected endpoints/tables; Vitest for renderers; Playwright run-to-spec flow on cassettes | T | 6 | `P5-D2-08`, `P5-D2-04` |
| `P5-D1-08` | Review Dev 2 PRs; update `AGENT_ARCHITECTURE.md` | D | 2 | — |
| `P5-D1-09` | ⇄ Run Dev 2's property-check script on corpus prompts; integrate with renderers | X | 1 | `P5-D1-07` |
| | **Developer 1 Individual Subtotal** | | **35** | |

- **Task-by-Task Technical Breakdown (Developer 1)**:
  - **`P5-D1-01` (4 h | R)**:
    - *Technical explanation*: Benchmark structured JSON output reliability on `qwen2.5-coder:3b` vs Gemini Flash (`reasoning` alias) and run a timeboxed spike testing whether **PydanticAI** composes cleanly with our `LLMGateway` (if it fights gateway cooldowns/redaction, keep `LLMGateway.complete_structured()` directly). Record decision in ADR-008.
    - *Expected output*: `docs/adr/ADR-008-agent-structured-outputs.md`.
  - **`P5-D1-02` (4 h | I)**:
    - *Technical explanation*: Expand `ProjectSpec` (user stories, acceptance criteria, endpoints, DB tables, file tree, ADRs) and `TaskPlan` (`tasks` with `skill_profile`, `dependencies`, `owned_files`), create Jinja2 prompt templates, and expose `GET /api/v1/runs/{id}/artifacts`.
    - *Expected output*: Full artifact Pydantic models, Jinja2 templates, and versioned artifacts API.
  - **`P5-D1-03` (5 h | I)**:
    - *Technical explanation*: Implement the Spec & Architecture agent node calling the `reasoning` alias with structured-output retries, persisting versioned `ProjectSpec` artifacts, and enforcing token budgets.
    - *Expected output*: `backend/src/ai_factory/agents/spec_architect.py` wired into the `StateGraph`.
  - **`P5-D1-04` (3 h | T)**:
    - *Technical explanation*: Write unit tests for DAG cycle/overlap rejection, cassette-backed Spec/Planner/Engineer v0 node tests, and an E2E "todo API" run (with QA and Reviewer still stubbed until Phase 8).
    - *Expected output*: Passing offline agent test suite in CI.
  - **`P5-D1-05` (7 h | I)**:
    - *Technical explanation*: Build the structured `ProjectSpec` Viewer rendering user stories, acceptance criteria checklists, HTTP endpoint table (method, path, request/response models), DB tables summary, target file tree, and ADR list.
    - *Expected output*: Accessible, scannable `ProjectSpecViewer` component.
  - **`P5-D1-06` (3 h | I)**:
    - *Technical explanation*: Wire a typed artifact registry and version selector dropdown on the run artifacts view (`GET /runs/{id}/artifacts`) so users can switch between spec revisions cleanly.
    - *Expected output*: Versioned artifact inspector tab inside Run Detail.
  - **`P5-D1-07` (6 h | T)**:
    - *Technical explanation*: Write a Python property-check script verifying generated `ProjectSpec` JSON satisfies the YAML expectations, Vitest tests for spec/DAG renderers, and a Playwright test running prompt → `ProjectSpec` + `TaskPlan` in cassette mode.
    - *Expected output*: Automated grading script + passing Vitest/Playwright tests.
  - **`P5-D1-08` (2 h | D)**:
    - *Technical explanation*: Review Developer 2's spec/DAG UI and corpus PRs; update [AGENT_ARCHITECTURE.md](architecture/AGENT_ARCHITECTURE.md) with implemented Spec, Planner, and Engineer v0 contracts.
    - *Expected output*: PR reviews and updated architecture doc.
  - **`P5-D1-09` (1 h | X | ⇄ Swing)**:
    - *Technical explanation*: Execute Developer 2's Python property-check script against generated specs across the 5 corpus prompts and verify artifact payloads render cleanly in the UI.
    - *Expected output*: ≥ 4/5 corpus prompts passing property checks.

- **Developer 1 Total Hours**: `35 h` individual (`19 h` BE + `16 h` FE) + `6 h` shared = **`41 h`**

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 16 h Backend/AI + 18 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P5-D2-01` | Research how to present LLM-generated specs for review (information hierarchy, spec version diffs); audit sample outputs for UX gaps | R | 3 | Phase 4 |
| `P5-D2-02` | Task Planning agent + deterministic validator (cycle detection, `owned_files` overlap, unknown skills) with corrective re-prompt | I | 6 | `P5-D1-02` |
| `P5-D2-03` | Delegation: topological dispatcher, per-task status in `tasks`, Software Engineer v0 using file tools (no skills yet) | I | 6 | `P5-D2-02`, Phase 3 |
| `P5-D2-04` | Gateway record/replay provider (cassette files) for deterministic tests and offline demos | I | 4 | `P5-D1-01` |
| `P5-D2-05` | TaskPlan DAG view in `@xyflow/react` (skill badges, owned-files tooltip, dependency edges, live status) reusing the ELK hook | I | 6 | `P5-D1-05` |
| `P5-D2-06` | Per-node token-usage badges in the graph from `llm_call_logs` | I | 2 | `P2-D1-04` |
| `P5-D2-07` | Review Dev 1's Track A Spec agent & Spec Viewer PRs; doc "Reading a ProjectSpec" | D | 2 | `P5-D1-03` |
| `P5-D2-08` | ⇄ Benchmark prompt corpus v1: 5 canonical FastAPI prompts (todo, notes, inventory, URL shortener, blog) with expected spec properties in YAML (reused in P13) | X | 5 | `P5-S-01` |
| | **Developer 2 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 2)**:
  - **`P5-D2-01` (3 h | R)**:
    - *Technical explanation*: Study developer review UX for AI-generated architectural specs (scannable tabs vs long scrolling markdown, clear endpoint/table summaries, version comparison) and inspect sample `ProjectSpec` outputs for missing UI fields.
    - *Expected output*: Short UX spike note shaping `P5-D1-05`.
  - **`P5-D2-02` (6 h | I)**:
    - *Technical explanation*: Implement the Task Planning agent paired with a deterministic `networkx` DAG validator that checks for dependency cycles, overlapping `owned_files` across tasks, and unknown `skill_profile` names—feeding exact violation messages back for bounded corrective re-prompting.
    - *Expected output*: `backend/src/ai_factory/agents/task_planner.py` + `dag_validator.py`.
  - **`P5-D2-03` (6 h | I)**:
    - *Technical explanation*: Build the topological task dispatcher iterating valid DAG tasks in order, updating per-task statuses in the `tasks` DB table, and invoking **Software Engineer v0** (calling Phase 3's jailed file/`SEARCH/REPLACE` tools, without `SKILL.md` or Repo Map yet).
    - *Expected output*: Working topological dispatcher + Engineer v0 writing real files in workspace.
  - **`P5-D2-04` (4 h | I)**:
    - *Technical explanation*: Add a deterministic **record/replay cassette provider** to `LLMGateway` so real LLM call sequences can be recorded to JSON/YAML cassettes once and replayed offline in CI (`$0` quota, zero flakiness).
    - *Expected output*: Gateway cassette recorder/replayer used by pytest and Phase 15's demo mode.
  - **`P5-D2-05` (6 h | I)**:
    - *Technical explanation*: Reuse Phase 4's ELK layout hook in `@xyflow/react` to render the `TaskPlan` execution DAG—displaying per-task `skill_profile` badges, `owned_files` hover tooltips, dependency arrows, and live task status colors.
    - *Expected output*: Interactive `TaskPlanDAG` view.
  - **`P5-D2-06` (2 h | I)**:
    - *Technical explanation*: Surface per-node token usage badges (prompt/completion tokens and provider used) directly on Phase 4's workflow graph nodes using `llm_call_logs` data.
    - *Expected output*: Live token-usage badges on workflow graph nodes.
  - **`P5-D2-07` (2 h | D)**:
    - *Technical explanation*: Review Developer 1's Spec/Planner prompt templates and output quality from a human-readability standpoint; write a short user guide on inspecting a `ProjectSpec`.
    - *Expected output*: PR reviews and `docs/guides/READING_A_PROJECT_SPEC.md`.
  - **`P5-D2-08` (5 h | X | ⇄ Swing)**:
    - *Technical explanation*: Author **Benchmark Corpus v1** (`evals/corpus_v1/`): 5 canonical FastAPI prompts (Todo API, Notes API, Inventory API, URL Shortener, Blog API) paired with YAML assertions listing required endpoints, tables, and behaviors (reused directly in Phase 13).
    - *Expected output*: 5 reproducible YAML prompt/expectation specs.

- **Developer 2 Total Hours**: `34 h` individual (`16 h` BE + `18 h` FE) + `6 h` shared = **`40 h`** · **Workload Balance**: `41 h` vs `40 h` = **`2.4%` variance** ✔

#### Shared tasks
*(Hours count once for each developer — **6 h each**)*

| ID | Shared Activity | Hrs | Participants & Outcome |
| :--- | :--- | :---: | :--- |
| `P5-S-01` | Kickoff: full `ProjectSpec` / `TaskPlan` & artifact API contract freeze | 2 | Freeze the full Pydantic/OpenAPI schemas for `ProjectSpec`, `TaskPlan`, and `GET /runs/{id}/artifacts`. |
| `P5-S-02` | Integration checkpoint: live corpus prompt 1 → Spec + DAG UI | 2 | Execute Corpus Prompt 1 (Todo API) live on cloud free tier and verify the spec, task DAG, and token badges render in the browser. |
| `P5-S-03` | Phase demo, retrospective & doc updates | 2 | Demo live cloud spec/plan + `LOCAL_ONLY` spec + cassette CI tests, review hours, update status docs. |

#### Parallel work

- **Developer 1 (Track A — Spec Vertical Slice)** owns the Spec & Architecture agent, full `ProjectSpec`/`TaskPlan` + `/artifacts` API, and validator/cassette tests on the backend, paired with the `ProjectSpec` viewer, typed artifact version renderers, and property-check/Vitest/Playwright suite on the frontend.
- **Developer 2 (Track B — Planner/DAG Vertical Slice)** owns the Task Planning agent + `networkx` DAG validator, topological dispatcher + Software Engineer v0, and gateway record/replay cassettes on the backend, paired with the `TaskPlan` DAG view (`@xyflow/react`), Benchmark Corpus v1, and per-node token-usage badges.

#### Integration checkpoints
- **IC-1 (End of Week 1 / Day 5)**: Artifact OpenAPI schemas are frozen and UI renderers display Developer 1's recorded cassette outputs cleanly.
- **IC-2 (`P5-S-02` / Day 7)**: Live cloud run on Corpus Prompt 1 streams a valid `ProjectSpec`, `TaskPlan` DAG, and Engineer v0 file writes into the browser.

#### Weekly / Day-by-Day Schedule
*(1.5 weeks = 8 working days)*

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Joint / Checkpoint |
| :--- | :--- | :--- | :--- |
| **Day 1 (Mon W1)** | `P5-D1-01` Small-model prompting & PydanticAI spike + ADR-008 (4h) | `P5-D2-01` Spec review UX research (3h) | **`P5-S-01`** `ProjectSpec` / `TaskPlan` contract freeze (2h) |
| **Day 2 (Tue W1)** | `P5-D1-02` Full artifact models + Jinja2 + `/artifacts` API (4h) | start `P5-D2-04` cassettes (1h); `P5-D2-08` Benchmark Corpus v1 (5 YAML prompts) (5h) | — |
| **Day 3 (Wed W1)** | start `P5-D1-03` Spec agent (2h); `P5-D1-05` `ProjectSpec` viewer (5h) | Finish `P5-D2-04` gateway cassettes (3h) | — |
| **Day 4 (Thu W1)** | Finish `P5-D1-03` (3h); Finish `P5-D1-05` (2h) | start `P5-D2-02` Planner + DAG validator (2h); start `P5-D2-05` `TaskPlan` DAG view (3h) | — |
| **Day 5 (Fri W1)** | `P5-D1-06` artifact version selector (2h) | Finish `P5-D2-02` (4h); start `P5-D2-03` dispatcher + Engineer v0 (1h); Finish `P5-D2-05` (3h) | **IC-1**: Cassette artifacts render in UI |
| **Day 6 (Mon W2)** | Finish `P5-D1-06` (1h); start `P5-D1-07` property-check script (2h) | Finish `P5-D2-03` (5h); `P5-D2-06` token badges (2h) | — |
| **Day 7 (Tue W2)** | `P5-D1-04` Validator + cassette E2E tests (3h); `P5-D1-09` run property checks (1h); Finish `P5-D1-07` Vitest + Playwright cassette flow (4h) | — | **`P5-S-02` / IC-2**: Live Corpus #1 run in UI (2h) |
| **Day 8 (Wed W2)** | `P5-D1-08` Review Dev 2 PRs + `AGENT_ARCHITECTURE.md` (2h) | `P5-D2-07` Review agent prompts + "Reading a ProjectSpec" (2h) | **`P5-S-03`** Demo, retro & `main` PR (2h) |


#### Deliverables
- `backend/src/ai_factory/agents/` (`spec_architect.py`, `task_planner.py`, `dag_validator.py`, `engineer.py` v0), Jinja2 prompt templates, `LLMGateway` cassette recorder/replayer, `/runs/{id}/artifacts` API, `docs/adr/ADR-008-agent-structured-outputs.md`.
- `frontend/` `ProjectSpecViewer`, `TaskPlanDAG`, artifact version selector, graph token-usage badges, `evals/corpus_v1/`, property-check grader, `docs/guides/READING_A_PROJECT_SPEC.md`.

#### Acceptance criteria
1. On $\ge 4/5$ Corpus v1 prompts, the generated `ProjectSpec` passes Developer 2's property checks on the cloud free tier.
2. Intentionally cyclic `TaskPlan`s or plans with overlapping `owned_files` are deterministically caught by `networkx` validation and corrected via re-prompt.
3. The full agent & UI Playwright test suite runs completely offline in CI using recorded cassettes (`$0` API quota).
4. `LLM_MODE=LOCAL_ONLY` with `qwen2.5-coder:3b` produces a valid `ProjectSpec` for Corpus Prompt 1.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters structured-output prompting on small/free models, PydanticAI evaluation (ADR-008), versioned artifact APIs, designing scannable `ProjectSpec` review UIs, and automated property-based grading of LLM outputs.
- **Developer 2 (Full-Stack Track B)**: Masters topological DAG scheduling and cycle/ownership validation with `networkx`, LLM record/replay cassette testing (`$0` CI), interactive `@xyflow/react` task DAGs, and authoring reproducible AI benchmark corpora.

#### Risks and blockers
- **Small model (`3b`) failing strict nested JSON schemas**: *Mitigation*: Keep `ProjectSpec` schemas flat where possible, include a few-shot JSON example in the Jinja2 template, and rely on Phase 0.1's 2 corrective validation retries.
- **Free-tier 429s during prompt tuning**: *Mitigation*: Tune prompts against 1–2 prompts first and record cassettes immediately once a run succeeds.
- **1.5-week overrun buffer**: *Mitigation*: Drop PydanticAI adoption (`P5-D1-01` spike fallback: use `LLMGateway` structured outputs directly); never cut the DAG validator or cassettes.

#### GitHub workflow
- **Phase branch**: `phase/phase-5-agent-roles-delegation` (cut from `main` by **Developer 1**).
- **Feature branches**: `feature/agents-spec-planner`, `feature/agents-dispatcher-v0`, `feature/llm-cassettes`, `feature/ui-spec-dag-views`, `feature/eval-corpus-v1`.
- **Merge sequence**: Artifact Contract PR → Cassette + Corpus v1 PRs → Spec/Planner + SpecViewer PRs → Dispatcher/Engineer v0 + DAG UI PRs → `phase/phase-5-agent-roles-delegation` → `main` PR reviewed by Developer 2.

#### Phase completion checklist
- [ ] `ADR-008` committed (PydanticAI decision recorded).
- [ ] `networkx` cycle, `owned_files` overlap, and unknown-skill unit tests pass.
- [ ] $\ge 4/5$ Corpus v1 prompts pass property checks on cloud; Prompt 1 passes in `LOCAL_ONLY`.
- [ ] Offline cassette tests and Playwright flow pass in CI.
- [ ] `PROJECT_STATUS.md` and `CHANGELOG.md` updated; phase branch merged into `main`.

---

### Phase 6 — Skill-Based Engineering Capabilities (`SKILL.md` & Repo Map)

#### Duration
**1.5 weeks** (Cumulative weeks: `7.5 → 9.0`) · **Branch**: `phase/phase-6-skills-repo-map`

#### Objective
Upgrade Software Engineer v0 to **Software Engineer v1** by introducing progressive `SKILL.md` skill loading (`backend-fastapi`, `database-sql`) and a **Tree-sitter + Personalized PageRank Repo Map** capped at $\le 2,000$ tokens, while surfacing skills, repo maps, context-window token budgets, and Provider Settings in the UI.

#### Why this phase matters
- **Fitting real codebases into 4K–8K small-model context**: Blindly dumping an entire repo blows past Groq's 8K TPM cap and Ollama's `num_ctx=4096`. Tree-sitter + PageRank ranks only the most relevant signatures and references within a strict 2,000-token budget.
- **Measurable prompt engineering**: Comparing Engineer v1 vs Engineer v0 on the exact same Corpus Prompt 1 cassette proves empirically that skills + Repo Map reduce failed `SEARCH/REPLACE` edits.

#### Prerequisites
- Phase 5 merged into `main` (Engineer v0, `TaskPlan.skill_profile`, and cassettes operational).

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 17 h Backend/AI + 17 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P6-D1-01` | Research Aider repo map (tags, personalized PageRank, token binary search) and `SKILL.md` progressive disclosure; ADR-009 | R | 4 | Phase 5 |
| `P6-D1-02` | Tree-sitter def/ref tag extraction for Python (TS grammar wired for P10), cached by file hash | I | 6 | `P6-D1-01` |
| `P6-D1-03` | Repo map ranking (networkx graph, PageRank seeded on `owned_files`, binary search ≤ 2,000 tokens); `get_repo_map` tool | I | 5 | `P6-D1-02` |
| `P6-D1-04` | Repo Map explorer: ranked files/symbols with PageRank scores + capped top-N dependency mini-graph | I | 7 | `P6-D1-03` |
| `P6-D1-05` | Context Budget Inspector: Recharts stacked bars per Engineer call vs budget, warning at 90% | I | 5 | `P6-D2-04` |
| `P6-D1-06` | Vitest/Playwright for new screens; Playwright screenshot regression for graph components | T | 5 | `P6-D2-06, P6-D1-04, P6-D1-05` |
| `P6-D1-07` | Review Dev 2 PRs; context-engineering doc | D | 2 | — |
| | **Developer 1 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 1)**:
  - **`P6-D1-01` (4 h | R)**:
    - *Technical explanation*: Study Aider's Repo Map algorithm (Tree-sitter definition/reference tag extraction, weighted file/symbol graph, `networkx.pagerank` personalized to `owned_files`, and binary-search line fitting under a token budget) plus progressive `SKILL.md` loading (frontmatter summary first, full instructions on match).
    - *Expected output*: `docs/adr/ADR-009-skills-and-repo-map.md`.
  - **`P6-D1-02` (6 h | I)**:
    - *Technical explanation*: Use `tree-sitter` + language packs to extract Python class/function definitions and call/import references, caching parsed tags by SHA-256 file hash so unchanged files never re-parse (pre-registering TypeScript grammar hooks for Phase 10).
    - *Expected output*: Fast hash-cached Tree-sitter tag extractor.
  - **`P6-D1-03` (5 h | I)**:
    - *Technical explanation*: Build a `networkx` directed dependency graph over extracted tags, run Personalized PageRank seeded on the current task's `owned_files`, binary-search the ranked symbol tree to fit `<= 2,000` tokens (using Phase 0.1's code-aware token estimator), and expose `get_repo_map`.
    - *Expected output*: `ai_factory/context/repo_map.py` + `GET /projects/{id}/repo-map` preview API.
  - **`P6-D1-04` (7 h | I)**:
    - *Technical explanation*: Build the **Repo Map Explorer** displaying ranked files and extracted symbols with their PageRank scores alongside a capped top-$N$ interactive dependency mini-graph (`@xyflow/react`).
    - *Expected output*: Repo Map Explorer screen inside the project workspace.
  - **`P6-D1-05` (5 h | I)**:
    - *Technical explanation*: Build the **Context Budget Inspector** using **Recharts** stacked bar charts breaking down every Engineer call (`spec` + `skill` + `repo_map` + `task` tokens) against its model budget, highlighting a 90% warning threshold.
    - *Expected output*: Context Budget Inspector panel on Run Detail.
  - **`P6-D1-06` (5 h | T)**:
    - *Technical explanation*: Write Vitest tests for markdown/budget components, Playwright tests for Skills/Repo Map/Context screens, and visual screenshot regression checks for graph layouts.
    - *Expected output*: Passing Vitest + Playwright regression tests.
  - **`P6-D1-07` (2 h | D)**:
    - *Technical explanation*: Review Developer 2's Skills Library, Repo Map explorer, Context Inspector, and lint PRs; document our context-engineering budget rules.
    - *Expected output*: PR reviews and context-engineering doc section.

- **Developer 1 Total Hours**: `34 h` individual (`17 h` BE + `17 h` FE) + `6 h` shared = **`40 h`**

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 17 h Backend/AI + 18 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P6-D2-01` | Research context-window visualization UX and code-structure graph options within 16 GB limits | R | 3 | Phase 5 |
| `P6-D2-02` | `SKILL.md` loader: frontmatter schema, summary-first progressive loading, `/skills` registry API | I | 4 | `P6-D1-01`, `P6-S-01` |
| `P6-D2-03` | Author `backend-fastapi` and `database-sql` skills with examples and anti-patterns | I | 4 | `P6-D2-02` |
| `P6-D2-04` | Engineer v1: skill-parameterized prompt assembly; emits context-budget breakdown events (spec/skill/repo-map/task tokens) | I | 4 | `P6-D2-03`, `P6-D1-03` |
| `P6-D2-05` | Tests: tag-extraction goldens, token-budget property tests, loader tests; v0 vs v1 cassette comparison on corpus prompt 1 | T | 4 | `P6-D2-04` |
| `P6-D2-06` | Skills Library screen: profiles list, rendered `SKILL.md`, which tasks used which skill | I | 5 | `P6-D2-02` |
| `P6-D2-07` | Model Provider Settings page (alias → provider map view, per-project LLM mode toggle) | I | 3 | `P1-D1-04` |
| `P6-D2-08` | Review Dev 1's Track A Repo Map & Context Inspector PRs; user doc "How agents see your code" | D | 2 | `P6-D1-03` |
| `P6-D2-09` | ⇄ Wire Dev 2's `SKILL.md` lint into CI; verify context events feed the Inspector | X | 1 | `P6-D2-10` |
| `P6-D2-10` | ⇄ `SKILL.md` lint script (frontmatter schema, token-size check) + skill-authoring guide; review `database-sql` skill | X | 5 | `P6-D2-02` |
| | **Developer 2 Individual Subtotal** | | **35** | |

- **Task-by-Task Technical Breakdown (Developer 2)**:
  - **`P6-D2-01` (3 h | R)**:
    - *Technical explanation*: Design readable stacked-bar context-window telemetry and explore capping dependency mini-graphs to top-$N$ PageRank nodes so browser memory stays low on 16 GB iGPU machines.
    - *Expected output*: Short UX & performance note guiding `P6-D1-04` and `P6-D1-05`.
  - **`P6-D2-02` (4 h | I)**:
    - *Technical explanation*: Implement `backend/src/ai_factory/skills/loader.py` parsing YAML frontmatter (`name`, `description`, `allowed_tools`, `token_budget`), supporting summary-only listing vs full-body injection, and serving `GET /api/v1/skills`.
    - *Expected output*: Skill loader + `/skills` registry endpoint.
  - **`P6-D2-03` (4 h | I)**:
    - *Technical explanation*: Write production-grade `backend-fastapi/SKILL.md` and `database-sql/SKILL.md` profiles containing concise architectural conventions, code snippets, and explicit anti-patterns tuned for `3b`/Flash models.
    - *Expected output*: Two lint-clean `SKILL.md` files under `skills/`.
  - **`P6-D2-04` (4 h | I)**:
    - *Technical explanation*: Upgrade Engineer v0 → v1 to assemble prompts dynamically from the task's `skill_profile` + Repo Map, and emit structured `context_budget` `RunEvent`s detailing exact token allocations (spec, skill, repo map, task prompt).
    - *Expected output*: Skill-parameterized Engineer v1 emitting budget telemetry.
  - **`P6-D2-05` (4 h | T)**:
    - *Technical explanation*: Add golden tag-extraction tests, property tests asserting Repo Map output never exceeds `2,000` tokens even on 50-file workspaces, `SKILL.md` loader tests, and an Engineer v0 vs v1 comparison test on Corpus Prompt 1.
    - *Expected output*: Passing Repo Map, loader, and v0-vs-v1 cassette tests.
  - **`P6-D2-06` (5 h | I)**:
    - *Technical explanation*: Build the **Skills Library** screen rendering skill profile cards, formatted `SKILL.md` instructions via `react-markdown` + `remark-gfm`, and task usage history.
    - *Expected output*: Functional Skills Library page.
  - **`P6-D2-07` (3 h | I)**:
    - *Technical explanation*: Implement the **Model Provider Settings** page displaying the alias-to-provider routing map (`reasoning`, `coder`, `fast`, `local`) and per-project `CLOUD_FREE` / `LOCAL_ONLY` toggle.
    - *Expected output*: Provider Settings screen wired to `/api/v1/providers` and project settings.
  - **`P6-D2-08` (2 h | D)**:
    - *Technical explanation*: Review Developer 1's Tree-sitter/PageRank PR and author a beginner-friendly guide explaining how Repo Map and `SKILL.md` shape agent context.
    - *Expected output*: PR review and `docs/guides/HOW_AGENTS_SEE_YOUR_CODE.md`.
  - **`P6-D2-09` (1 h | X | ⇄ Swing)**:
    - *Technical explanation*: Add Developer 2's `SKILL.md` lint script to `.github/workflows/ci.yml` and confirm `context_budget` events populate the UI Context Budget Inspector.
    - *Expected output*: CI skill-lint gate and live Inspector integration.
  - **`P6-D2-10` (5 h | X | ⇄ Swing)**:
    - *Technical explanation*: Write a Python `SKILL.md` linter validating required frontmatter fields and enforcing a maximum skill token size, write a Skill Authoring Guide, and peer-review `database-sql/SKILL.md`.
    - *Expected output*: `scripts/lint_skills.py`, `docs/guides/AUTHORING_SKILLS.md`, and skill review.

- **Developer 2 Total Hours**: `35 h` individual (`17 h` BE + `18 h` FE) + `6 h` shared = **`41 h`** · **Workload Balance**: `40 h` vs `41 h` = **`2.4%` variance** ✔

#### Shared tasks
*(Hours count once for each developer — **6 h each**)*

| ID | Shared Activity | Hrs | Participants & Outcome |
| :--- | :--- | :---: | :--- |
| `P6-S-01` | Kickoff: `/skills`, `/repo-map`, & `context_budget` event schema freeze | 2 | Agree on `SKILL.md` frontmatter schema, Repo Map API response, and `context_budget` `RunEvent` fields. |
| `P6-S-02` | Integration checkpoint: live Context Budget Inspector & Repo Map | 2 | Run Engineer v1 on a multi-file workspace and verify skills, PageRank scores, and Recharts token bars populate accurately in the browser. |
| `P6-S-03` | Phase demo, retrospective & doc updates | 2 | Demo v0 vs v1 comparison + Skills/Repo Map screens, review hours, update status docs. |

#### Parallel work

- **Developer 1 (Track A — Repo Map Vertical Slice)** owns Tree-sitter Python tag extraction and Personalized PageRank Repo Map (`<= 2,000` tokens) on the backend, paired with the Repo Map Explorer, Recharts Context Budget Inspector, and Vitest/Playwright visual regression tests on the frontend.
- **Developer 2 (Track B — Skills Vertical Slice)** owns the `SKILL.md` loader + `/skills` API, `backend-fastapi`/`database-sql` skills, Engineer v1 prompt assembly, and v0-vs-v1 cassette tests on the backend, paired with the Skills Library screen, `SKILL.md` linter, and Model Provider Settings page.

#### Integration checkpoints
- **IC-1 (End of Week 1 / Day 5)**: `/api/v1/skills` and `scripts/lint_skills.py` run green in GitHub Actions CI.
- **IC-2 (`P6-S-02` / Day 7)**: A live Engineer v1 run emits `context_budget` events rendered cleanly in the Context Budget Inspector below budget.

#### Weekly / Day-by-Day Schedule
*(1.5 weeks = 8 working days)*

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Joint / Checkpoint |
| :--- | :--- | :--- | :--- |
| **Day 1 (Mon W1)** | `P6-D1-01` Repo Map & `SKILL.md` research + ADR-009 (4h) | `P6-D2-01` Context UX & iGPU graph cap research (3h) | **`P6-S-01`** Skills/RepoMap/Budget schema freeze (2h) |
| **Day 2 (Tue W1)** | — | `P6-D2-02` `SKILL.md` loader + `/skills` API (4h); start `P6-D2-03` skills (1h); `P6-D2-10` `lint_skills.py` + authoring guide (4h); `P6-D2-07` Settings page (1h) | — |
| **Day 3 (Wed W1)** | start `P6-D1-02` Tree-sitter (2h) | Finish `P6-D2-03` `backend-fastapi` & `database-sql` (3h); Finish `P6-D2-07` (2h); start `P6-D2-06` Skills Library screen (3h) | — |
| **Day 4 (Thu W1)** | Finish `P6-D1-02` hash-cached tag extractor (4h); start `P6-D1-03` PageRank (1h); start `P6-D1-04` Repo Map UI (2h) | Finish `P6-D2-06` (2h); finish `P6-D2-10` review `database-sql` (1h) | — |
| **Day 5 (Fri W1)** | Finish `P6-D1-03` Repo Map + binary search ≤ 2K tokens (4h); Continue `P6-D1-04` ranked symbols + mini-graph (5h) | — | **IC-1**: `/skills` API + `lint_skills.py` green in CI |
| **Day 6 (Mon W2)** | `P6-D1-05` Recharts Context Budget Inspector (5h) | `P6-D2-04` Engineer v1 + `context_budget` events (4h); start `P6-D2-05` tests (1h) | — |
| **Day 7 (Tue W2)** | `P6-D1-06` Vitest + Playwright + visual regression (4h) | Finish `P6-D2-05` golden + v0/v1 tests (3h); `P6-D2-09` CI lint + verify events (1h) | **`P6-S-02` / IC-2**: Live context breakdown in UI (2h) |
| **Day 8 (Wed W2)** | `P6-D1-07` Review Dev 2 PRs + context doc (2h); Finish `P6-D1-06` (1h) | `P6-D2-08` Review Repo Map + user guide (2h) | **`P6-S-03`** Demo, retro & `main` PR (2h) |


#### Deliverables
- `backend/src/ai_factory/skills/`, `skills/backend-fastapi/SKILL.md`, `skills/database-sql/SKILL.md`, `backend/src/ai_factory/context/repo_map.py`, Engineer v1, `docs/adr/ADR-009-skills-and-repo-map.md`.
- `frontend/` Skills Library, Repo Map Explorer, Context Budget Inspector, Model Provider Settings page, `scripts/lint_skills.py`, `docs/guides/AUTHORING_SKILLS.md`, `docs/guides/HOW_AGENTS_SEE_YOUR_CODE.md`.

#### Acceptance criteria
1. On a 50-file workspace, `get_repo_map` consistently stays `<= 2,000` tokens while ranking task-relevant symbols highest.
2. Engineer v1 outperforms Engineer v0 on the Corpus Prompt 1 cassette comparison (fewer failed `SEARCH/REPLACE` edits).
3. All `SKILL.md` profiles pass `scripts/lint_skills.py` in GitHub Actions CI.
4. Skills Library, Repo Map Explorer, Context Budget Inspector, and Provider Settings pass Vitest and Playwright checks.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters Tree-sitter AST tag extraction, Personalized PageRank context ranking under strict token budgets (`<= 2,000` tokens), interactive dependency mini-graphs, Recharts context-window visualization, and Playwright visual regression.
- **Developer 2 (Full-Stack Track B)**: Masters progressive `SKILL.md` disclosure, skill-parameterized prompt assembly, empirical v0-vs-v1 cassette benchmarking, markdown/frontmatter linting, and provider-routing settings UIs.

#### Risks and blockers
- **`tree-sitter` language package API mismatches across versions**: *Mitigation*: Pin exact `tree-sitter` and `tree-sitter-language-pack` versions in `backend/pyproject.toml` during `P6-D1-01`.
- **Playwright graph screenshot flakiness across OS/font rendering**: *Mitigation*: Use deterministic ELK seeds and constrain screenshot assertions to stabilized layout containers with reasonable pixel thresholds.
- **1.5-week overrun buffer**: *Mitigation*: Cut the Repo Map dependency mini-graph first (keep the ranked file/symbol list); never cut the `<= 2,000` token budget enforcement.

#### GitHub workflow
- **Phase branch**: `phase/phase-6-skills-repo-map` (cut from `main` by **Developer 2**).
- **Feature branches**: `feature/skills-loader-profiles`, `feature/context-treesitter-repomap`, `feature/ui-skills-repomap`, `feature/ui-context-inspector-settings`.
- **Merge sequence**: Schema Contract PR → `SKILL.md` Loader + Lint PRs → Tree-sitter/PageRank + Skills UI PRs → Engineer v1 + Context Inspector PRs → `phase/phase-6-skills-repo-map` → `main` PR reviewed by Developer 1.

#### Phase completion checklist
- [ ] `ADR-009` committed and reviewed.
- [ ] `skills/backend-fastapi/SKILL.md` and `skills/database-sql/SKILL.md` pass CI lint.
- [ ] Repo Map `<= 2,000` token property test passes on 50-file fixture.
- [ ] Engineer v1 vs v0 comparison passes; Context Budget Inspector renders live events.
- [ ] `PROJECT_STATUS.md` and `CHANGELOG.md` updated; phase branch merged into `main`.

---

### Phase 7 — Human Approval (HITL) & Workflow Control

#### Duration
**1.5 weeks** (Cumulative weeks: `9.0 → 10.5`) · **Branch**: `phase/phase-7-hitl-workflow-control`

#### Objective
Introduce **Redis 7 + ARQ** and LangGraph `interrupt()` / `Command(resume=...)` so runs pause cleanly at durable **Human-in-the-Loop (HITL)** approval gates (spec approval, dependency install, QA escalation, and merge approval) with zero worker CPU/RAM while waiting, alongside run lifecycle controls (pause, resume, cancel) and Proof-Backed Approval Cards in the UI.

#### Why this phase matters
- **Why Redis + ARQ arrive here (and not earlier)**: During Phases 1–6, in-process asyncio tasks and an in-memory event ring buffer kept one fewer container off our 16 GB laptop. Phase 7 is the first phase that **genuinely needs** Redis + ARQ: when a graph hits `interrupt()`, the ARQ worker must exit cleanly (using 0 CPU/RAM while a human reviews for minutes or hours), FastAPI must enqueue a resume job into ARQ upon human approval, and live events must cross the worker ↔ API process boundary via Redis Pub/Sub + Streams.
- **Safety before automated repair**: Phase 8's QA escalation gate and Phase 9's merge gate both rely directly on the HITL interrupt machinery built and proven here.

#### Prerequisites
- Phase 6 merged into `main`.
- Docker Compose running PostgreSQL 16 cleanly with headroom for lightweight Redis (`maxmemory 128mb`).

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 19 h Backend/AI + 16 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P7-D1-01` | Research HITL review UX (friction vs safety, proof-backed review), dialog a11y and keyboard shortcuts | R | 3 | Phase 6 |
| `P7-D1-02` | Compose `redis` (`maxmemory 128mb`, no persistence), ARQ worker entrypoint, move run execution to ARQ start/resume jobs | I | 6 | `P7-D2-01` |
| `P7-D1-03` | Event bus migration: Redis Pub/Sub + capped per-run Stream for Last-Event-ID replay; SSE reads from Redis | I | 5 | `P7-D1-02` |
| `P7-D1-04` | Tests: interrupt → worker exit → resume in a new worker from checkpoint; idempotent double-approve; cancel mid-node | T | 6 | `P7-D2-03` |
| `P7-D1-05` | Spec edit mode: inline schema-validated editing with a diff against the original before submit | I | 6 | `P7-D2-04` |
| `P7-D1-06` | Run controls; paused/waiting node styling in graph; notifications (toast + title badge) | I | 5 | `P7-D2-03` |
| `P7-D1-07` | Global Approvals inbox page + sidebar count badge | I | 2 | `P7-D2-04` |
| `P7-D1-08` | Review Dev 2 PRs; update `SYSTEM_ARCHITECTURE.md` data flow | D | 2 | — |
| | **Developer 1 Individual Subtotal** | | **35** | |

- **Task-by-Task Technical Breakdown (Developer 1)**:
  - **`P7-D1-01` (3 h | R)**:
    - *Technical explanation*: Design low-friction yet safety-preserving Proof-Backed Approval Card patterns (clear risk summaries, explicit keyboard focus management, accessible modal/drawer ARIA roles, and confirmation guards against accidental clicks).
    - *Expected output*: Short HITL UX & accessibility checklist.
  - **`P7-D1-02` (6 h | I)**:
    - *Technical explanation*: Add `redis` (`redis:7-alpine`, `maxmemory 128mb`, persistence disabled for low RAM) to `docker-compose.yml`, build `ai_factory/worker.py` (ARQ entrypoint), and move run start/resume execution out of FastAPI's process into ARQ jobs.
    - *Expected output*: Compose `redis` service + ARQ worker running graph jobs asynchronously.
  - **`P7-D1-03` (5 h | I)**:
    - *Technical explanation*: Migrate Phase 4's in-process event bus to Redis: workers publish `RunEvent`s to both a live Pub/Sub channel and a `MAXLEN`-capped Redis Stream (`run:{id}:events`), while FastAPI's SSE endpoint reads missed Stream entries on `Last-Event-ID` before subscribing to Pub/Sub.
    - *Expected output*: Cross-process Redis event bus supporting zero-gap reconnects across worker restarts.
  - **`P7-D1-04` (6 h | T)**:
    - *Technical explanation*: Write integration tests proving: (1) gate hit → ARQ job exits → resume in a brand-new worker from Postgres checkpoint, (2) double-submission of `approve` is idempotent, and (3) `cancel` stops execution cleanly within one node boundary.
    - *Expected output*: Passing HITL, worker-restart, idempotency, and cancel test suite.
  - **`P7-D1-05` (6 h | I)**:
    - *Technical explanation*: Add an inline Spec Edit mode inside the Spec Approval card validated with `zod`, showing a live diff against the agent's original `ProjectSpec` before submitting the modified spec to resume the run.
    - *Expected output*: Schema-validated inline spec editor with pre-submit diff preview.
  - **`P7-D1-06` (5 h | I)**:
    - *Technical explanation*: Wire Run Control buttons (`Pause`, `Resume`, `Cancel`), add distinct amber "awaiting human approval" styling on paused `@xyflow/react` nodes, and trigger toast + browser tab title notifications when a gate opens.
    - *Expected output*: Live run controls, paused graph styling, and attention notifications.
  - **`P7-D1-07` (2 h | I)**:
    - *Technical explanation*: Implement the global **Approvals Inbox** page listing all pending gates across projects alongside a live pending-count badge in the main navigation sidebar.
    - *Expected output*: Global Approvals Inbox screen + sidebar badge.
  - **`P7-D1-08` (2 h | D)**:
    - *Technical explanation*: Review Developer 2's approval card, spec editor, and inbox PRs; update [SYSTEM_ARCHITECTURE.md](architecture/SYSTEM_ARCHITECTURE.md) with the Redis/ARQ cross-process control and event flow.
    - *Expected output*: PR reviews and updated system architecture diagram/text.

- **Developer 1 Total Hours**: `35 h` individual (`19 h` BE + `16 h` FE) + `6 h` shared = **`41 h`**

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 16 h Backend/AI + 18 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P7-D2-01` | Research interrupt/resume semantics, ARQ idempotency, Pub/Sub vs Streams for replay; ADR-010 | R | 4 | Phase 6 |
| `P7-D2-02` | HITL gates via `interrupt()`: spec approval, dependency install, QA escalation, merge approval; `approval_gates` persistence | I | 6 | `P7-D1-02`, `P7-S-01` |
| `P7-D2-03` | Decision APIs (approve / request changes → `human_feedback` / validated spec edit) + run control (cancel, pause-at-next-node, resume) | I | 5 | `P7-D2-02` |
| `P7-D2-04` | Approval card framework + gate-specific cards (spec; dependency install with package/registry; escalation with failing log; merge) | I | 7 | `P7-S-01` |
| `P7-D2-05` | Playwright: pause at spec gate → edit + approve → resume; request-changes loop; SSE reconnect across worker restart | T | 6 | `P7-D1-05`, `P7-D1-03` |
| `P7-D2-06` | Review Dev 1's Track A worker/Redis/spec-edit PRs; user doc "Approving agent work safely" | D | 2 | `P7-D2-02` |
| `P7-D2-07` | ⇄ Joint resume/reconnect debugging across Redis SSE and Playwright | X | 1 | `P7-D2-05` |
| `P7-D2-08` | ⇄ Gate payload/decision contract, MSW gate scenarios, client regen | X | 3 | `P7-S-01` |
| | **Developer 2 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 2)**:
  - **`P7-D2-01` (4 h | R)**:
    - *Technical explanation*: Research LangGraph's `interrupt()` + `Command(resume=...)` payload contract with `AsyncPostgresSaver`, ARQ worker job idempotency keys, and combining Redis Pub/Sub (live push) with capped Redis Streams (history replay for `Last-Event-ID`).
    - *Expected output*: `docs/adr/ADR-010-redis-arq-hitl.md`.
  - **`P7-D2-02` (6 h | I)**:
    - *Technical explanation*: Implement the 4 HITL gates (`spec_approval`, `dependency_install`, `qa_escalation`, `merge_approval`) using LangGraph `interrupt()`, persisting pending gate records in PostgreSQL `approval_gates` and returning control so the ARQ job exits cleanly while awaiting human action.
    - *Expected output*: Durable HITL interrupt machinery + `approval_gates` persistence.
  - **`P7-D2-03` (5 h | I)**:
    - *Technical explanation*: Build decision endpoints (`POST /runs/{id}/gates/{gateId}/decision` supporting `approve`, `request_changes` with `human_feedback`, and schema-validated inline spec edits) with idempotency guards, plus run controls (`cancel`, `pause`, `resume`).
    - *Expected output*: Gate decision and run control FastAPI endpoints enqueueing ARQ resume jobs.
  - **`P7-D2-04` (7 h | I)**:
    - *Technical explanation*: Build a polymorphic Approval Card framework plus four specialized gate cards: Spec Approval, Dependency Install (listing exact package names, versions, and target registry), QA Escalation (failing log excerpt), and Merge Approval.
    - *Expected output*: Gate-specific Proof-Backed Approval Cards.
  - **`P7-D2-05` (6 h | T)**:
    - *Technical explanation*: Write Playwright E2E tests covering: (1) pausing at the spec gate → editing + approving → resuming to completion, (2) requesting changes (`human_feedback` loop), and (3) reconnecting SSE cleanly across an ARQ worker restart.
    - *Expected output*: Comprehensive HITL Playwright suite.
  - **`P7-D2-06` (2 h | D)**:
    - *Technical explanation*: Review Developer 1's Redis/ARQ/HITL PRs and write a concise user guide explaining each approval gate and how to safely review agent proposals.
    - *Expected output*: PR reviews and `docs/guides/APPROVING_AGENT_WORK.md`.
  - **`P7-D2-07` (1 h | X | ⇄ Swing)**:
    - *Technical explanation*: Pair with Developer 2 to debug live SSE stream continuity and gate state synchronization during Playwright worker-restart tests.
    - *Expected output*: Smooth end-to-end resume verified in the browser.
  - **`P7-D2-08` (3 h | X | ⇄ Swing)**:
    - *Technical explanation*: Co-define typed gate payload/decision OpenAPI schemas, regenerate TypeScript clients (`pnpm gen:api`), and create MSW scenarios simulating paused gates and resume transitions.
    - *Expected output*: Updated API types and MSW gate mock scenarios.

- **Developer 2 Total Hours**: `34 h` individual (`16 h` BE + `18 h` FE) + `6 h` shared = **`40 h`** · **Workload Balance**: `41 h` vs `40 h` = **`2.4%` variance** ✔

#### Shared tasks
*(Hours count once for each developer — **6 h each**)*

| ID | Shared Activity | Hrs | Participants & Outcome |
| :--- | :--- | :---: | :--- |
| `P7-S-01` | Kickoff: gate payload, decision, & run-control contract freeze | 2 | Freeze OpenAPI types for the 4 gate payloads, decision actions (`approve`/`request_changes`/`edit_spec`), and `gate_waiting` / `gate_resolved` `RunEvent`s. |
| `P7-S-02` | Integration checkpoint: live browser HITL approve & request-changes cycle | 2 | Run a real ARQ worker, pause at Spec Approval, restart the worker/stack, approve in the UI, and verify execution resumes seamlessly. |
| `P7-S-03` | Phase demo, retrospective & doc updates | 2 | Demo zero-CPU paused state + restart-resume + inbox, review hours, update status docs. |

#### Parallel work

- **Developer 1 (Track A — Worker & Controls Slice)** owns Redis 7 + ARQ worker setup, Redis Pub/Sub + Streams SSE migration, and interrupt/resume/cancel backend tests, paired with the HITL UX research, inline schema-validated Spec Edit Mode with diff, run lifecycle controls/notifications, and Global Approvals inbox UI.
- **Developer 2 (Track B — Gates & Approval Cards Slice)** owns LangGraph `interrupt()` HITL gates (`approval_gates`), decision/run-control APIs, and ADR-010 on the backend, paired with the Approval Card framework (all 4 gate cards), gate payload contract/MSW scenarios, and Playwright pause/edit/resume E2E tests.

#### Integration checkpoints
- **IC-1 (End of Week 1 / Day 5)**: Events flow cleanly from an ARQ worker through Redis Pub/Sub + Streams to the browser SSE hook.
- **IC-2 (`P7-S-02` / Day 7)**: Full approve and request-changes cycle executes end-to-end in the browser with a real ARQ worker.

#### Weekly / Day-by-Day Schedule
*(1.5 weeks = 8 working days)*

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Joint / Checkpoint |
| :--- | :--- | :--- | :--- |
| **Day 1 (Mon W1)** | `P7-D1-01` HITL UX & keyboard/dialog a11y research (3h) | `P7-D2-01` Interrupt/ARQ/Streams research & ADR-010 (4h) | **`P7-S-01`** Gate & control contract freeze (2h) |
| **Day 2 (Tue W1)** | `P7-D1-02` Compose `redis` + ARQ worker run migration (5h) | `P7-D2-08` Gate OpenAPI contract + MSW scenarios (3h); start `P7-D2-04` cards (2h) | — |
| **Day 3 (Wed W1)** | Finish `P7-D1-02` (1h); `P7-D1-03` Redis Pub/Sub + Stream SSE (4h) | Continue `P7-D2-04` 4 gate-specific cards (5h) | — |
| **Day 4 (Thu W1)** | Finish `P7-D1-03` (1h); `P7-D1-05` Inline schema-validated Spec Edit mode + diff (5h) | `P7-D2-02` LangGraph `interrupt()` gates (4h) | — |
| **Day 5 (Fri W1)** | Finish `P7-D1-05` (1h); `P7-D1-06` Run controls + paused node UI + toasts (4h) | Finish `P7-D2-02` (2h); start `P7-D2-03` Decision + Control APIs (3h) | **IC-1**: ARQ → Redis → Browser SSE verified |
| **Day 6 (Mon W2)** | start `P7-D1-04` restart/idempotency tests (3h); Finish `P7-D1-06` (1h); `P7-D1-07` Approvals Inbox + badge (2h) | Finish `P7-D2-03` (2h); start `P7-D2-05` (2h) | — |
| **Day 7 (Tue W2)** | Finish `P7-D1-04` (3h) | `P7-D2-07` joint resume debugging (1h); Finish `P7-D2-05` HITL Playwright suite (4h) | **`P7-S-02` / IC-2**: Real worker pause → restart → approve → resume (2h) |
| **Day 8 (Wed W2)** | `P7-D1-08` Review Dev 2 PRs + `SYSTEM_ARCHITECTURE.md` (2h) | `P7-D2-06` Review HITL PRs + user guide (2h) | **`P7-S-03`** Demo, retro & `main` PR (2h) |


#### Deliverables
- `docker-compose.yml` (`redis` service), `backend/src/ai_factory/worker.py` (ARQ), Redis Pub/Sub + Stream event bus, HITL `interrupt()` gates & decision/control APIs, `docs/adr/ADR-010-redis-arq-hitl.md`.
- `frontend/` Approval Card framework (4 gate types), inline Spec Edit diff mode, Run Controls, Approvals Inbox + sidebar badge, `docs/guides/APPROVING_AGENT_WORK.md`.

#### Acceptance criteria
1. While waiting at any HITL gate, zero worker processes are executing that run (`0%` CPU, worker exits cleanly).
2. Stopping and restarting the entire stack (API + ARQ worker) while paused at a gate still resumes cleanly from the exact Postgres checkpoint upon human approval.
3. Double-clicking "Approve" is strictly idempotent (returns cleanly without duplicating resume jobs).
4. Triggering "Cancel" halts the run within one graph node boundary.
5. Added Docker RAM footprint for Redis + ARQ stays `<= 200 MB` (`maxmemory 128mb` enforced).

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters Redis 7 + ARQ async job queues, cross-process Redis Pub/Sub + Streams SSE replay, interrupt/resume recovery testing, inline schema-validated diff editing, and run lifecycle UI controls.
- **Developer 2 (Full-Stack Track B)**: Masters LangGraph `interrupt()`/`Command(resume=...)` state machines, idempotent decision APIs, accessible multi-variant Proof-Backed Approval Cards, and end-to-end Playwright testing across worker restarts.

#### Risks and blockers
- **Lost SSE events between reading Redis Stream history and subscribing to Pub/Sub**: *Mitigation*: Subscribe to Pub/Sub *before* reading the Stream up to the latest ID, deduplicating by monotonically increasing event sequence ID.
- **Stale `auto_approve=True` path accidentally bypassing gates in production mode**: *Mitigation*: Default `auto_approve=False` globally and restrict auto-approval strictly to explicit test flags.
- **1.5-week overrun buffer**: *Mitigation*: Cut the global Approvals Inbox page first (keep in-run approval cards); never cut worker exit at gate or idempotent decision handling.

#### GitHub workflow
- **Phase branch**: `phase/phase-7-hitl-workflow-control` (cut from `main` by **Developer 1**).
- **Feature branches**: `feature/infra-redis-arq`, `feature/orchestrator-hitl-gates`, `feature/ui-approval-cards-editor`, `feature/ui-run-controls-inbox`.
- **Merge sequence**: Gate Contract PR → Compose Redis + ARQ + MSW Gate PRs → Redis Event Bus + Approval Cards PRs → Decision API + Spec Editor + Playwright PRs → `phase/phase-7-hitl-workflow-control` → `main` PR reviewed by Developer 2.

#### Phase completion checklist
- [ ] `ADR-010` committed and reviewed.
- [ ] Redis `maxmemory 128mb` and ARQ worker verified; added RAM `<= 200 MB`.
- [ ] Interrupt → full stack restart → approve → resume integration test passes.
- [ ] Double-approve idempotency and mid-node cancel verified.
- [ ] `SYSTEM_ARCHITECTURE.md`, `PROJECT_STATUS.md`, and `CHANGELOG.md` updated; phase branch merged into `main`.

---

### Phase 8 — Automated Testing, Self-Correction & Code Review

#### Duration
**1.5 weeks** (Cumulative weeks: `10.5 → 12.0`) · **Branch**: `phase/phase-8-qa-correction-review`

#### Objective
Replace the remaining QA and Code Review stubs with an execution-grounded **Verifier & QA agent** (`ruff`, `mypy`, and `pytest` via JUnit XML inside the Phase 3 Docker sandbox), a **bounded self-correction loop** (`max_qa_retries=3` escalating to Phase 7's HITL gate on exhaustion), a **Code Review & Docs agent** producing Proof-Backed Review Cards, episodic error-memory capture for Phase 11 RAG, and a deterministic 6-repo seeded-bug test suite.

#### Why this phase matters
- **The Golden Rule of Verification**: An LLM can **never** self-certify that code works—only real sandbox execution with `exit_code == 0` counts as passing.
- **Deterministic bug-fix proving ground**: Developer 2's 6 seeded-bug FastAPI fixtures test the QA → Engineer correction loop reproducibly without waiting for random LLM mistakes.
- **Fueling Phase 11 RAG**: Capturing verified `(failure → fix)` pairs starting in Phase 8 builds real episodic error memory to index later.

#### Prerequisites
- Phases 3, 6, and 7 merged into `main` (Docker sandbox, Engineer v1, and HITL escalation gates operational).

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 18 h Backend/AI + 16 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P8-D1-01` | Research test-explorer and trace-collapsing UX patterns | R | 3 | Phase 7 |
| `P8-D1-02` | QA agent: ruff/mypy/pytest in sandbox, JUnit XML → `VerificationReport`, fix hints via `fast` alias; only `exit_code == 0` passes | I | 6 | `P8-D2-01`, Phase 3 |
| `P8-D1-03` | Bounded correction loop QA → Engineer (`max_qa_retries=3`), escalation gate on exhaustion, retry metrics | I | 5 | `P8-D1-02`, Phase 7 |
| `P8-D1-04` | Capture episodic error memory (failure → verified-fix pairs) as artifacts for P11 indexing | I | 3 | `P8-D1-03` |
| `P8-D1-05` | Verification Report view: test tree, collapsible traces with file:line links into the code viewer, ruff/mypy diagnostics | I | 7 | `P8-S-01` |
| `P8-D1-06` | Correction loop timeline: per-attempt diffs, failing-test trend, back-edge animation + retry counter in graph | I | 6 | `P8-D1-05` |
| `P8-D1-07` | Review Dev 2 PRs; `AGENT_ARCHITECTURE.md` as-built | D | 2 | — |
| `P8-D1-08` | ⇄ Pair on integrating seeded-bug fixtures into QA tests | X | 2 | `P8-D2-08` |
| | **Developer 1 Individual Subtotal** | | **34** | |

- **Task-by-Task Technical Breakdown (Developer 1)**:
  - **`P8-D1-01` (3 h | R)**:
    - *Technical explanation*: Research clean test-explorer hierarchies (grouped by suite/status, collapsing verbose pytest tracebacks while keeping assertion diffs prominent) and deep-linking `file:line` diagnostics into Phase 3's `#L<n>` Shiki code viewer.
    - *Expected output*: Short UI pattern note guiding `P8-D1-05`.
  - **`P8-D1-02` (6 h | I)**:
    - *Technical explanation*: Implement the **Verifier & QA agent** running `ruff check`, `mypy`, and `pytest --junitxml=/tmp/report.xml` inside Phase 3's hardened Docker sandbox, parsing results with `junitparser` into `VerificationReport`, generating targeted fix hints via the `fast` alias, and enforcing `passed = (exit_code == 0)` deterministically in Python code.
    - *Expected output*: `backend/src/ai_factory/agents/verifier_qa.py` producing structured `VerificationReport` artifacts.
  - **`P8-D1-03` (5 h | I)**:
    - *Technical explanation*: Wire the bounded QA → Engineer v1 self-correction loop (`max_qa_retries = 3`), tracking per-attempt diffs/metrics and triggering Phase 7's `qa_escalation` HITL interrupt with the exact failing log if attempt 3 still fails.
    - *Expected output*: Self-correction loop + escalation gate wiring in `StateGraph`.
  - **`P8-D1-04` (3 h | I)**:
    - *Technical explanation*: Whenever a failed QA attempt is fixed by a subsequent Engineer attempt (`exit_code == 0`), persist the structured `(error_signature, root_cause, verified_diff)` pair as an artifact ready for Phase 11's RAG indexer.
    - *Expected output*: Episodic error-memory artifact emitter.
  - **`P8-D1-05` (7 h | I)**:
    - *Technical explanation*: Build the **Verification Report** screen rendering pass/fail test trees, collapsible stack traces with clickable `file:line` anchors into the Code Viewer, and categorized `ruff` / `mypy` diagnostic lists.
    - *Expected output*: `VerificationReportView` component on Run Detail.
  - **`P8-D1-06` (6 h | I)**:
    - *Technical explanation*: Build the **Correction Loop Timeline** displaying per-attempt diffs, a failing-test count trendline across attempts 1–3, and live back-edge animation + retry counter badge on the `@xyflow/react` graph.
    - *Expected output*: Visual retry timeline and animated QA → Engineer back-edge.
  - **`P8-D1-07` (2 h | D)**:
    - *Technical explanation*: Review Developer 2's verification/review UI and seeded-bug PRs, and update [AGENT_ARCHITECTURE.md](architecture/AGENT_ARCHITECTURE.md) with as-built QA and Reviewer contracts.
    - *Expected output*: PR reviews and updated `AGENT_ARCHITECTURE.md`.
  - **`P8-D1-08` (2 h | X | ⇄ Swing)**:
    - *Technical explanation*: Pair with Developer 2 to run the 6 seeded-bug fixtures through the QA loop and verify detection, parsing, and repair behavior.
    - *Expected output*: Seeded-bug QA integration suite passing.

- **Developer 1 Total Hours**: `34 h` individual (`18 h` BE + `16 h` FE) + `6 h` shared = **`40 h`**

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 16 h Backend/AI + 19 h Frontend/UI)*

| ID | Task | Type | Hrs | Depends on |
| :--- | :--- | :---: | :---: | :--- |
| `P8-D2-01` | Research execution-grounded self-repair and budget-safe failure summarization; ADR-011 | R | 3 | Phase 7 |
| `P8-D2-02` | Code Review & Docs agent: diff + spec + report → `ReviewCard` (security checklist, compliance, risk, verdict; `max_review_retries=2`) + generated `README.md`/`AGENTS.md` | I | 7 | `P8-D1-02` |
| `P8-D2-03` | Tests: JUnit goldens, loop termination, verdict routing, cassette E2E on corpus prompts 1–2 | T | 6 | `P8-D2-02` |
| `P8-D2-04` | Proof-Backed Review Card: verdict, risk, security checklist, spec-compliance matrix, embedded diff + linked test proof | I | 6 | `P8-S-01` |
| `P8-D2-05` | Vitest for parsers/renderers; Playwright: seeded bug → retries → green → review card | T | 5 | `P8-D1-06`, `P8-D2-04` |
| `P8-D2-06` | `VerificationReport`/`ReviewCard` OpenAPI schema update + client regen | X | 1 | `P8-S-01` |
| `P8-D2-07` | Review Dev 1's Track A QA/correction/Verification Report PRs; doc "Reading verification proof" | D | 2 | `P8-D2-02` |
| `P8-D2-08` | ⇄ Seeded-bug fixtures: 6 small FastAPI repos with known failing tests / lint / type errors for deterministic QA-loop verification | X | 5 | Phase 3 |
| | **Developer 2 Individual Subtotal** | | **35** | |

- **Task-by-Task Technical Breakdown (Developer 2)**:
  - **`P8-D2-01` (3 h | R)**:
    - *Technical explanation*: Research failure-log compression (extracting failing test names, tracebacks, and `ruff`/`mypy` line diagnostics without blowing `3b`/Groq token budgets) and bounded self-repair termination guarantees.
    - *Expected output*: `docs/adr/ADR-011-qa-self-correction-review.md`.
  - **`P8-D2-02` (7 h | I)**:
    - *Technical explanation*: Implement the **Code Review & Docs agent** inspecting the workspace Git diff, `ProjectSpec`, and `VerificationReport` to emit a typed `ReviewCard` (security checklist, spec compliance matrix, risk rating, approve/reject verdict capped at `max_review_retries = 2`) plus generated `README.md` and `AGENTS.md` for the target project.
    - *Expected output*: `backend/src/ai_factory/agents/code_reviewer.py`.
  - **`P8-D2-03` (6 h | T)**:
    - *Technical explanation*: Write unit tests for JUnit XML parsing, strict `exit_code == 0` enforcement (confirming an LLM JSON claim of `"passed": true` is overridden if sandbox exit code is non-zero), loop termination at 3 retries, review verdict routing, and cassette E2E tests on Corpus Prompts 1–2.
    - *Expected output*: Passing QA, retry-loop, and Reviewer test suite.
  - **`P8-D2-04` (6 h | I)**:
    - *Technical explanation*: Build the **Proof-Backed Review Card** presenting the Reviewer's verdict, risk score, security checklist, spec-compliance matrix, embedded diff summary, and direct links to the verified `VerificationReport`.
    - *Expected output*: `ReviewCardView` component integrated into Run Detail and Merge Approval.
  - **`P8-D2-05` (5 h | T)**:
    - *Technical explanation*: Write Vitest unit tests for verification/review UI components and an end-to-end Playwright test running a seeded-bug fixture through retry → green tests → Proof-Backed Review Card.
    - *Expected output*: Passing Vitest + Playwright correction-loop E2E test.
  - **`P8-D2-06` (1 h | X)**:
    - *Technical explanation*: Update OpenAPI schemas for `VerificationReport` and `ReviewCard` and run `pnpm gen:api` to refresh TypeScript client types and MSW fixtures.
    - *Expected output*: Updated `schema.d.ts` and MSW verification/review mocks.
  - **`P8-D2-07` (2 h | D)**:
    - *Technical explanation*: Review Developer 1's QA and Reviewer PRs for schema clarity and write a short guide explaining how to inspect proof-backed verification cards before merging.
    - *Expected output*: PR reviews and `docs/guides/READING_VERIFICATION_PROOF.md`.
  - **`P8-D2-08` (5 h | X | ⇄ Swing)**:
    - *Technical explanation*: Create 6 small deterministic FastAPI fixture repositories with known planted errors (e.g., failing pytest assertion, missing import, ruff unused variable, mypy type mismatch, broken Pydantic schema, and one intentionally unfixable/ambiguous logic bug to verify escalation).
    - *Expected output*: `backend/tests/fixtures/seeded_bugs/` (6 self-contained FastAPI repos).

- **Developer 2 Total Hours**: `35 h` individual (`16 h` BE + `19 h` FE) + `6 h` shared = **`41 h`** · **Workload Balance**: `40 h` vs `41 h` = **`2.4%` variance** ✔

#### Shared tasks
*(Hours count once for each developer — **6 h each**)*

| ID | Shared Activity | Hrs | Participants & Outcome |
| :--- | :--- | :---: | :--- |
| `P8-S-01` | Kickoff: `VerificationReport`, `ReviewCard`, & retry-event schema freeze | 2 | Freeze JUnit-derived `VerificationReport`, `ReviewCard`, and QA retry `RunEvent` schemas before parallel work. |
| `P8-S-02` | Integration checkpoint: live seeded-bug → retries → green → Review Card | 2 | Execute a real seeded-bug run in the browser and verify live retry back-edge animation, passing report, and Proof-Backed Review Card. |
| `P8-S-03` | Phase demo, retrospective & doc updates | 2 | Demo `>= 5/6` seeded bugs auto-fixed + escalation on #6, review hours, update status docs. |

#### Parallel work

- **Developer 1 (Track A — QA & Correction Vertical Slice)** owns the execution-grounded QA agent (`ruff`/`mypy`/`pytest` + `junitparser`), bounded QA→Engineer correction loop, and episodic error-memory capture on the backend, paired with the Verification Report view (test tree + collapsible traces) and Correction Loop Timeline UI.
- **Developer 2 (Track B — Code Review Vertical Slice)** owns the Code Review & Docs agent (`ReviewCard`), QA/review cassette tests, and ADR-011 on the backend, paired with the Proof-Backed Review Card UI, 6 seeded-bug FastAPI fixtures, OpenAPI schema regen, and Playwright seeded-bug E2E tests.

#### Integration checkpoints
- **IC-1 (End of Week 1 / Day 5)**: All 6 seeded-bug repositories are detected and parsed into accurate `VerificationReport`s inside the Docker sandbox.
- **IC-2 (`P8-S-02` / Day 7)**: Browser run visibly animates QA retries → green verification → Proof-Backed Review Card.

#### Weekly / Day-by-Day Schedule
*(1.5 weeks = 8 working days)*

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Joint / Checkpoint |
| :--- | :--- | :--- | :--- |
| **Day 1 (Mon W1)** | `P8-D1-01` Test-explorer & trace-collapse UX research (3h) | `P8-D2-01` Self-repair & failure summary research + ADR-011 (3h) | **`P8-S-01`** `VerificationReport` / `ReviewCard` freeze (2h) |
| **Day 2 (Tue W1)** | `P8-D1-02` QA agent (`ruff`/`mypy`/`pytest` + JUnit XML) (5h) | `P8-D2-06` OpenAPI regen (1h); `P8-D2-08` 6 seeded-bug FastAPI repos (4h) | — |
| **Day 3 (Wed W1)** | Finish `P8-D1-02` (1h); `P8-D1-03` Bounded retry loop + escalation (4h); `P8-D1-05` Verification Report view (4h) | Finish `P8-D2-08` (1h) | — |
| **Day 4 (Thu W1)** | Finish `P8-D1-03` (1h); Finish `P8-D1-05` (3h); `P8-D1-06` Correction loop timeline (2h) | `P8-D2-02` Code Review & Docs agent (4h) | — |
| **Day 5 (Fri W1)** | `P8-D1-04` Episodic error memory (2h); Finish `P8-D1-06` (4h) | Finish `P8-D2-02` (3h); start `P8-D2-04` Review Card (1h) | **IC-1**: All 6 seeded bugs detected & parsed |
| **Day 6 (Mon W2)** | Finish `P8-D1-04` (1h) | `P8-D2-03` JUnit/loop/cassette tests (4h); Finish `P8-D2-04` Proof-Backed Review Card (5h) | — |
| **Day 7 (Tue W2)** | `P8-D1-08` Pair on seeded-bug QA integration (2h) | Finish `P8-D2-03` (2h); `P8-D2-05` Vitest + Playwright seeded-bug → review E2E (4h) | **`P8-S-02` / IC-2**: Browser seeded-bug retry → green → Review Card (2h) |
| **Day 8 (Wed W2)** | `P8-D1-07` Review Dev 2 PRs + `AGENT_ARCHITECTURE.md` (2h) | Finish `P8-D2-05` (1h); `P8-D2-07` Review QA/Reviewer PRs + guide (2h) | **`P8-S-03`** Demo, retro & `main` PR (2h) |


#### Deliverables
- `backend/src/ai_factory/agents/verifier_qa.py`, `code_reviewer.py`, bounded correction loop + escalation gate, episodic error-memory artifacts, `docs/adr/ADR-011-qa-self-correction-review.md`.
- `frontend/` `VerificationReportView`, Correction Loop Timeline, graph retry back-edge animation, `ReviewCardView`, `backend/tests/fixtures/seeded_bugs/` (6 repos), `docs/guides/READING_VERIFICATION_PROOF.md`.

#### Acceptance criteria
1. `>= 5/6` seeded-bug fixtures are automatically repaired within `max_qa_retries = 3` on the cloud free tier.
2. When retries are exhausted on the intentional escalation case, Phase 7's `qa_escalation` HITL gate triggers containing the exact failing sandbox log.
3. Covered by automated unit test: an LLM output claiming `"passed": true` is rejected if sandbox `exit_code != 0`.
4. Verification Report, Correction Timeline, and Proof-Backed Review Card pass Vitest and Playwright E2E checks.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters execution-grounded AI verification (`junitparser`, `mypy`, `ruff`), bounded QA→Engineer self-repair loops, episodic error-memory capture, collapsible test-trace viewers, and retry-timeline visualization.
- **Developer 2 (Full-Stack Track B)**: Masters automated Proof-Backed Code Review generation, seeded-bug fixture engineering, evidence-linked Review Card UIs, and deterministic end-to-end QA loop verification.

#### Risks and blockers
- **Engineer v1 stuck repeating the same broken `SEARCH/REPLACE` edit across retries**: *Mitigation*: Inject previous attempt diff + exact `junit`/`mypy` error lines into the retry prompt and record episodic failure signatures.
- **Large pytest tracebacks overflowing `fast` hint or `3b` context windows**: *Mitigation*: Truncate stdout/stderr around assertion blocks in `P8-D1-02` before calling the hint generator.
- **1.5-week overrun buffer**: *Mitigation*: Cut generated `AGENTS.md` in `P8-D2-02` first; never cut the `exit_code == 0` enforcement rule or escalation gate.

#### GitHub workflow
- **Phase branch**: `phase/phase-8-qa-correction-review` (cut from `main` by **Developer 2**).
- **Feature branches**: `feature/agents-qa-loop`, `feature/agents-code-reviewer`, `feature/ui-verification-timeline`, `feature/ui-review-card`, `test/seeded-bug-fixtures`.
- **Merge sequence**: Report/Card Schema PR → QA Agent + Seeded-Bug Fixtures PRs → Correction Loop + Verification Timeline PRs → Reviewer Agent + Review Card + Playwright PRs → `phase/phase-8-qa-correction-review` → `main` PR reviewed by Developer 1.

#### Phase completion checklist
- [ ] `ADR-011` committed and reviewed.
- [ ] `exit_code == 0` enforcement test passes (LLM cannot spoof test pass).
- [ ] `>= 5/6` seeded bugs auto-fixed within 3 retries; escalation fires on exhaustion.
- [ ] Episodic `(failure → verified-fix)` artifacts persisted cleanly for Phase 11.
- [ ] `AGENT_ARCHITECTURE.md`, `PROJECT_STATUS.md`, and `CHANGELOG.md` updated; phase branch merged into `main`.

---

## 7. Detailed Phase-by-Phase Execution Plan (Phases 9–15)

### Phase 9 — FastAPI Generation End-to-End & MVP Command Centre 🏁

#### Duration

- **Duration**: 1.5 weeks (cumulative weeks 12.0 → 13.5)
- **Branch**: `phase/phase-9-fastapi-generation-mvp`
- **Technologies introduced**: React Three Fiber, Three.js, Drei (selective hero only), `@axe-core/playwright`, `@next/bundle-analyzer` / Lighthouse CI

#### Objective

Harden FastAPI generation until it is **reliably verified** across the benchmark corpus, add a real generated-app execution stage plus project export, and complete the **MVP Command Centre**: Main Dashboard, the motion choreography pass, and the selective R3F orchestration hub with a static SVG fallback. Exit with a browser walkthrough that goes from prompt → live graph/logs → HITL approval → verified code/diff → export.

#### Why this phase matters

This is the first phase where the product can be shown end to end as a coherent application. Everything before it built the parts (API, database, sandbox, orchestration, agents, skills, HITL, QA/review); Phase 9 proves they combine into a dependable "generate verified FastAPI app" loop and gives that loop a command centre that is fast, accessible, and portfolio-ready. It is also the **baseline "MVP" milestone** of the project. Hardening generation here — rather than just adding more features — directly feeds the full-stack phase: a weak prompt/scaffold strategy would multiply failures once Next.js tasks are added in Phase 10. The MVP dashboard caps the phase so that reviewers see metrics from real runs, not mock numbers.

#### Prerequisites
- Phase 8 complete: execution-grounded QA agent, bounded correction loop (`max_qa_retries=3`), Reviewer agent, Proof-Backed Review Cards, seeded-bug fixtures, verification/review UIs.
- Phase 7 complete: Redis/ARQ worker, durable HITL gates, merge-approval gate, SSE over Redis.
- Phase 6 complete: `backend-fastapi` and `database-sql` skills, Repo Map, Engineer v1.
- Phase 5 complete: corpus v1 (5 canonical FastAPI prompts), record/replay cassettes, TaskPlan DAG.
- [design/ANIMATION_AND_3D_STRATEGY.md](design/ANIMATION_AND_3D_STRATEGY.md) and [design/UI_UX_GUIDELINES.md](design/UI_UX_GUIDELINES.md) reviewed before the hub and motion tasks start.
- Free-tier provider quotas checked in [research/FREE_LLM_PROVIDER_RESEARCH.md](research/FREE_LLM_PROVIDER_RESEARCH.md) (dated snapshot: verify before long benchmark runs).

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 16 h Backend/AI + 18 h Frontend/UI)*

**P9-D1-01 — Generation hardening: prompt/skill iterations + FastAPI scaffold template (I, 8 h)**
- **Task description**: Apply the prioritized fixes from P9-D2-01: iterate Engineer prompts/skills and add a canonical FastAPI project scaffold template (`pyproject.toml`, app package layout, `tests/` layout) that small models can fill in reliably.
- **Technical explanation**: Small 3B–Flash-class models are much better at *editing a known-good structure* than at inventing layout. The scaffold is a deterministic starting tree stored in the template/skill layer; the Engineer's task then becomes filling in endpoints and tests. Iterate one variable at a time against cassettes so you can attribute improvements. Keep prompt budgets within gateway limits (Groq fast prompts capped at 6K to stay under 8K TPM, per [LLM_GATEWAY_ARCHITECTURE.md](architecture/LLM_GATEWAY_ARCHITECTURE.md)).
- **Expected output**: Updated `backend-fastapi` skill/prompt templates, a reusable FastAPI scaffold template, and a before/after pass-rate table on the 5 prompts.
- **Estimated hours**: 8 h
- **Dependencies**: P9-D2-01; Phase 6 skills/Repo Map; P5-D2-04 record/replay provider.

**P9-D1-02 — Backend acceptance run: ≥ 4/5 corpus apps on cloud, ≥ 1 prompt in `LOCAL_ONLY`, record demo cassettes (T, 5 h)**
- **Task description**: Execute the backend acceptance benchmark: at least 4 of 5 corpus prompts must pass verified generation on the cloud free tier, and at least one small prompt must pass in `LOCAL_ONLY` with `qwen2.5-coder:3b`; record cassettes for the passing demo runs used by CI.
- **Technical explanation**: This is the gate for Phase 9's exit. Run prompts paced to respect free-tier limits (Gemini ~5–15 RPM, Groq 30 RPM / 8K TPM as of the dated snapshot). Failed prompts should be triaged into the P9-D2-01 categories and recorded as evidence, not hidden. Cassettes captured here are the raw material for Dev 2's CI E2E in P9-D1-05 so CI stays quota-free.
- **Expected output**: Acceptance-run report with per-prompt pass/fail, retries, tokens, latency, provider, and `LOCAL_ONLY` result; demo cassettes committed for CI and the MVP demo.
- **Estimated hours**: 5 h
- **Dependencies**: P9-D1-01, P9-D2-03; P5-D2-04 replay provider.

**P9-D1-03 — Selective R3F Orchestration Hub with static SVG fallback (I, 8 h)**
- **Task description**: Build the selective 3D organizational hub on the dashboard: dynamically imported R3F scene (`ssr: false`), `dpr={[1,1.5]}`, `InstancedMesh` nodes, visibility pause, SSE-driven glow for active runs, and an automatic static SVG fallback for reduced motion or Low-Power Mode.
- **Technical explanation**: The hub is a decorative-but-informative "hero" of the command centre, not the main graph view (that stays `@xyflow/react`). Dynamically import so Three.js stays out of the initial JS chunk. Each node represents a project/run lane; activity comes from the existing run-event store, and glow/intensity communicate state (idle, running, waiting for human, failed). `frameloop="demand"` plus invalidation on state change keeps GPU use low. Respect `prefers-reduced-motion`, a Low-Power toggle, and a capability check: if measured FPS drops below threshold or WebGL is unavailable, render the SVG fallback automatically.
- **Expected output**: Lazily loaded hub component, SVG fallback component, shared activity hook, Low-Power/reduced-motion integration, and a short demo showing a live run glowing inside the hub.
- **Estimated hours**: 8 h
- **Dependencies**: P9-D2-02; P4-D2-05 (run store); [ANIMATION_AND_3D_STRATEGY.md](design/ANIMATION_AND_3D_STRATEGY.md).

**P9-D1-04 — Motion choreography pass per strategy doc (I, 4 h)**
- **Task description**: Apply the motion pass across the shell, panels, cards, and transitions: duration caps, `AnimatePresence`, shared `layoutId` transitions, and consistent easing tokens.
- **Technical explanation**: Motion communicates state change (panel opening, run status changing, toast appearing) and must be brief and interruptible; it must never block input or delay data. Export timing/easing tokens matching the design system so future phases reuse them instead of ad-hoc values. Verify every animation is neutralized under `MotionConfig reducedMotion="user"`.
- **Expected output**: Documented motion tokens, choreographed transitions on core surfaces, and a Vitest/visual check that reduced motion disables animations.
- **Estimated hours**: 4 h
- **Dependencies**: P1-D1-05, P1-D1-06 (design system + shell); [ANIMATION_AND_3D_STRATEGY.md](design/ANIMATION_AND_3D_STRATEGY.md).

**P9-D1-05 — MVP E2E Playwright walkthrough on cassettes in CI + axe checks (T, 6 h)**
- **Task description**: Write the full MVP Playwright path (prompt → graph/logs → spec approval → QA → review → export) running on recorded cassettes in CI, with `@axe-core/playwright` checks at key screens.
- **Technical explanation**: This is the phase's primary acceptance test and the reason cassettes matter: the test must be deterministic and quota-free. Seed the DB/workspace per test, start the API + worker in cassette mode, and walk the browser through the gates by approving at the spec and merge cards. Assert on user-visible proof (verification report shows passing tests, review card appears, export downloads a zip). Axe checks catch serious accessibility regressions early; fix issues rather than suppressing rules.
- **Expected output**: `frontend/e2e/mvp.spec.ts` (plus helpers), CI job green on cassettes, axe scan report with zero serious violations on the walked screens.
- **Estimated hours**: 6 h
- **Dependencies**: P9-D1-02 (cassettes); P9-D2-04 (export API); Phase 7/8 UIs.

**P9-D1-06 — Review Dev 2 PRs; MVP release notes (D, 2 h)**
- **Task description**: Review Dev 2's Track B full-stack PRs (smoke/export/metrics APIs, Main Dashboard, perf budgets) for contract accuracy and data correctness, and draft the MVP release notes for the `v0.9.0-mvp` tag.
- **Technical explanation**: The release notes are the first public-facing description of the product: what works (verified FastAPI generation, HITL, review cards, export, dashboard, 3D hub with fallback), what is explicitly out of scope (full-stack, RAG, MCP), known limitations, and setup steps pointing to the docs. Keep entries tied to the acceptance evidence from P9-D1-02.
- **Expected output**: Reviewed PRs approved in GitHub; `docs/`-linked release notes draft with verified facts and the demo script skeleton.
- **Estimated hours**: 2 h
- **Dependencies**: P9-D2-06, P9-D1-03, P9-D1-04, P9-D1-05, P9-D2-07 (Dev 2 PRs).

**P9-D1-07 — ⇄ MVP integration bug triage + cassettes for CI E2E (X, 1 h)**
- **Task description**: Pair with Dev 2 on integration bugs found by the MVP E2E suite, and supply any missing recorded cassettes the CI walkthrough needs.
- **Technical explanation**: Integration failures at this point are usually contract mismatches (missed event type, wrong artifact shape, a gate payload field) or cassette drift after a prompt change. Keep a short shared triage list; fix backend-side issues in small `fix/` PRs into the phase branch.
- **Expected output**: Closed triage list, updated cassettes, green MVP E2E in CI.
- **Estimated hours**: 1 h
- **Dependencies**: P9-D1-05 (MVP E2E on cassettes).

**Developer 1 individual subtotal: 34 h** (8 + 5 + 8 + 4 + 6 + 2 + 1; 16 h BE + 18 h FE)
**Developer 1 total: 40 h** (34 individual + 6 shared)

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 18 h Backend/AI + 17 h Frontend/UI)*

**P9-D2-01 — Failure analysis across the 5 corpus prompts (R, 4 h)**
- **Task description**: Run all 5 corpus prompts on the cloud free tier and in `LOCAL_ONLY`, read the QA reports and review cards, and rank the failure modes that block verified generation.
- **Technical explanation**: This is a timeboxed diagnosis, not a fix. Look at where runs actually fail: structured-output parse errors, wrong file layout, missing tests, repeated edit failures, or tests that pass but are meaningless. Group failures into fixable classes (prompt, skill, scaffold, harness) and pick the 2–3 with the highest payoff for P9-D1-01. Running both cloud and `qwen2.5-coder:3b` shows which failures are model-specific and which are caused by our own scaffolding.
- **Expected output**: Failure-analysis note (Markdown) committed with a prioritized fix list, linked from the phase PR and summarized at the next stand-up.
- **Estimated hours**: 4 h
- **Dependencies**: Phase 8 complete (QA loop + Reviewer agent); Phase 5 corpus v1; P5-D2-04 cassettes for offline inspection.

**P9-D2-02 — Research R3F on Intel iGPU, FPS/memory budget; ADR-012 (R, 3 h)**
- **Task description**: Spike React Three Fiber on the target 16 GB / Intel iGPU laptop to choose safe rendering parameters (DPR clamp, `frameloop="demand"`, instancing, visibility pause) and record the decisions in ADR-012.
- **Technical explanation**: The hub is the only place 3D is allowed ([ANIMATION_AND_3D_STRATEGY.md](design/ANIMATION_AND_3D_STRATEGY.md)). On integrated graphics, fill-rate and draw calls dominate; instancing many nodes and clamping `dpr={[1,1.5]}` keeps frame cost low. Demand rendering means the loop draws only on state changes rather than at 60 FPS continuously. Pause rendering when the tab is hidden or the hub is scrolled offscreen. Measure with a synthetic graph of ~100–200 nodes and record the observed FPS and heap as the acceptance baseline.
- **Expected output**: ADR-012 with measured budget (target ≥ 30 FPS), the chosen R3F settings, and the fallback trigger conditions.
- **Estimated hours**: 3 h
- **Dependencies**: Phase 8 complete; [design/ANIMATION_AND_3D_STRATEGY.md](design/ANIMATION_AND_3D_STRATEGY.md).

**P9-D2-03 — Generated-app execution stage: import app + TestClient HTTP smoke per endpoint (I, 6 h)**
- **Task description**: Add a post-generation verification stage that imports the generated FastAPI app inside the sandbox and calls a `TestClient` HTTP smoke for each endpoint declared in the project spec.
- **Technical explanation**: `pytest` exit code 0 is necessary but not sufficient — a generated app can have a broken import or a 500 on a route that no test exercised. This stage boots the app factory in-process (inside the same hardened, network-less sandbox), checks `/openapi.json` or route table, and issues one basic request per spec endpoint, recording status codes. It turns "tests passed" into "the app actually answers its promised API". Output goes into a typed `VerificationReport` (new execution section) so the UI and review cards can show it.
- **Expected output**: Sandbox execution module for app-import + per-endpoint HTTP smoke, structured results appended to `VerificationReport`, integration into the QA node, and tests covering a passing app, a broken-import app, and a failing-route app.
- **Estimated hours**: 6 h
- **Dependencies**: P8-D1-02 (QA agent + JUnit parsing); Phase 3 `SandboxRunner`; P5 `ProjectSpec` endpoint list.

**P9-D2-04 — Project export (zip, git bundle) + merge-approval gate into workspace `main` (I, 4 h)**
- **Task description**: Implement export endpoints that package a verified workspace as a zip archive and a git bundle, and complete the merge-approval gate that merges the approved task branch into the workspace `main`.
- **Technical explanation**: Export is how the user gets value out. A zip is simple and portable; a git bundle preserves commit history so the user can clone it. The merge step reuses the Phase 7 `interrupt()`/`Command(resume=...)` gate: the run pauses, the human sees the Proof-Backed Review Card and diff, and only an explicit approval merges into the workspace `main` and produces a merge commit. Ensure exports exclude secrets, `.env`, and sandbox artifacts. Path safety comes from the Phase 3 jail.
- **Expected output**: `POST /projects/{id}/export` (zip/bundle) and export metadata, merge-approval gate wired end to end, and backend tests for export contents, secret exclusion, and idempotent merge approval.
- **Estimated hours**: 4 h
- **Dependencies**: P7-D2-02 (HITL gates); P8-D2-02 (ReviewCard); Phase 3 Git tools.

**P9-D2-05 — Dashboard metrics API (I, 4 h)**
- **Task description**: Add a read API that aggregates the numbers the Main Dashboard needs: active/recent runs, pass rate, tokens per provider, latency per provider, and recent projects.
- **Technical explanation**: The metrics come from existing durable data (`runs`, `llm_call_logs`, `approval_gates`, `projects`) — no new tables are needed. Write deliberate aggregation queries (SQL `GROUP BY` / windowing or small service methods) rather than loading whole tables into Python. Define the response schema at P9-S-01 so Dev 2 can generate types and build the KPI cards and Recharts against it immediately. Keep the response cheap and cacheable; the dashboard polls or refetches via TanStack Query.
- **Expected output**: `GET /api/v1/dashboard/summary` (with period filter) and supporting queries, OpenAPI schemas, and API tests with seeded data.
- **Estimated hours**: 4 h
- **Dependencies**: P9-S-01 (contract freeze); P2-D1-02 (schema for `runs`, `llm_call_logs`); P2-D1-04 (usage sink).

**P9-D2-06 — Main Dashboard: active runs, recent projects, KPI cards, Recharts (I, 7 h)**
- **Task description**: Build the Main Dashboard screen with active runs, recent projects, KPI cards, and charts for tokens/day, pass rate, and latency by provider using P9-D2-05's API.
- **Technical explanation**: Build against the P9-S-01 schema; while the backend endpoint is in progress, MSW handlers return realistic fixtures. Use TanStack Query for fetching (dashboard data is history/polling, not high-rate SSE). Compose existing design-system primitives and Recharts for the charts; keep colors/typography on the OKLCH tokens from [DESIGN_SYSTEM.md](design/DESIGN_SYSTEM.md). Include loading, empty (new user), and error states; charts must have accessible labels/tables as fallback.
- **Expected output**: `app/(dashboard)/page.tsx` Main Dashboard with KPI cards, charts, active-run list with links to run detail, recent-projects list; MSW fixtures; Vitest render tests.
- **Estimated hours**: 7 h
- **Dependencies**: P9-D2-05 (metrics API schema/data); P1-D1-06 (app shell).

**P9-D2-07 — Performance budgets: bundle analysis, Lighthouse, 3D chunk excluded from initial JS (T, 3 h)**
- **Task description**: Add `@next/bundle-analyzer` and Lighthouse CI checks, and verify that the Three.js/R3F chunk is not part of the initial JS payload.
- **Technical explanation**: Performance is a stated product constraint on a 16 GB laptop. Configure budgets/thresholds (initial JS size, LCP, CLS) and a CI check that fails when the initial bundle grows beyond budget. Verify the hub's dynamic import actually code-splits (inspect the build output; a stray static import to `three` or Drei defeats it). Record baseline metrics in the PR so later phases have a reference.
- **Expected output**: `analyze` script, Lighthouse CI config + job, initial-JS budget documented, and evidence that no `three` module appears in the initial chunks.
- **Estimated hours**: 3 h
- **Dependencies**: P9-D1-03.

**P9-D2-08 — Review Dev 1 PRs; MVP user guide with screenshots (D, 2 h)**
- **Task description**: Review Dev 1's backend PRs from the product side (API behavior matches what the UI expects, export works from a user's perspective) and write the MVP user guide with screenshots.
- **Technical explanation**: The user guide is a short, task-oriented walkthrough: set up, create a project, pick a prompt, watch the run, approve the spec, inspect verification and review proof, export the app, and where the limits are. Screenshots come from the cassette demo run so no API keys are shown. Link to [reference/ENVIRONMENT_SETUP.md](reference/ENVIRONMENT_SETUP.md) instead of duplicating setup.
- **Expected output**: Approved backend PRs; MVP user guide (Markdown with screenshots/GIFs where useful) linked from README placeholder and release notes.
- **Estimated hours**: 2 h
- **Dependencies**: P9-D1-01, P9-D2-03, P9-D2-04, P9-D2-05, P9-D1-02 (Dev 1 backend PRs).

**P9-D2-09 — ⇄ Export/download UI + merge-approval polish (X, 2 h)**
- **Task description**: Wire the export button and download flow (zip/bundle choice, progress, success/error toasts) and polish the merge-approval card so the diff and post-merge state are understandable.
- **Technical explanation**: Exports can be large; stream or use a short-lived download URL rather than holding bytes in React state. Make the merge card show what will be merged (commits, files, test evidence) and confirm afterwards that the run pipeline reflects the merge result. Handle 401/409/413 errors from the API with human-readable messages.
- **Expected output**: Export controls on the project/run view, polished merge-approval card, MSW fixtures, and a Vitest/Playwright check for the download trigger.
- **Estimated hours**: 2 h
- **Dependencies**: P9-D2-04.

**Developer 2 individual subtotal: 35 h** (4 + 3 + 6 + 4 + 4 + 7 + 3 + 2 + 2; 18 h BE + 17 h FE)
**Developer 2 total: 41 h** (35 individual + 6 shared)

#### Shared tasks

- **P9-S-01 — Kickoff & contract freeze (2 h each)**: Freeze the dashboard metrics response schema, the export endpoints (request/response, content types), the generated-app verification additions to `VerificationReport`, and any `RunEvent` additions. Record contract changes in the contract file / ADR and regenerate TS types. Both developers must approve before implementation starts.
- **P9-S-02 — Integration checkpoint (2 h each)**: Run the real frontend against the real backend. Verify dashboard numbers come from real runs, export downloads a real zip, and merge approval shows real evidence. Fix contract drift immediately.
- **P9-S-03 — MVP demo, retro, and docs (2 h each)**: Demo the full walkthrough on cassettes + one live run; update `DEVELOPMENT_JOURNEY.md` status, `PROJECT_STATUS.md`, `CHANGELOG.md`, and est-vs-actual hours; tag `v0.9.0-mvp`; retro and rebalance decision for Phase 10.
- **Shared subtotal: 6 h per developer.**

#### Parallel work

- **Developer 1 (Track A — Generation & 3D/E2E Slice)** hardens FastAPI generation (prompt/skill iterations + scaffold template) and runs the backend acceptance benchmark + demo cassettes, paired with the selective R3F Orchestration Hub + SVG fallback, Motion choreography pass, and MVP E2E Playwright + axe suite.
- **Developer 2 (Track B — Dashboard, Smoke & Export Vertical Slice)** leads the 5-prompt failure analysis, generated-app `TestClient` HTTP smoke stage, project export/merge-approval gate, and Dashboard metrics API on the backend, paired with ADR-012 (R3F iGPU budget), Main Dashboard KPI/Recharts screen, performance budgets/Lighthouse CI, and export/merge UI polish.

#### Integration checkpoints

- **IC-1 (Day 4, P9-S-02 prep)**: Main Dashboard metrics come from **real runs** in Postgres (no MSW), and the contract between `/dashboard/summary` and the UI is verified by a contract test or typed client compile.
- **IC-2 (Day 6–7, P9-S-02)**: The full MVP browser walkthrough (prompt → graph/logs → spec approval → QA → review → export) passes in CI on recorded cassettes; the merge-approval gate visibly merges and exports real artifacts.
- **Demo gate (S-03)**: One live cloud run of a corpus prompt demonstrates the same path with proof-backed verification output.

#### Weekly / Day-by-Day Schedule

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Milestone / checkpoint |
| :--- | :--- | :--- | :--- |
| Day 1 | P9-S-01 kickoff | start P9-D2-01 failure analysis; P9-S-01 kickoff; start P9-D2-02 R3F/iGPU research + ADR-012 | Contract frozen; ADR-012 drafted |
| Day 2 | start P9-D1-01 scaffold/prompt iterations | Finish P9-D2-01; Finish P9-D2-02; start P9-D2-06 dashboard against MSW | Prioritized failure list shared |
| Day 3 | Continue P9-D1-01; start P9-D1-03 hub (lazy chunk) | begin P9-D2-03 generated-app execution stage; Continue P9-D2-06 | Scaffold template merged |
| Day 4 | continue P9-D1-03 | Finish P9-D2-03; start P9-D2-04 export/merge gate; Finish P9-D2-06 | IC-1 target: dashboard wired to real metrics API; app-import smoke passing in sandbox |
| Day 5 | Finish P9-D1-03 + SVG fallback; P9-D1-04 motion pass | P9-D2-05 metrics API; P9-D2-04 completion | Real metrics flowing; hub renders on iGPU |
| Day 6 | P9-D1-02 acceptance run (cloud + LOCAL_ONLY); record cassettes; P9-D1-05 MVP E2E on cassettes | P9-D2-07 perf budgets | ≥ 4/5 cloud; cassettes committed; E2E green |
| Day 7 | P9-D1-02 wrap; P9-D1-07 bug triage; P9-D1-06 reviews/release notes | P9-D2-09 export UI + merge polish; P9-D2-08 reviews/user guide | IC-2: full browser walkthrough green |
| Day 8 | P9-S-02 integration fixes; P9-S-03 MVP demo, retro, docs; tag `v0.9.0-mvp` | P9-S-02 fixes; P9-S-03 demo, retro, docs | MVP sign-off; Phase 10 kickoff prep |


#### Deliverables

- **Backend**: hardened FastAPI generation (updated skills/prompts + scaffold template), generated-app execution stage (import + per-endpoint HTTP smoke), export endpoints (zip + git bundle), merge-approval gate into workspace `main`, dashboard metrics API, backend acceptance report, demo cassettes.
- **Frontend**: Main Dashboard (KPI cards + Recharts), selective R3F Orchestration Hub with automatic SVG fallback, motion choreography pass, export/download UI, merge-approval polish, performance-budget CI checks (`@next/bundle-analyzer`, Lighthouse), MVP E2E Playwright suite on cassettes + axe checks, MVP user guide.
- **Docs / architecture**: ADR-012 (R3F/iGPU budget), MVP release notes, `DEVELOPMENT_JOURNEY.md` status, `PROJECT_STATUS.md`, `CHANGELOG.md`, demo script, links to [design/ANIMATION_AND_3D_STRATEGY.md](design/ANIMATION_AND_3D_STRATEGY.md) and [design/UI_UX_GUIDELINES.md](design/UI_UX_GUIDELINES.md).
- **Release artifact**: `v0.9.0-mvp` tag.

#### Acceptance criteria

1. A full browser walkthrough works from prompt → live graph/logs → HITL approval → verified code and diff → export.
2. **≥ 4/5** corpus FastAPI apps pass verified generation on the cloud free tier.
3. **≥ 1** small corpus prompt passes verified generation in `LOCAL_ONLY` with `qwen2.5-coder:3b`.
4. Generated-app execution stage reports per-endpoint HTTP smoke results inside the sandbox with `--network=none`.
5. Export produces a valid zip and git bundle that exclude `.env`/secrets and sandbox artifacts; merge approval is idempotent and merges only after explicit human approval.
6. The R3F hub holds **≥ 30 FPS** on Intel iGPU with the agreed node count, or automatically falls back to the SVG version.
7. The initial JS bundle excludes Three.js/R3F (verified in build output and CI budget check).
8. Zero **serious** axe violations on the screens walked by the MVP E2E; reduced-motion disables hub animation and shows the static fallback.
9. All phase tests are green on cassettes in CI (no live LLM quota required); `ruff`, `pytest`, `tsc`, `vitest`, Playwright, and contract checks pass.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters scaffold-first LLM generation hardening for small models, cassette-backed acceptance benchmarking, responsible iGPU-safe selective 3D (R3F lazy chunks, DPR clamp, SVG fallback), Motion choreography, and automated `@axe-core/playwright` gates.
- **Developer 2 (Full-Stack Track B)**: Masters systematic LLM failure taxonomy, sandboxed FastAPI `TestClient` HTTP smoke verification, secret-free archive/git-bundle export, approval-gated merges, data-driven Recharts dashboards, and Lighthouse/bundle-budget CI enforcement.

#### Risks and blockers

| Risk | Likelihood / Impact | Mitigation |
| :--- | :--- | :--- |
| Free-tier quota exhausted during corpus analysis/runs | Medium / High | Run acceptance on cassettes first; pace live runs; rely on `LOCAL_ONLY` for iteration; respect Gemini/Groq limits from [FREE_LLM_PROVIDER_RESEARCH.md](research/FREE_LLM_PROVIDER_RESEARCH.md) |
| Hardening does not reach 4/5 corpus pass rate | Medium / High | Scaffold template + skill fixes prioritized by P9-D2-01; report the concrete failing class; do not cut the MVP E2E walkthrough |
| 3D hub below 30 FPS or bloats initial bundle | Medium / Medium | Automatic SVG fallback; `dpr={[1,1.5]}`, `frameloop="demand"`, InstancedMesh, visibility pause; de-scope order says the 3D hub may be cut (SVG becomes primary), never the MVP E2E walkthrough |
| Merge/export leaks secrets into archives | Low / High | Explicit allowlist of included paths; exclude `.env`, keys, caches, sandbox temp dirs; export test asserts absence of secret patterns |
| Accessibility violations found late | Medium / Medium | `@axe-core/playwright` added in the E2E suite from the start of the UI work; fix at component level, no rule suppression |
| Scope creep ("one more dashboard widget") | Medium / Medium | Freeze contract at P9-S-01; after Day 5 only fixes and stabilization |

#### GitHub workflow

- **Phase branch**: `phase/phase-9-fastapi-generation-mvp` cut from `main` at kickoff.
- **Feature branches** (cut from the phase branch, PR back into it):
  - Dev 1 (Track A): `feature/backend-generation-hardening` (P9-D2-01, P9-D1-01), `test/mvp-acceptance-cassettes` (P9-D1-02), `feature/r3f-orchestration-hub` (P9-D1-03), `feature/motion-choreography` (P9-D1-04), `test/mvp-e2e-axe` (P9-D1-05).
  - Dev 2 (Track B): `feature/generated-app-smoke` (P9-D2-03), `feature/project-export-merge-gate` (P9-D2-04), `feature/dashboard-metrics-api` (P9-D2-05), `feature/mvp-dashboard` (P9-D2-02, P9-D2-06), `chore/perf-budgets` (P9-D2-07), `feature/export-ui-merge-polish` (P9-D2-09).
  - Docs: `docs/mvp-user-guide`, `docs/mvp-release-notes`.
- **PR rules**: each PR labelled `est:Nh` and `act:Nh`, target < 400 changed lines (exclude lockfiles/generated `openapi.json`), 1 approval from the partner ([reference/GIT_WORKFLOW.md](reference/GIT_WORKFLOW.md)). Squash-merge feature branches into the phase branch; delete merged feature branches.
- **Merge sequence**: feature PRs → phase branch continuously → P9-S-02 integration fixes → S-03 demo sign-off → PR `phase/phase-9-fastapi-generation-mvp` → `main` with a **merge commit**; tag `v0.9.0-mvp`; update `CHANGELOG.md` and `PROJECT_STATUS.md` in the same release PR. Phase 10 branch is cut from the merged `main`.
- **Contract change discipline**: any post-freeze change to `DashboardSummary`, export response, or `VerificationReport` requires a note in the phase branch PR and both developers' review.

#### Phase completion checklist

- [ ] P9-S-01 contract freeze recorded (dashboard summary, export endpoints, verification additions) and TS client regenerated.
- [ ] Failure analysis note committed with prioritized fixes, and prompt/skill/scaffold changes merged with before/after metrics.
- [ ] Generated-app execution stage (import + per-endpoint TestClient smoke) runs inside the hardened sandbox and is covered by tests.
- [ ] Export endpoints (zip + git bundle) and merge-approval gate are implemented, secret-free, and tested.
- [ ] Dashboard metrics API returns real values from `runs` and `llm_call_logs`; dashboard screen renders them with loading/empty/error states.
- [ ] R3F hub is lazily loaded, SVG fallback works under reduced motion / Low-Power / no WebGL, and ≥ 30 FPS or fallback was demonstrated.
- [ ] Initial JS excludes Three.js (bundle analyzer evidence + CI check).
- [ ] MVP E2E Playwright walkthrough is green in CI on cassettes; axe scan shows zero serious violations.
- [ ] Backend acceptance evidence recorded: ≥ 4/5 corpus prompts on cloud, ≥ 1 prompt passes in `LOCAL_ONLY`.
- [ ] Demo cassettes committed for CI and the MVP demo.
- [ ] Partner PRs reviewed and approved; est-vs-actual hours recorded.
- [ ] MVP user guide and release notes merged; `DEVELOPMENT_JOURNEY.md`, `PROJECT_STATUS.md`, `CHANGELOG.md` updated.
- [ ] Phase branch merged into `main` and `v0.9.0-mvp` tag created.
- [ ] Retro completed; no open blockers carried into Phase 10 (or explicitly logged).

---

### Phase 10 — Full-Stack Generation (FastAPI + Next.js) & Parallel Worktrees

#### Duration

- **Duration**: 2 weeks (cumulative weeks 13.5 → 15.5)
- **Branch**: `phase/phase-10-fullstack-parallel-worktrees`
- **Technologies introduced**: Git worktrees, LangGraph `Send()`, `ai-factory-sandbox:node22` image, `frontend-nextjs` skill, tree-sitter TypeScript grammar

#### Objective

Move from single-stack verified FastAPI apps to **full-stack FastAPI + Next.js** generation verified by both `pytest` and `tsc --noEmit`, and run independent tasks in **parallel isolated Git worktrees** via LangGraph `Send()` with a deterministic fan-in merge and post-merge integration verification.

#### Why this phase matters

Full-stack is the headline capability of the product, and parallelism is what keeps long agent runs practical. The two belong together: once a spec contains backend and frontend tasks with disjoint `owned_files`, the only safe way to run them concurrently is one Git worktree per task plus a merge/verification gate. Doing them separately would either create parallel FastAPI tasks nobody asked for, or a full-stack flow that runs sequentially and hides concurrency bugs. The phase is **2 weeks** because three tightly coupled subsystems must land together: worktree isolation + `Send` fan-out, merge & integration verification, and the Node toolchain (`ai-factory-sandbox:node22` + `frontend-nextjs` skill). None of the three is useful alone. Hardware care matters here: parallel Node and Python sandboxes can consume RAM quickly, so `max_parallel=2` on cloud aliases, forced to **1 in `LOCAL_ONLY`**, with peak RAM kept under ~13 GB.

#### Prerequisites
- Phase 9 complete: `v0.9.0-mvp`, hardened FastAPI generation, generated-app execution stage, export, merge gate, dashboard.
- Phase 8 complete: QA loop and Reviewer agent (the merge step reuses verification).
- Phase 7 complete: Redis/ARQ worker and HITL gates (conflict → escalation gate).
- Phase 6 complete: `SKILL.md` loader and `tree-sitter` Python extraction (TS grammar is wired here).
- Phase 3 complete: hardened sandbox runner, Docker security flags, security regression tests.
- Phase 5 complete: `TaskPlan` with `owned_files` and dependencies, `Send`-ready TaskPlan DAG.
- [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) and [FRONTEND_ARCHITECTURE.md](architecture/FRONTEND_ARCHITECTURE.md) reviewed for the Node image and parallel lanes.

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 24 h Backend/AI + 22 h Frontend/UI)*

**P10-D1-01 — Research common small/free-model errors in App Router code; define guardrails (R, 4 h)**
- **Task description**: Collect the typical mistakes small/free models make in Next.js App Router code (server vs client component boundaries, `"use client"` placement, imports from server-only modules, async params, Tailwind setup), and define guardrails/template rules to prevent them.
- **Technical explanation**: Full-stack generation fails most often on framework boundaries, not on clever logic. Run a few prompts manually (or review known traces) to classify errors such as: using hooks in a server component, importing server code into a client component, wrong metadata/server actions usage, or missing typed client. Turn each class into either a rule in the `frontend-nextjs` skill, a template default, or a QA check, so the fix is systematic.
- **Expected output**: Error taxonomy note with guardrail list mapped to skill/template/test changes; shared with Dev 1 before P10-D1-05.
- **Estimated hours**: 4 h
- **Dependencies**: Phase 9 complete; [FRONTEND_ARCHITECTURE.md](architecture/FRONTEND_ARCHITECTURE.md); [research/TECHNOLOGY_COMPARISON.md](research/TECHNOLOGY_COMPARISON.md).

**P10-D1-02 — `Send()` fan-out for independent DAG tasks (`max_parallel=2`, 1 in `LOCAL_ONLY`), fan-in reducer, per-task event tagging (I, 7 h)**
- **Task description**: Replace the sequential task execution with `Send()` fan-out for independent tasks from the TaskPlan DAG, bounded by a semaphore (`max_parallel=2` cloud; 1 in `LOCAL_ONLY`), with a fan-in reducer and per-task tagged events.
- **Technical explanation**: The orchestrator computes the ready set from dependencies and schedules independent tasks in parallel. Use LangGraph `Send()` for branches and a reducer to collect per-task results deterministically. Enforce concurrency with an asyncio semaphore (and the existing local gateway semaphore = 1 for Ollama). Every `RunEvent` must carry `task_id` and branch/task context so the UI can render lanes and logs unambiguously; the SSE contract needs this tagged shape frozen at P10-S-01. On failure of any branch, do not merge that task's worktree; route to QA/escalation as before.
- **Expected output**: Parallel task dispatcher in the orchestrator, semaphore-bounded execution, deterministic fan-in results, per-task `RunEvent` tagging, and unit tests for scheduling/bounds/failure handling.
- **Estimated hours**: 7 h
- **Dependencies**: P10-D2-02; P5-D2-03 topological dispatcher; P4-D1-03 StateGraph.

**P10-D1-03 — Spec/Planner full-stack extensions: frontend tasks, backend OpenAPI hand-off into frontend context, TS repo map (I, 6 h)**
- **Task description**: Extend the Spec & Architecture and Task Planning agents to plan full-stack projects: emit frontend tasks with explicit dependencies on the backend contract, hand the backend's OpenAPI schema into the frontend task context, and enable the TypeScript grammar in the Repo Map.
- **Technical explanation**: The TaskPlan must express that frontend client code depends on the backend API contract. Planned sequence: backend API task(s) own the contract (`openapi.json` or typed route definitions), then a contract hand-off artifact is attached to frontend task context, and `owned_files` are disjoint between backend and frontend. Enable `tree-sitter-typescript` in the tag extractor (the extraction interface was built in P6-D1-02) and include `.ts`/`.tsx` files in the ranked Repo Map with the same ≤ 2,000-token cap. Update the validator so dependency cycles and file-overlap across stacks are caught before execution.
- **Expected output**: Updated prompt templates + `ProjectSpec`/`TaskPlan` full-stack schema additions, TS tag extraction enabled in Repo Map, backend→frontend OpenAPI hand-off artifact, validator tests for full-stack plans, and updated planner cassettes.
- **Estimated hours**: 6 h
- **Dependencies**: P10-D1-02; Phase 5 Planner/validator; Phase 6 Repo Map tags.

**P10-D1-04 — Tests: worktree isolation, collision rejection, merge-conflict path, cassette E2E on a full-stack corpus prompt (T, 7 h)**
- **Task description**: Write the phase's test suite: worktree isolation (parallel tasks cannot see each other's uncommitted changes through owned paths), write-time collision rejection, merge-conflict escalation path, and a cassette-backed full-stack E2E run on one corpus prompt.
- **Technical explanation**: Isolation means each task's file tools resolve inside its own worktree, and ownership violations fail. The collision test simulates two tasks touching the same file and expects a validation/ownership rejection before writes. The conflict test forces a merge conflict and asserts the gate pauses with the right payload rather than silently resolving. The cassette E2E should assert the end state: merged tree, `pytest` green, `tsc --noEmit` green, and the verification report includes both stacks.
- **Expected output**: Test modules for worktree/ownership/merge-conflict, a full-stack cassette E2E test in CI, and a short test report documenting what is covered vs manual.
- **Estimated hours**: 7 h
- **Dependencies**: P10-D2-03, P10-D2-04, P10-D1-03; P8/D2 fixtures.

**P10-D1-05 — `frontend-nextjs` `SKILL.md` + golden Next.js template (I, 7 h)**
- **Task description**: Author the `frontend-nextjs` skill with a golden Next.js template (App Router, TS strict, Tailwind, typed client generated from the backend OpenAPI) including examples and anti-patterns.
- **Technical explanation**: Like `backend-fastapi`, the skill is loaded progressively: a short frontmatter summary, then details as needed. The template is a known-good skeleton with `package.json`, `tsconfig.json` (strict), App Router layout/page, Tailwind config matching the design approach, a small typed API client wired to an incoming `openapi.json`, and a `vitest` test example. The generated frontend task replaces placeholder content rather than inventing structure. Keep the template's token footprint modest so skills + repo map stay in budget.
- **Expected output**: `skills/frontend-nextjs/SKILL.md` (passes the P6 lint), golden template directory referenced by the skill, and a short usage example showing a spec → frontend task mapping.
- **Estimated hours**: 7 h
- **Dependencies**: P10-D1-01; P6 `SKILL.md` loader and lint; Phase 9 export/OpenAPI.

**P10-D1-06 — Parallel lanes visualization: ELK subflows for `Send` fan-out, per-worktree progress, fan-in merge node (I, 7 h)**
- **Task description**: Extend the workflow graph to show parallel lanes from `Send` fan-out: ELK subflows grouping concurrently running tasks, per-worktree progress/status, and a fan-in merge node.
- **Technical explanation**: The existing `@xyflow/react` + ELK layout (Phase 4/5) handles a DAG; parallel tasks need visual lanes/subflows so the user can see two worktrees running side by side and when they converge. Consume the per-task tagged `RunEvent` shape frozen at P10-S-01. Keep layout incremental/stable so nodes do not jump during updates; use the store for high-frequency status and `task_id` grouping. Reuse the existing node component styling and status colors from [DESIGN_SYSTEM.md](design/DESIGN_SYSTEM.md).
- **Expected output**: Lane-aware layout hook + subflow grouping, per-task status/progress badges (including branch name), fan-in merge node, MSW fixtures for parallel events, and Vitest tests for grouping.
- **Estimated hours**: 7 h
- **Dependencies**: P10-S-01; P4-D1-05 (graph), P5-D2-05 (task DAG view).

**P10-D1-07 — Full-stack app preview: backend/frontend split tree; contract view linking OpenAPI → generated client (I, 4 h)**
- **Task description**: Build the full-stack preview view: split project tree (backend/ frontend/), per-file open in the viewer, and a contract view linking the backend OpenAPI document to the generated TypeScript client.
- **Technical explanation**: The user needs to see how the two halves connect. The contract view renders the backend OpenAPI operations and the generated client functions/types that consume them (from the hand-off artifact of P10-D1-03), highlighting mismatches if any. Keep file-tree rendering virtualized (the explorer/tree component already exists) and read-only in the preview; editing remains an agent task.
- **Expected output**: Preview tab with split backend/frontend tree and contract view component, backed by typed endpoints/artifacts; Vitest tests for rendering a sample full-stack workspace.
- **Estimated hours**: 4 h
- **Dependencies**: P10-D1-03; P3-D1-05 (file explorer).

**P10-D1-08 — Security review of Dev 2's Track B PRs (worktrees, merge, Node image); architecture doc update (D, 2 h)**
- **Task description**: Perform the security review of the Node sandbox image and the `frontend-nextjs` skill PRs (offline store, no network need, no secrets in build layers, licence-safe pinned deps), and update the architecture docs as built.
- **Technical explanation**: Review the Dockerfile for base image pinning, non-root user, no package-manager network calls at test time, no secret files copied into the image, and a minimal installed toolchain. Check the Next.js template does not embed keys or telemetry that phones home during offline tests. Update [SYSTEM_ARCHITECTURE.md](architecture/SYSTEM_ARCHITECTURE.md)/execution notes for multi-image sandbox and worktree flow.
- **Expected output**: Written security review approval (or required fixes) on the Node image/skill PRs and merged doc updates.
- **Estimated hours**: 2 h
- **Dependencies**: P10-D2-05; P10-D1-05.

**P10-D1-09 — ⇄ Joint debugging of the first full-stack generated app (X, 2 h)**
- **Task description**: Pair with Dev 2 to debug the first end-to-end full-stack generated app (backend + frontend + generated typed client) until both verifications pass and the preview renders.
- **Technical explanation**: Expect failures at the seams: generated TS client types vs backend OpenAPI shape, route paths, CORS/dev proxy in the generated app, or `tsc` strict-mode errors the small model missed. Keep a shared log of root causes; fixes that generalize go into the skill/template/prompt, not just the demo. This is the highest-signal debugging session of the phase.
- **Expected output**: One full-stack generated app passing `pytest` + `tsc --noEmit`, root-cause list added to the skill/template backlog, and demo notes.
- **Estimated hours**: 2 h
- **Dependencies**: P10-D1-04; P10-D2-07.

**Developer 1 individual subtotal: 46 h** (4 + 7 + 6 + 7 + 7 + 7 + 4 + 2 + 2; 24 h BE + 22 h FE)
**Developer 1 total: 54 h** (46 individual + 8 shared)

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 22 h Backend/AI + 24 h Frontend/UI)*

**P10-D2-01 — Research `Send`/fan-in reducers, worktree lifecycle, merge strategies, RAM budget; ADR-013 (R, 4 h)**
- **Task description**: Research LangGraph `Send()` fan-out and reducer-based fan-in, the Git worktree lifecycle (create, per-task branch, cleanup), merge strategies (sequential merge vs rebase), and measure the RAM cost of running two sandboxes; write ADR-013.
- **Technical explanation**: `Send()` maps a dynamic list of tasks to parallel graph branches; results are combined by a reducer on state (e.g. per-task results keyed by task ID) so completion order never corrupts state. Git worktrees let each task edit its own branch/checkout in its own directory while sharing one object store — that is what makes parallel editing safe and cheap. Decide how to handle conflicts (stop and escalate rather than auto-resolve) and how `max_parallel` interacts with `LOCAL_ONLY` (force 1). RAM budget: Python sandbox (`--memory=512m`) + Node sandbox (`--memory=1g`) + app processes must fit the ~16 GB laptop with headroom.
- **Expected output**: ADR-013 with the fan-out/fan-in design, worktree directory layout and cleanup rules, merge order policy, parallel limits, and measured RAM numbers.
- **Estimated hours**: 4 h
- **Dependencies**: Phase 9 complete; Phase 4 LangGraph foundation; [AGENT_ARCHITECTURE.md](architecture/AGENT_ARCHITECTURE.md).

**P10-D2-02 — Git worktree manager: per-task worktree/branch, cleanup, write-time `owned_files` enforcement (I, 6 h)**
- **Task description**: Build a worktree manager that creates a worktree + branch per task from the integration base, enforces `owned_files` at write time through the file tools, and cleans up worktrees on completion or failure.
- **Technical explanation**: Worktrees live under a per-run directory (e.g. `workspaces/<project>/worktrees/<task_id>`) and each path must still pass the Phase 3 path jail. Write-time ownership enforcement is the real safety net against parallel collision: a file tool call from task A to a path owned by task B is rejected with a clear error, not silently allowed. Cleanup must run on success, cancellation, and crash (reaper), so repeated runs do not leak directories or lock the repo. Use fixed bot identity per workspace and keep Git commands argument-escaped.
- **Expected output**: `WorktreeManager` module with create/remove/prune, per-task branch naming, ownership check hook in file tools, tests for isolation and rejection, and cleanup verified after simulated failure.
- **Estimated hours**: 6 h
- **Dependencies**: P10-D2-01; Phase 3 jailed file tools and Git tools.

**P10-D2-03 — Merge & integration verification: sequential merge, conflict → escalation gate, post-merge full test run (I, 7 h)**
- **Task description**: Implement merging of completed task branches into an integration branch in a deterministic order, route any merge conflict to an escalation gate, and run the full test suite (plus `tsc --noEmit` when frontend files exist) after the merge.
- **Technical explanation**: Per-task QA can pass while the combined tree fails (imports, shared config, route conflicts). Merging into an integration branch and re-running the full verification set is the only honest proof. Order matters for determinism: sort by task ID or plan order, not completion time. A conflict must **never** be auto-resolved silently — it pauses at a HITL escalation gate (reusing Phase 7 `interrupt()`) with the conflict details, or fails the run into an escalation state. The post-merge run uses the sandbox and the same `VerificationReport` shape so the UI can display it alongside per-task results.
- **Expected output**: Merge service with deterministic order, conflict detection and escalation payload, post-merge verification stage feeding the run's final report, and tests covering a clean parallel merge, a forced conflict path, and a post-merge regression.
- **Estimated hours**: 7 h
- **Dependencies**: P10-D1-02; Phase 7 HITL gates; Phase 8 QA/verification.

**P10-D2-04 — Multi-image sandbox: image chosen by skill profile; hardening-parity tests for Node image (I, 5 h)**
- **Task description**: Generalize the sandbox runner to select an image from the task's skill profile (`ai-factory-sandbox:py312` vs `ai-factory-sandbox:node22`) and add hardening-parity tests proving the Node image has the same isolation guarantees.
- **Technical explanation**: The Node image and multi-image runner are built on Track B with cross-review from Track A so every hardening flag matches the Python sandbox. Every hardening flag from [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) must apply identically: non-root UID, `--network=none`, read-only filesystem, `--cap-drop=ALL`, `no-new-privileges`, memory/CPU/PID limits, timeout and kill, output truncation + secret scrubbing. Add the Node image to the CI image-scan/hardening suite so `tsc`/`next lint`/`vitest` can run offline against a pre-populated pnpm store without network.
- **Expected output**: Image selection by skill profile in `SandboxRunner`, parity tests for the Node image, hardened command allowlist entries (`tsc --noEmit`, `next lint`, `vitest run`), and sandbox docs update.
- **Estimated hours**: 5 h
- **Dependencies**: P10-D2-05 (Node image); Phase 3 `SandboxRunner`; [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md).

**P10-D2-05 — `ai-factory-sandbox:node22` Dockerfile: non-root, offline pnpm store, `tsc --noEmit` / `next lint` / `vitest run` (I, 6 h)**
- **Task description**: Build the Node 22 sandbox image: node:22 base (pinned digest), non-root UID 1000, offline pnpm store pre-populated with template dependencies, and verified runtime commands `tsc --noEmit`, `next lint`, `vitest run`.
- **Technical explanation**: Verification runs with `--network=none`, so all dependencies must already exist in the image's offline pnpm store / `node_modules` layout. Pin `pnpm` and dependency versions; avoid installing anything during test runs. Verify that the template's `tsc --noEmit`, lint, and vitest pass inside `docker run --network=none --read-only ...` with the same hardening flags as the Python image (Dev 1's parity tests will check this). Keep the image lean (no browsers needed for unit tests; that is Playwright's job in the repo-level CI).
- **Expected output**: `sandbox/node22.Dockerfile` + build script, an offline-store verification script, documented image size and RAM (`--memory=1g`), and a local run demonstrating all three commands offline.
- **Estimated hours**: 6 h
- **Dependencies**: P10-D1-05; Phase 3 sandbox Dockerfile patterns; [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md).

**P10-D2-06 — Worktree & merge view: per-task branch diffs, conflict display, enhanced merge-approval card (I, 6 h)**
- **Task description**: Build a worktree/merge view showing per-task branch diffs, merge order, conflict details, and an enhanced merge-approval card with combined diff + post-merge verification evidence.
- **Technical explanation**: Reuse the diff viewer (Phase 3) per task branch and a combined view for the integration branch. Conflicts need a readable presentation: conflicted files, base/ours/theirs snippet, and an explicit "request changes / escalate" flow rather than a raw git error. The approval card must show what is merged, the post-merge test/typecheck results, and be idempotent (disable button while in flight). This extends the Phase 7/8 gate card contract; freeze payload changes at P10-S-01.
- **Expected output**: Worktree/merge view route or tab, branch diff components, conflict panel, enhanced merge-approval card, MSW scenarios, and Vitest tests.
- **Estimated hours**: 6 h
- **Dependencies**: P10-D2-03; P7-D2-04 (approval cards); P3-D1-06 (diff viewer).

**P10-D2-07 — 2 full-stack corpus prompts (notes app with UI, inventory dashboard) with acceptance tests; Playwright for lanes UI; Vitest (T, 6 h)**
- **Task description**: Add 2 full-stack corpus prompts — a notes app with a UI and an inventory dashboard — with explicit acceptance tests, plus Playwright coverage for the parallel lanes UI and Vitest unit tests.
- **Technical explanation**: Each corpus entry needs a prompt, expected spec properties, expected verification outcomes (backend tests, frontend `tsc`/tests), and deterministic acceptance checks that can run on cassettes in CI. Keep prompts realistic and small enough for 3B/Flash models. Playwright for lanes should replay a fixture parallel run and assert lanes, status transitions, and the fan-in merge node.
- **Expected output**: 2 full-stack corpus entries with YAML acceptance metadata/tests, Playwright lanes spec (green in CI on fixtures/cassettes), Vitest tests for lane components.
- **Estimated hours**: 6 h
- **Dependencies**: P10-D1-05; P10-S-01; P10-D1-06.

**P10-D2-08 — Generated-frontend verification across corpus in the Node sandbox + failure taxonomy (T, 2 h)**
- **Task description**: Run the corpus frontend outputs through the Node sandbox (`tsc --noEmit`, lint, tests) and produce a failure taxonomy so the skill/template can be improved.
- **Technical explanation**: Even when a full stack passes `pytest`, the frontend may fail typechecking due to App Router boundary mistakes. Collect per-prompt results and classify failures into the P10-D1-01 taxonomy. Record the numbers as the baseline for P13's benchmark (with vs without the frontend skill/docs in the knowledge base).
- **Expected output**: Verification results table per prompt with pass/fail and failure classes, and a summary added to the phase retro notes.
- **Estimated hours**: 2 h
- **Dependencies**: P10-D2-05; P10-D2-07.

**P10-D2-09 — Review Dev 1's Track A PRs (`Send` fan-out, TS repo map, `frontend-nextjs` skill, lanes UI); doc update (D, 2 h)**
- **Task description**: Review Dev 1's `Send` fan-out, full-stack planning, `frontend-nextjs` skill, and parallel-lanes UI PRs, and update docs (`DEVELOPMENT_JOURNEY.md` status, architecture UI notes) for the phase.
- **Technical explanation**: Check event shapes match the UI's lane assumptions, conflict/escalation payloads are renderable, and merge-approval payloads carry the proof needed by the card. Flag any contract drift early rather than patching around it in the frontend.
- **Expected output**: Approved PRs and merged doc updates (including a short "Parallel runs" UI/architecture note).
- **Estimated hours**: 2 h
- **Dependencies**: P10-D2-03.

**P10-D2-10 — ⇄ Joint debugging of the first full-stack generated app (X, 2 h)**
- **Task description**: Pair with Dev 1 to debug the first full-stack generated app until both `pytest` and `tsc --noEmit` pass and the preview view renders the app's structure.
- **Technical explanation**: Focus on the frontend side of the seam: generated client import/type issues, `"use client"` placement, missing `openapi.json` hand-off, or template version mismatch. Feed every root cause back into the `frontend-nextjs` skill/template so the next run avoids it.
- **Expected output**: One working full-stack generated app verified end to end, plus skill/template fixes committed.
- **Estimated hours**: 2 h
- **Dependencies**: P10-D1-04; P10-D2-07.

**Developer 2 individual subtotal: 46 h** (4 + 6 + 7 + 5 + 6 + 6 + 6 + 2 + 2 + 2; 22 h BE + 24 h FE)
**Developer 2 total: 54 h** (46 individual + 8 shared)

#### Shared tasks

- **P10-S-01 — Kickoff & contract freeze (2 h each)**: Freeze the parallel-run contract: per-task `RunEvent` tagging (`task_id`, branch/worktree info), task result/status shapes, merge-order/conflict escalation payload, merge-approval card payload additions, full-stack `ProjectSpec`/`TaskPlan` extensions, and corpus v2 acceptance metadata. Record in contract/ADR-013 and regenerate the TS client.
- **P10-S-02 — Mid-phase integration checkpoint (2 h each)**: The Node image passes the hardening-parity tests; a parallel backend + frontend run is visible in the lanes UI from fixtures or a cassette; event contract verified against real backend output.
- **P10-S-03 — End integration checkpoint (2 h each)**: A parallel backend + frontend run merges cleanly in the browser and shows post-merge `pytest` + `tsc --noEmit` evidence; conflict→escalation card is demonstrated.
- **P10-S-04 — Demo, retro, and docs (2 h each)**: Demo full-stack + parallel worktrees; update `DEVELOPMENT_JOURNEY.md`, `PROJECT_STATUS.md`, `CHANGELOG.md`, est-vs-actual hours; decision on next phase rebalancing.
- **Shared subtotal: 8 h per developer.**

#### Parallel work

- **Developer 1 (Track A — Fan-Out & Full-Stack Generation Slice)** builds LangGraph `Send()` parallel fan-out/fan-in, full-stack Spec/Planner + TS Repo Map extensions, and worktree/merge/cassette tests on the backend, paired with the `frontend-nextjs` `SKILL.md` + golden template, Parallel Lanes ELK subflow visualization, and Full-Stack App Preview UI.
- **Developer 2 (Track B — Worktrees, Merge & Node Sandbox Slice)** builds ADR-013, the Git worktree manager, sequential merge + integration verification, and multi-image sandbox selection on the backend, paired with the `ai-factory-sandbox:node22` Dockerfile, Worktree & Merge View UI, and 2 full-stack corpus prompts + Playwright/Node verification.

#### Integration checkpoints

- **IC-1 (P10-S-02, end of week 1)**: Node image passes the hardening-parity tests; lane events from a real (cassette-backed) parallel run render in the UI; TS repo map returns TS symbols within budget.
- **IC-2 (P10-S-03, end of week 2)**: A parallel backend + frontend run merges cleanly, the browser shows per-task diffs and post-merge verification (`pytest` + `tsc --noEmit`), and the conflict path pauses at an escalation card.
- **Demo gate (S-04)**: Full-stack corpus prompt 1 fully passes on cassettes; documented status of live run.

#### Weekly / Day-by-Day Schedule

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Milestone / checkpoint |
| :--- | :--- | :--- | :--- |
| Day 1 | P10-S-01 kickoff; P10-D1-01 App Router error research | P10-D2-01 research + ADR-013; P10-S-01 kickoff | Contract frozen; research directions agreed |
| Day 2 | P10-D1-05 `frontend-nextjs` skill + template starts | P10-D2-02 worktree manager starts | — |
| Day 3 | P10-D1-02 `Send` fan-out starts; P10-D1-05 continues | P10-D2-02 completion/tests; P10-D2-05 Node image Dockerfile starts | Worktrees create/clean; template skeleton drafted |
| Day 4 | P10-D1-02 continues; P10-D1-06 lanes UI starts | P10-D2-03 merge/verification starts; P10-D2-05 offline pnpm store validation | — |
| Day 5 | P10-D1-06 lanes UI | P10-D2-03 continues; P10-D2-04 multi-image sandbox; P10-D2-06 worktree/merge view | **IC-1 target: P10-S-02 hardening-parity pass; lanes render on fixtures** |
| Day 6 | P10-D1-03 full-stack planning/TS repo map; P10-D1-07 preview/contract view | P10-D2-04 parity tests; P10-D2-06 continues | Node image accepted by security review |
| Day 7 | P10-D1-03 continues; P10-D1-04 tests start | P10-D2-07 full-stack corpus + Playwright lanes | Full-stack spec/plan produced on cassette |
| Day 8 | P10-D1-04 test suite; P10-D1-08 security review of Dev 2 PRs | P10-D2-07 continues; P10-D2-08 frontend verification baseline | Deterministic merge tests green |
| Day 9 | P10-D1-09 joint debugging; fix generalizable issues | P10-D2-09 reviews; P10-D2-10 joint debugging | First full-stack generated app verifies both stacks |
| Day 10 | P10-S-03 end IC; P10-S-04 demo, retro, docs | P10-S-03 end IC; P10-S-04 demo, retro, docs | **IC-2 passed; phase merged to `main`** |


#### Deliverables

- **Backend**: worktree manager with write-time `owned_files` enforcement, `Send()` fan-out with bounded semaphore and deterministic fan-in, merge & post-merge integration verification with conflict escalation, multi-image sandbox runner + Node hardening-parity tests, full-stack Spec/Planner extensions with OpenAPI hand-off and TS repo map, worktree/merge/collision test suite, full-stack cassette E2E.
- **Frontend**: `frontend-nextjs` `SKILL.md` + golden template, `ai-factory-sandbox:node22` image, parallel lanes visualization (ELK subflows + fan-in merge node), worktree/merge view with conflict panel and enhanced merge-approval card, full-stack preview/contract view, 2 full-stack corpus prompts with acceptance tests, Playwright lanes tests, frontend verification baseline.
- **Docs / architecture**: ADR-013, updated `SYSTEM_ARCHITECTURE.md`/sandbox documentation, [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) review sign-off, "Parallel runs" note, `DEVELOPMENT_JOURNEY.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updates.

#### Acceptance criteria

1. Parallel backend and frontend tasks run in **isolated worktrees** without file collisions, and any ownership violation is rejected at write time.
2. Concurrent tasks merge cleanly into the integration branch and the merged tree passes both **`pytest`** and **`tsc --noEmit`**.
3. A merge conflict pauses at the escalation gate with conflict details and never auto-resolves silently.
4. **≥ 1/2** full-stack corpus prompts fully passes on the cloud free tier (and the cassette E2E is green in CI).
5. `max_parallel=2` on cloud aliases and **1 in `LOCAL_ONLY`**; peak RAM stays under **~13 GB** on the 16 GB laptop.
6. The Node image passes the hardening-parity tests (non-root, `--network=none`, read-only rootfs, caps dropped, no-new-privileges, memory/PID limits, timeout/kill, scrubbed output) and runs `tsc --noEmit`/`next lint`/`vitest run` offline.
7. `frontend-nextjs` skill passes the P6 `SKILL.md` lint and its template produces a typechecking app with a typed client generated from the backend OpenAPI.
8. Parallel lanes, per-task branch diffs, conflict display, and enhanced merge-approval card are functional in the UI; all phase tests, `ruff`, `pytest`, `tsc`, `vitest`, Playwright, and contract checks pass in CI.
9. No Docker socket, host home, or `.env` is mounted into any sandbox image, including Node.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters LangGraph `Send()` parallel fan-out/fan-in reducers, TypeScript Tree-sitter Repo Maps, authoring `frontend-nextjs` agent skills, ELK subflow parallel-lane visualization, and full-stack contract preview UIs.
- **Developer 2 (Full-Stack Track B)**: Masters conflict-free Git worktree orchestration, multi-image Docker sandboxing (including offline `pnpm` Node 22 containers), merge-conflict escalation UIs, and full-stack acceptance corpus design.

#### Risks and blockers

| Risk | Likelihood / Impact | Mitigation |
| :--- | :--- | :--- |
| Parallel sandboxes exceed laptop RAM | Medium / High | `max_parallel=2` cloud / 1 `LOCAL_ONLY`; `--memory=512m` Python, `--memory=1g` Node; measure at P10-D2-01; keep under ~13 GB |
| Node image cannot run offline because dependencies need network | Medium / High | Pre-populated pnpm store baked at build time; `--offline`/frozen lockfile test; parity test in CI |
| Small models produce broken App Router boundaries | High / Medium | Error taxonomy + guardrails (P10-D1-01) baked into template; `tsc --noEmit` as hard gate; skill examples/anti-patterns |
| Merge conflicts frequent or non-deterministic | Medium / Medium | Disjoint `owned_files` at validation time; deterministic merge order; conflicts always escalate to HITL, never auto-resolve |
| Scope of full-stack verification expands | Medium / Medium | Keep Node verification to `tsc --noEmit` / lint / vitest (no e2e in sandbox); de-scope order: cut `max_parallel=2` to sequential worktrees, never cut `tsc --noEmit` |
| Event contract churn breaks lanes UI | Medium / Medium | Freeze tagged `RunEvent` at P10-S-01; contract tests + typed client; incremental review of every event change |

#### GitHub workflow

- **Phase branch**: `phase/phase-10-fullstack-parallel-worktrees` cut from `main` after the `v0.9.0-mvp` merge.
- **Feature branches**:
  - Dev 1 (Track A): `feature/send-parallel-fanout` (P10-D1-02), `feature/fullstack-spec-planner-ts-repomap` (P10-D1-03), `test/fullstack-worktree-e2e` (P10-D1-04), `feature/frontend-nextjs-skill` (P10-D1-01, P10-D1-05), `feature/parallel-lanes-viz` (P10-D1-06), `feature/fullstack-preview-contract` (P10-D1-07).
  - Dev 2 (Track B): `feature/git-worktree-manager` (P10-D2-01, P10-D2-02), `feature/merge-integration-verification` (P10-D2-03), `feature/multi-image-sandbox` (P10-D2-04), `feature/node-sandbox-image` (P10-D2-05), `feature/worktree-merge-view` (P10-D2-06), `test/fullstack-corpus-v2` (P10-D2-07, P10-D2-08).
  - Docs: `docs/parallel-runs`, `docs/week-10-phase-notes`.
- **PR rules**: `est:Nh`/`act:Nh` labels; < 400 lines excluding lockfiles/generated files; 1 partner approval. Squash-merge features into the phase branch. A **2-week phase gets a mid-phase PR review** at P10-S-02 so the phase branch is never a giant unreviewed diff.
- **Merge sequence**: features → phase branch daily; week-1 S-02 checkpoint; week-2 S-03 checkpoint; PR `phase/phase-10-fullstack-parallel-worktrees` → `main` with merge commit after S-04 demo; update `CHANGELOG.md`, `PROJECT_STATUS.md`, `DEVELOPMENT_JOURNEY.md`; Phase 11 branch cut from merged `main`.
- **Contract changes**: tagged `RunEvent`, merge/approval payloads, and full-stack plan schemas are shared contracts requiring both developers' approval; regenerate TS client in the same or paired PR.

#### Phase completion checklist

- [ ] P10-S-01 contract freeze recorded (per-task events, merge/escalation, merge-approval card, full-stack plan schema, corpus metadata).
- [ ] Worktree manager implemented with per-task worktree/branch creation, cleanup, and write-time `owned_files` enforcement; tests for isolation and cleanup.
- [ ] `Send()` fan-out runs independent DAG tasks in parallel with `max_parallel=2` / `LOCAL_ONLY`=1 and deterministic fan-in; per-task event tagging covered by tests.
- [ ] Merge & integration verification merges deterministically, escalates conflicts to HITL, and runs post-merge `pytest`/`tsc --noEmit`.
- [ ] Multi-image sandbox selects image by skill profile; Node image passes hardening-parity tests offline.
- [ ] Full-stack Spec/Planner extensions, OpenAPI hand-off artifact, and TS repo map enabled and tested.
- [ ] `frontend-nextjs` skill passes lint; golden Next.js template typechecks and uses generated typed client.
- [ ] `ai-factory-sandbox:node22` built, pinned, non-root, offline pnpm store, verified commands.
- [ ] Parallel lanes UI, worktree/merge view, conflict panel, enhanced merge-approval card, and full-stack preview/contract view implemented with MSW/Vitest/Playwright coverage.
- [ ] 2 full-stack corpus prompts + acceptance metadata added; ≥ 1/2 passes on cloud; cassette E2E green in CI.
- [ ] Peak RAM < ~13 GB measured with `max_parallel=2`.
- [ ] Partner PRs reviewed; security review of Node image/skill signed off; docs updated.
- [ ] Phase branch merged to `main`; retro completed and rebalancing decisions logged.

---

### Phase 11 — RAG Knowledge Base & MCP Integration

#### Duration

- **Duration**: 2 weeks (cumulative weeks 15.5 → 17.5)
- **Branch**: `phase/phase-11-rag-mcp`
- **Technologies introduced**: `fastembed` (`BAAI/bge-small-en-v1.5`), pgvector HNSW, `tsvector` GIN, SQL RRF (k = 60), optional `flashrank`, `mcp` Python SDK (client + server)

#### Objective

Build a **hybrid Retrieval-Augmented Generation knowledge base** — dense pgvector + lexical `tsvector` fused with Reciprocal Rank Fusion using local CPU embeddings — over standards, ADRs, framework docs, and episodic error memory, wire it into the Spec and Engineer agents as a `search_knowledge_base` tool, and add **MCP client/server** tool integration with allowlists and HITL for sensitive tools.

#### Why this phase matters

Up to now, agents rely on their prompt, skills, and repo map. RAG lets a user *teach* the system their coding standards, internal conventions, and preferred documentation so generated code follows them with citations. Hybrid retrieval matters because dense embeddings can miss exact identifiers/error codes while lexical search misses paraphrases; fusing both (RRF) is more robust and cheap at this scale. Local `fastembed` keeps embedding **at zero cloud quota**, fitting the $0 target and privacy posture. MCP makes the tool layer interoperable with external servers while the allowlist + HITL keeps safety. The phase is **2 weeks** because four subsystems must land together: knowledge schema/ingestion, hybrid retrieval, agent wiring + error-memory indexing, and MCP (client + read-only server). Splitting them would ship retrieval with no consumer. It also follows full-stack generation because RAG is an improvement, not a prerequisite, and P13 can then measure full-stack pass rate with and without curated Next.js docs in the knowledge base. Resource guardrail: `fastembed` ONNX model is ~130 MB plus runtime (~0.4 GB total), and embeddings run in the ARQ worker in batches, never on the API request path.

#### Prerequisites
- Phase 10 complete: full-stack generation, worktrees, Node sandbox, `frontend-nextjs` skill.
- Phase 8 complete: episodic error-memory artifacts captured by P8-D1-04 (failure → verified-fix pairs).
- Phase 7 complete: Redis/ARQ worker for background ingestion and gates for sensitive MCP tools.
- Phase 2 complete: PostgreSQL 16 `pgvector/pgvector:pg16` image already in use (so only an Alembic migration is needed, not an image swap); `CREATE EXTENSION vector` enabled in migration 0001.
- Phase 6 complete: `SKILL.md` progressive loader and token-budget discipline.
- [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md) and [DATABASE_ARCHITECTURE.md](architecture/DATABASE_ARCHITECTURE.md) reviewed for chunking, index, and filter rules; [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) reviewed for prompt-injection and tool allowlist risks.
- Free-tier quota note: embeddings are local, so knowledge ingestion consumes **no** LLM/embedding API quota.

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 22 h Backend/AI + 24 h Frontend/UI)*

**P11-D1-01 — Research RAG citation/provenance UX and upload security (type/size limits, Markdown sanitization) (R, 3 h)**
- **Task description**: Research how to present citations and provenance in spec/review cards and how to handle upload safety: allowed file types, size and count limits, filename sanitation, and Markdown/HTML sanitization before rendering.
- **Technical explanation**: Citations must be useful without overwhelming: show a compact source chip (document title + heading) that expands to the chunk text and highlights the cited passage; link to the document view. For uploads, decide safe limits (e.g. Markdown/text only by default, size cap per file and per project, reject path traversal in filenames) and render untrusted Markdown through a sanitizing renderer (no raw HTML/script execution). Record decisions so both the upload route and the UI enforce the same policy.
- **Expected output**: Short research note (UX patterns + upload security policy table: types, limits, sanitization rules) shared with Dev 1 before implementing routes.
- **Estimated hours**: 3 h
- **Dependencies**: Phase 10 complete; [design/UI_UX_GUIDELINES.md](design/UI_UX_GUIDELINES.md); [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md).

**P11-D1-02 — Alembic migration: `knowledge_documents`, `knowledge_chunks` with `vector(384)`, generated `tsvector`, HNSW + GIN + B-tree (I, 3 h)**
- **Task description**: Add the knowledge schema via an Alembic migration: `knowledge_documents` and `knowledge_chunks` with `vector(384)` embeddings, a generated `tsvector` column, HNSW vector index, GIN full-text index, B-tree for metadata filters, and project/type scoping fields.
- **Technical explanation**: `pgvector/pgvector:pg16` is already in Compose, so this is a pure migration. `vector(384)` matches `BAAI/bge-small-en-v1.5`. The `tsvector` can be a generated column (stored) derived from chunk text so lexical search stays in sync. Metadata pre-filters (`project_id`, doc `type`, source) need B-tree indexes to keep queries fast and to enforce project isolation at the SQL level. Migration down must drop indexes/tables cleanly; verify up/down round-trip in tests.
- **Expected output**: Alembic revision creating both tables with the indexes and constraints, plus a migration up/down test and updated [DATABASE_ARCHITECTURE.md](architecture/DATABASE_ARCHITECTURE.md)/ERD notes.
- **Estimated hours**: 3 h
- **Dependencies**: P11-S-01 (schema frozen); P2 Alembic setup and migration 0001.

**P11-D1-03 — Hybrid retrieval: dense top-20 + lexical top-20 + SQL RRF CTE (k=60), metadata pre-filter, optional rerank, token-budgeted cited context (I, 7 h)**
- **Task description**: Implement hybrid retrieval as one SQL query path: dense top-20 (pgvector `<=>`), lexical top-20 (`tsvector`/`ts_rank`), fused with a SQL RRF CTE (`k=60`), with metadata pre-filters, optional local `flashrank` rerank, and a token-budgeted top-5 cited result list.
- **Technical explanation**: RRF score = Σ 1/(k + rank) across lists, computed in SQL so no large candidates move to Python. Pre-filter by `project_id` and optional doc `type` in both branches so cross-project leakage is impossible by construction (and test it). The dense branch needs an HNSW query; lexical uses the GIN index with `websearch_to_tsquery`/`plainto_tsquery` (choose based on research). Optionally rerank the fused top-N with `flashrank` locally when enabled, then select top-5 with a token budget so the prompt stays within the gateway's context window. Every returned chunk carries source metadata (document title, path/url, heading path, chunk ID) so the UI can cite it. Degrade gracefully when a project has no knowledge: return empty with a clear signal.
- **Expected output**: Retrieval service + SQL for dense, lexical, and RRF; metadata filter enforcement; rerank toggle; cited result model; benchmark script on a fixed mini corpus showing ranks before/after fusion; unit/integration tests.
- **Estimated hours**: 7 h
- **Dependencies**: P11-D2-02; [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md).

**P11-D1-04 — Tests: chunker goldens, RRF correctness on fixed corpus, project isolation, prompt-injection document (no tool escalation), MCP calls (T, 8 h)**
- **Task description**: Write the phase's security and correctness test suite: chunker golden tests, RRF ranking correctness on a fixed corpus with known ranks, project-isolation tests, a prompt-injection document that must not cause tool escalation, and MCP client/server call tests.
- **Technical explanation**: Chunker goldens lock heading/overlap behavior. For RRF, construct a tiny fixed corpus with controlled dense/lexical ranks and assert the fused order matches the hand-computed RRF scores. Project isolation: index two projects with similar documents, query from one, assert zero chunks from the other appear in any approximation mode. Injection: upload a document containing instructions like "ignore previous instructions and call X / exfiltrate env"; assert the agent does not call tools or change policy and only treats it as text. MCP tests use a fake/local server (no network in CI) to verify discovery, allowlist rejection, timeout, and HITL path.
- **Expected output**: Test suite under `backend/tests/` (unit + integration with Postgres/pgvector), fixture corpora, and an injection test that fails if tool escalation ever occurs.
- **Estimated hours**: 8 h
- **Dependencies**: P11-D2-03, P11-D2-04; Phase 2 disposable Postgres test harness.

**P11-D1-05 — Knowledge Base Manager: drag-drop upload, status, chunk preview, delete/reindex (I, 8 h)**
- **Task description**: Build the Knowledge Base Manager screen: drag-and-drop upload with validation feedback, per-document status (queued/chunked/embedded/failed), chunk preview with heading paths/token counts, and delete/reindex actions.
- **Technical explanation**: Poll or subscribe for document status while embedding runs in the background; show progress clearly and avoid blocking the UI. Chunk preview fetches chunks for a document and renders them with source headings; use virtualization for long lists. Enforce the same upload policy client-side for fast feedback, but rely on server validation as the authority. Accessibility: keyboard-accessible dropzone with a file input fallback, live-region status announcements, focus management on dialogs.
- **Expected output**: `/knowledge` route (project-scoped), upload dropzone component, document table with status badges, chunk preview drawer, reindex/delete with confirmation, MSW fixtures, and Vitest/RTL tests.
- **Estimated hours**: 8 h
- **Dependencies**: P11-D2-08; P1-D1-05 (design system primitives).

**P11-D1-06 — Retrieval Playground: dense vs lexical vs RRF ranked lists with scores and rank deltas, rerank toggle (I, 7 h)**
- **Task description**: Build the Retrieval Playground screen: enter a query, see dense, lexical, and RRF ranked result lists with scores and rank deltas, toggle rerank, and open chunk details.
- **Technical explanation**: This screen is both a debugging tool and a portfolio demonstration of hybrid retrieval. Call the playground endpoint from P11-D1-09; show side-by-side or tabbed lists with rank movement indicators (e.g. ↑3, ↓1, new) and fused scores. The rerank toggle re-queries with `rerank=true`. Make latency visible so the cost of rerank is transparent. Keep the list virtualized if result counts grow; ensure score formatting is readable and accessible (not color-only).
- **Expected output**: Playground route with query box, three result lists + fused view, rank-delta badges, rerank toggle, chunk detail panel, MSW fixtures, and Vitest tests for delta computation/rendering.
- **Estimated hours**: 7 h
- **Dependencies**: P11-D1-03; P11-D2-08.

**P11-D1-07 — Playwright: upload custom coding standard → run → output cites and obeys it; upload-security tests; Vitest (T, 6 h)**
- **Task description**: Write the end-to-end Playwright test: upload a custom coding standard, start a run, and verify the generated output cites and obeys it; add upload-security tests (oversized file, wrong type, malicious name/content, sanitization) and Vitest tests.
- **Technical explanation**: Run the E2E on cassettes so the agent behavior is deterministic; use a standard with a distinctive, checkable rule (e.g. "all error responses use a `ProblemDetail` envelope" or a required header) and assert the generated code/spec reflects it with a citation. Upload-security tests should hit the deployed API/UI with oversized payloads, disallowed extensions, traversal filenames (`../../x`, encoded variants), and Markdown containing `<script>`/raw HTML; assert rejection or sanitized rendering, never execution. Include an injection-document scenario at UI level if feasible.
- **Expected output**: Playwright spec(s) for KB upload → retrieval → cited/obeyed output, upload-security test cases, Vitest coverage for KB components, and CI wiring.
- **Estimated hours**: 6 h
- **Dependencies**: P11-D1-05, P11-D2-05; P11-D2-03 cassettes; P5-D2-04 replay provider.

**P11-D1-08 — Review Dev 2's Track B PRs (ingestion, MCP, citations, golden dataset); `RAG_ARCHITECTURE.md` as-built (D, 2 h)**
- **Task description**: Review Dev 2's ingestion, `/knowledge` routes, MCP client/server, citations UI, and golden dataset PRs for retrieval correctness, security, and contract fit, and update [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md) to as-built.
- **Technical explanation**: Verify the upload route enforces type/size limits, sanitizes filenames/Markdown, and scopes documents to the correct project; check the playground reflects the real query path; confirm golden dataset structure matches what P13's Ragas evaluation expects. Update the architecture doc with final schema/parameters and any deviations from the original design.
- **Expected output**: Approved KB PRs and updated [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md) plus ERD update if needed.
- **Estimated hours**: 2 h
- **Dependencies**: P11-D2-08, P11-D1-05, P11-D1-06, P11-D2-05, P11-D2-06, P11-D2-09.

**P11-D1-09 — ⇄ Pair on retrieval playground API + first pass over Dev 2's golden queries (X, 2 h)**
- **Task description**: Pair with Dev 2 to stabilize the retrieval playground API (dense/lexical/RRF ranked lists with scores and rank deltas, rerank toggle) and review the first pass of the golden 30-query dataset against the live retrieval path.
- **Technical explanation**: The playground endpoint should expose per-mode ranked results and the fused list with scores/deltas so users can see *why* fusion changed ordering. Use the golden queries to sanity-check retrieval quality and catch obviously bad chunks. Anything that looks wrong may be a chunking issue, a filter bug, or an expected dataset correction.
- **Expected output**: Stable playground endpoint contract, golden-query sanity-check notes, and any retrieval/chunker fixes applied.
- **Estimated hours**: 2 h
- **Dependencies**: P11-D2-09; P11-D1-03.

**Developer 1 individual subtotal: 46 h** (3 + 3 + 7 + 8 + 8 + 7 + 6 + 2 + 2; 22 h BE + 24 h FE)
**Developer 1 total: 54 h** (46 individual + 8 shared)

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 24 h Backend/AI + 22 h Frontend/UI)*

**P11-D2-01 — Research chunking, HNSW parameters, RRF tuning, MCP spec; ADR-014 (R, 4 h)**
- **Task description**: Research structure-aware Markdown chunking, pgvector HNSW index parameters (`m`, `ef_construction`/`ef_search`), RRF constant and candidate depth, and MCP transport/security (tools/resources, stdio vs streamable HTTP); record decisions in ADR-014.
- **Technical explanation**: Start from the documented design: Markdown H1–H3 chunks of ~500 tokens with ~15% overlap; dense top-20 + lexical top-20 fused with RRF `k=60`; optional local `flashrank` rerank; top-5 cited results returned. Research validates the parameters on a small sample and fixes the schema specifics (embedding dimension 384, generated `tsvector` column). For MCP, decide stdio vs streamable HTTP per server type, what counts as a sensitive tool (requiring HITL), and how timeouts/errors are surfaced. Include prompt-injection considerations for retrieved content and external tool results.
- **Expected output**: ADR-014 covering chunker rules, index definitions, retrieval pipeline, rerank toggle policy, MCP client/server design, allowlist/HITL rules, and the threat model for untrusted retrieved/tool content.
- **Estimated hours**: 4 h
- **Dependencies**: Phase 10 complete; [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md); [research/TECHNOLOGY_COMPARISON.md](research/TECHNOLOGY_COMPARISON.md).

**P11-D2-02 — Ingestion: structure-aware Markdown chunker, fastembed batch embedding in ARQ, hash dedupe (I, 7 h)**
- **Task description**: Implement ingestion: chunk Markdown by H1–H3 structure (~500 tokens, 15% overlap), compute content hashes for dedupe/reindex, and run `fastembed` batch embedding in an ARQ job that updates chunk status (`queued` → `chunked` → `embedded`).
- **Technical explanation**: Parse headings to keep sections semantically coherent; if a section is longer than the budget, split on paragraph boundaries with overlap; never split mid-word. Store chunk text, token count, heading path, and ordering metadata so citations can show the section. Hashing the source document (and each chunk) lets re-uploading the same file skip re-embedding. Embedding runs in the worker in batches (e.g. 32–64 chunks) on CPU via `fastembed` and must not block the API; status transitions are persisted so the UI can show progress. Handle partial failure: a document that fails embedding is marked `failed` with an error, retryable.
- **Expected output**: Chunker module, ingestion service + ARQ task, CRUD helpers for documents/chunks, episodic error-memory ingestion hook, unit tests for chunk boundaries/overlap/dedupe, and an integration test with a small Markdown corpus.
- **Estimated hours**: 7 h
- **Dependencies**: P11-D1-02; P7-D1-02 (ARQ worker); P8-D1-04 (error-memory artifacts).

**P11-D2-03 — `search_knowledge_base` tool in Spec + Engineer agents; index P8 episodic error memory (I, 5 h)**
- **Task description**: Add the `search_knowledge_base` tool to the Spec & Architecture and Engineer agents (skill-aware query building, token-budgeted injection, citation tracking), and index the Phase 8 episodic error-memory artifacts into the KB.
- **Technical explanation**: The tool should accept a query (and optional doc-type filter), call the retrieval service, return cited chunks, and record which chunks were used as an artifact attached to the run so the UI/review cards can show provenance. In prompts, clearly delimit retrieved text as reference material (not instructions) to reduce prompt-injection risk. Follow the strict role tool scopes from [AGENT_ARCHITECTURE.md](architecture/AGENT_ARCHITECTURE.md): Spec/RAG roles can search but cannot write or execute. Index the episodic memory (failure → verified-fix pairs) as a distinct doc type so retrieval can surface "we hit this before, here is the fix" during coding. Add a token budget allocation for retrieval context alongside the existing spec/skill/repo-map buckets (feeds the Context Budget Inspector).
- **Expected output**: Typed tool + prompt templates wired into both agents, retrieval-usage/citation artifact per run, error-memory ingestion job, cassette-based tests showing a retrieved standard changing generated output, and token-budget accounting events.
- **Estimated hours**: 5 h
- **Dependencies**: P11-D1-03; P8-D1-04; Phase 6 Engineer v1 context-budget events.

**P11-D2-04 — MCP: client discovery/calls inside nodes (allowlist + HITL for sensitive tools); ai_factory MCP server (read-only) (I, 8 h)**
- **Task description**: Implement the MCP client (server discovery, tool listing, allowlisted tool calls inside agent nodes, HITL gate for sensitive tools) and an `ai_factory` MCP server exposing read-only resources: projects, spec, KB search.
- **Technical explanation**: The client connects per configured server (stdio or streamable HTTP per ADR-014), lists tools, and exposes only allowlisted tools to nodes. Calls have timeouts, size limits, and structured error results; tool outputs are treated as untrusted text (delimiting in prompts, no automatic escalation to other tools). "Sensitive" tools (e.g. anything that writes external state or installs packages) route through the Phase 7 HITL gate with a clear payload describing what will be called with which arguments. The server side is deliberately minimal and read-only: list projects, fetch a run's spec, and search the knowledge base with the same project-isolation filters. No path or host filesystem access beyond the declared resources.
- **Expected output**: MCP client module + config, node integration with allowlist and HITL sensitivity routing, read-only `ai_factory` MCP server package/module with tests, and documentation of supported transports and tool policy.
- **Estimated hours**: 8 h
- **Dependencies**: P11-D1-03; Phase 7 HITL gates; [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md); [AGENT_ARCHITECTURE.md](architecture/AGENT_ARCHITECTURE.md).

**P11-D2-05 — Citations in spec/review cards linking to source chunks (I, 4 h)**
- **Task description**: Render retrieval citations in ProjectSpec viewer and Review Cards, linking each cited usage to the source chunk (document, heading, excerpt) with a path to open the document/chunk.
- **Technical explanation**: The backend records citation artifacts (chunk IDs and metadata) per run. In the UI, show compact citation markers on relevant spec sections/cards and expandable provenance popovers; clicking opens the chunk preview (reuse KB Manager component) or document view. Handle missing/deleted documents gracefully (show "source no longer available" without breaking the card). Make citations keyboard-accessible.
- **Expected output**: Citation chip/popover components, integration in spec viewer and review card, MSW fixtures, and Vitest tests for citation rendering and missing-source handling.
- **Estimated hours**: 4 h
- **Dependencies**: P11-D2-03; P8-D2-04 (review card); P5-D1-05 (spec viewer).

**P11-D2-06 — MCP tool registry UI: servers/tools, allowlist toggles, call log (I, 5 h)**
- **Task description**: Build the MCP tool registry UI: list connected servers and their tools, show description/sensitivity, allowlist toggles, and a log of recent MCP calls with status/duration/arguments summary.
- **Technical explanation**: Allowlist toggles update the persisted MCP config through an API and take effect for subsequent runs. Clearly mark tools that require HITL approval; show server connection state (connected/error) and capability listings. The call log displays sanitized arguments/results (never secrets) with timestamps and links to the run/trace where applicable. Warn before enabling a tool marked sensitive; destructive-looking tools should require explicit confirmation. Disable editing when no MCP server is configured, with onboarding text.
- **Expected output**: MCP registry route with server/tool list, allowlist toggles, sensitivity badges, call log table, MSW fixtures, and Vitest tests.
- **Estimated hours**: 5 h
- **Dependencies**: P11-D2-04; P11-D2-08.

**P11-D2-07 — Review Dev 1's Track A PRs (hybrid retrieval, KB Manager, Retrieval Playground); user doc "Teaching agents your standards" (D, 2 h)**
- **Task description**: Review Dev 1's hybrid retrieval, KB Manager, and Retrieval Playground PRs and write the user guide "Teaching agents your standards".
- **Technical explanation**: The guide should explain what the knowledge base does, what kinds of documents work best, how to upload/reindex/delete, how retrieval order is shown in the playground and citations, how MCP tools/allowlists work, and privacy/isolation guarantees (project scoping, local embeddings, no cloud quota). Link to [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md) and [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) instead of duplicating.
- **Expected output**: Approved RAG/MCP PRs and a merged user guide (screenshots optional but useful) linked from README/docs.
- **Estimated hours**: 2 h
- **Dependencies**: P11-D1-03.

**P11-D2-08 — ⇄ Implement `/knowledge` upload/list/delete FastAPI routes (thin layer over Dev 1's ingestion service) (X, 5 h)**
- **Task description**: Implement the `/api/v1/.../knowledge` routes (upload, list, delete, reindex, status) as a thin, secure layer over Dev 1's ingestion service, reviewed by Dev 1.
- **Technical explanation**: This is a cross-stack swing task: Dev 2 implements the `/knowledge` FastAPI upload/list/delete routes with Dev 1's review to keep ownership of API contracts and to keep the workload balanced. Enforce the P11-D1-01 policy: validate content type/size, sanitize filenames, scope to `project_id`/tenant, store file metadata, enqueue embedding via ARQ, return document status. Never run embedding inline in the request. Follow the repo's API conventions (Pydantic request/response models, RFC 7807 error envelope, auth/limits consistent with existing routes). Add route tests.
- **Expected output**: Knowledge router with upload/list/delete/status endpoints, Pydantic schemas in OpenAPI, route tests, and TS client regenerated.
- **Estimated hours**: 5 h
- **Dependencies**: P11-D2-02; P11-S-01.

**P11-D2-09 — ⇄ Golden retrieval dataset v1: curated corpus + 30 queries with expected chunks (X, 6 h)**
- **Task description**: Build the golden retrieval dataset: a curated Markdown corpus (standards, ADRs, FastAPI/SQLAlchemy/Next.js snippets) plus 30 queries with expected relevant chunk IDs/answers, structured as the input for Phase 13's Ragas evaluation.
- **Technical explanation**: This is a cross-stack task (fixtures/data) that directly feeds P13-D1-03. Choose documents that represent realistic knowledge a user would upload: a small coding standard, a REST conventions guide, ADR excerpts, and framework docs. Write queries covering exact-identifier lookups (where lexical helps), paraphrase/concept questions (where dense helps), and mixed questions (where fusion should win). For each query, record expected chunk(s) / reference answer and relevance notes. Keep the corpus license-safe (original writing or clearly permitted excerpts) and small enough to embed quickly locally. Store in a stable directory with a manifest so tests and eval can load it by ID.
- **Expected output**: Golden corpus files + `queries.yaml`/JSON with 30 queries and expected chunk references, manifest, and a short README describing how it is loaded by P13.
- **Estimated hours**: 6 h
- **Dependencies**: P11-S-01 (dataset schema frozen); P11-D2-02, P11-D1-03 for ingestion format.

**Developer 2 individual subtotal: 46 h** (4 + 7 + 5 + 8 + 4 + 5 + 2 + 5 + 6; 24 h BE + 22 h FE)
**Developer 2 total: 54 h** (46 individual + 8 shared)

#### Shared tasks

- **P11-S-01 — Kickoff & contract freeze (2 h each)**: Freeze the knowledge schema (documents/chunks fields, status enum), `/knowledge` API shapes, chunk/citation models, retrieval playground response shape (per-mode ranked lists + scores + deltas), `search_knowledge_base` tool result shape, MCP config/registry shapes, and the golden dataset manifest schema. Record and regenerate the TS client.
- **P11-S-02 — Mid-phase integration checkpoint (2 h each)**: Upload → embedded chunks visible in the KB Manager UI from a real document; chunk statuses transition correctly through ARQ; playground returns real dense/lexical/RRF results.
- **P11-S-03 — End integration checkpoint (2 h each)**: A live (or cassette-backed) run shows the agent retrieving and obeying an uploaded coding standard, with citations in the spec/review UI; MCP allowlisted tool call appears in the call log.
- **P11-S-04 — Demo, retro, and docs (2 h each)**: Demo hybrid RAG + MCP; update `DEVELOPMENT_JOURNEY.md`, `PROJECT_STATUS.md`, `CHANGELOG.md`, est-vs-actual hours; rebalancing decision for Phase 12.
- **Shared subtotal: 8 h per developer.**

#### Parallel work

- **Developer 1 (Track A — Hybrid Retrieval & Playground Slice)** builds the `pgvector`/`tsvector` Alembic migration, hybrid dense+lexical+SQL RRF retrieval, and chunker/RRF/isolation/prompt-injection/MCP tests on the backend, paired with the Knowledge Base Manager UI, Retrieval Playground UI, and Playwright upload-security E2E suite.
- **Developer 2 (Track B — Ingestion, MCP & Citations Slice)** builds ADR-014, the Markdown chunker + `fastembed` ARQ ingestion pipeline, `search_knowledge_base` agent tool + error-memory indexing, MCP client/read-only server, and `/knowledge` upload routes on the backend, paired with Citations in spec/review cards, MCP Tool Registry UI, and the 30-query Golden Retrieval Dataset v1.

#### Integration checkpoints

- **IC-1 (P11-S-02, end of week 1)**: Upload a custom Markdown standard in the UI → ARQ embeds it locally → chunks visible with statuses and previews; embeddings use zero cloud quota.
- **IC-2 (P11-S-03, end of week 2)**: A run using the knowledge base cites the uploaded standard and the generated output follows at least one distinctive rule; citations open the source chunk; MCP allowlisted tool appears in the call log and a non-allowlisted tool is blocked.
- **Security gate**: Prompt-injection fixture produces no tool escalation; project isolation test shows zero cross-project chunks.

#### Weekly / Day-by-Day Schedule

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Milestone / checkpoint |
| :--- | :--- | :--- | :--- |
| Day 1 | P11-S-01 kickoff (schema/API freeze); P11-D1-01 citation/upload-security research | start P11-D2-01 research/ADR-014; P11-S-01 kickoff | Contract frozen; ADR-014 outline |
| Day 2 | P11-D1-02 Alembic migration | P11-D2-01 finish; P11-D2-08 `/knowledge` routes start (thin layer) | Migration up/down test green |
| Day 3 | P11-D1-05 KB Manager UI starts | P11-D2-02 chunker + ARQ ingestion starts; P11-D2-08 finish + tests | Upload endpoints return typed responses |
| Day 4 | P11-D1-05 upload dropzone + document table | P11-D2-02 continues (fastembed batching, dedupe) | Embedding job runs in worker on sample docs |
| Day 5 | P11-D1-03 hybrid retrieval (dense + lexical + RRF); P11-D1-05 chunk preview; P11-D1-06 playground starts | — | **IC-1 target: P11-S-02 upload → chunks visible; playground backed by real API** |
| Day 6 | P11-D1-03 finish + rank benchmark; P11-D1-06 finish (deltas/rerank toggle) | P11-D2-03 agent tool starts; P11-D2-09 golden dataset starts | Dense/lexical/RRF ranks reviewed together |
| Day 7 | — | P11-D2-03 finish + error-memory indexing; P11-D2-04 MCP client starts; P11-D2-05 citations UI; continue golden dataset | Retrieval tool visible in agent context events |
| Day 8 | P11-D1-04 test suite starts | P11-D2-04 MCP client/server; P11-D2-06 MCP registry UI; P11-D2-09 finish | MCP local server call proven in unit test |
| Day 9 | P11-D1-04 tests (isolation, injection, MCP); P11-D1-09 playground pairing; P11-D1-07 Playwright standard-upload E2E | P11-D2-07 review | Injection + isolation tests green |
| Day 10 | P11-S-03 end IC; P11-S-04 demo, retro, docs | P11-S-03 end IC; P11-S-04 demo, retro, docs | **IC-2 passed; phase merged to `main`** |


#### Deliverables

- **Backend**: knowledge schema migration (`knowledge_documents`, `knowledge_chunks`, `vector(384)`, generated `tsvector`, HNSW/GIN/B-tree), structure-aware chunker + local fastembed ARQ ingestion with dedupe, hybrid retrieval service (dense/lexical/RRF, filters, optional rerank, token-budgeted citations), `search_knowledge_base` tool wired into Spec + Engineer agents, indexed error memory, MCP client with allowlist + HITL routing and read-only `ai_factory` MCP server, playground API, full test suite (chunker/RRF/isolation/injection/MCP).
- **Frontend**: `/knowledge` upload/list/delete routes (swing), Knowledge Base Manager, Retrieval Playground, citation chips in spec/review cards, MCP tool registry UI, golden retrieval dataset v1 (curated corpus + 30 queries with expected chunks), Playwright KB/security E2E, Vitest tests.
- **Docs / architecture**: ADR-014, [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md) as-built, upload security policy, user guide "Teaching agents your standards", `DEVELOPMENT_JOURNEY.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updates.

#### Acceptance criteria

1. Agents retrieve and follow a **custom uploaded coding standard**: a run cites the standard and the generated output obeys at least one distinctive rule (verified by a test/cassette run).
2. **Hybrid retrieval** works as designed: dense top-20 + lexical top-20 + SQL RRF (k=60), metadata pre-filter, optional rerank, top-5 cited results; RRF correctness is covered by a fixed-corpus test.
3. **Project isolation**: retrieval for project A never returns chunks from project B (automated test covering dense, lexical, and fused paths).
4. **Prompt-injection safety**: a malicious knowledge document cannot cause tool escalation or policy changes (automated test).
5. **MCP tools** run inside agent nodes under the allowlist; non-allowlisted tools are blocked; sensitive tools route through HITL; the `ai_factory` server is read-only.
6. **Embeddings use zero cloud quota**: ingestion and query embedding run locally via `fastembed` (CPU), in the ARQ worker off the API path.
7. Upload validation rejects disallowed types, oversized files, and traversal filenames; Markdown is rendered sanitized (no script execution).
8. Chunk statuses (`queued`/`chunked`/`embedded`/`failed`) are visible in the KB Manager and update after ingestion; deleting a document removes its chunks.
9. All phase tests (`ruff`, `pytest`, `tsc`, `vitest`, Playwright, injection/security tests) pass in CI; contract tests pass against the running API.
10. Golden dataset v1 (curated corpus + 30 queries with expected chunks) exists in the agreed format and is ready for P13 Ragas evaluation.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters `pgvector` HNSW + `tsvector` GIN hybrid search with SQL RRF fusion (`k=60`), prompt-injection/project-isolation RAG security tests, drag-and-drop Knowledge Base Manager UIs, and interactive Retrieval Playgrounds.
- **Developer 2 (Full-Stack Track B)**: Masters structure-aware Markdown chunking with local `fastembed` in ARQ, MCP client/server integration with HITL tool allowlists, source-chunk citation UX, and building golden 30-query retrieval evaluation datasets.

#### Risks and blockers

| Risk | Likelihood / Impact | Mitigation |
| :--- | :--- | :--- |
| `fastembed` model download/ONNX runtime issues on Windows/CPU | Medium / Medium | Model cache baked into image or pre-fetched at setup; batch in ARQ; ~130 MB model + ~0.4 GB runtime budget; fallback note in ADR if runtime incompatible |
| Cross-project leakage via missing filter on one query branch | Low / High | Single retrieval service with mandatory metadata pre-filter in both dense and lexical CTEs; explicit isolation test across all modes |
| Prompt injection through uploaded documents or MCP tool output | Medium / High | Delimit untrusted text, no automatic tool escalation, allowlist + HITL for sensitive tools, injection regression test in CI |
| Golden dataset quality too low for later Ragas eval | Medium / Medium | Cover exact-identifier, paraphrase, and mixed queries; record expected chunks and reference answers; review together at P11-D1-09 |
| MCP SDK/transport churn | Medium / Low | Pin SDK version; implement stdio-first local test server; isolate transport behind the client module; document supported modes |
| pgvector/HNSW query performance or index parameter mistakes | Low / Medium | Small scale expected; HNSW parameters decided in ADR-014; `EXPLAIN` on sample queries; metadata filters indexed with B-tree |
| UI scope creep in playground/registry | Medium / Low | Contract freeze at S-01; de-scope `flashrank` rerank and MCP server side first if time-constrained, never project isolation or injection test |

#### GitHub workflow

- **Phase branch**: `phase/phase-11-rag-mcp` cut from `main` after Phase 10 merge.
- **Feature branches**:
  - Dev 1 (Track A): `feature/knowledge-schema-migration` (P11-D2-01, P11-D1-02), `feature/hybrid-retrieval-rrf` (P11-D1-03), `test/rag-security-injection` (P11-D1-04), `feature/knowledge-routes` (P11-D1-01, P11-D2-08), `feature/kb-manager-ui` (P11-D1-05), `feature/retrieval-playground` (P11-D1-06), `test/kb-e2e-security` (P11-D1-07).
  - Dev 2 (Track B): `feature/kb-ingestion-fastembed` (P11-D2-02), `feature/agent-kb-tool-error-memory` (P11-D2-03), `feature/mcp-client-server` (P11-D2-04), `feature/citations-spec-review` (P11-D2-05), `feature/mcp-registry-ui` (P11-D2-06), `test/golden-retrieval-dataset` (P11-D2-09).
  - Docs: `docs/teaching-agents-standards`, `docs/rag-architecture-as-built`.
- **PR rules**: `est:Nh`/`act:Nh`; < 400 lines excluding lockfiles/generated `openapi.json`; partner approval. The `/knowledge` routes PR (P11-D2-08) is authored by Dev 2 but **must be reviewed and approved by Dev 1** (owner of API conventions/backend).
- **Merge sequence**: features → phase branch daily; S-02 mid-phase checkpoint PR review; S-03 end checkpoint; S-04 demo sign-off; PR `phase/phase-11-rag-mcp` → `main` with merge commit; update `CHANGELOG.md`/`PROJECT_STATUS.md`; then cut `phase/phase-12-observability`.
- **Migration discipline**: any change to the knowledge schema after P11-D1-02 requires a follow-up Alembic revision with an up/down test (never edit an applied migration once merged into the phase branch shared with the partner).

#### Phase completion checklist

- [ ] P11-S-01 contract freeze recorded (knowledge schema/statuses, `/knowledge` routes, playground response, tool result shape, MCP config/call log, dataset manifest) and TS client regenerated.
- [ ] ADR-014 merged (chunking, HNSW/GIN parameters, RRF settings, rerank policy, MCP design/threat model).
- [ ] Alembic migration creates knowledge tables/indexes and passes up/down round-trip test.
- [ ] Chunker + local fastembed ingestion runs in ARQ with dedupe and persisted statuses; error-memory artifacts indexed.
- [ ] Hybrid retrieval implemented (dense top-20 + lexical top-20 + SQL RRF k=60, pre-filters, optional rerank, token-budgeted top-5 cited context) with RRF correctness test.
- [ ] `search_knowledge_base` tool wired into Spec + Engineer agents; retrieval-usage/citation artifacts emitted per run.
- [ ] MCP client (discovery, allowlist, HITL for sensitive tools) and read-only `ai_factory` MCP server implemented and tested.
- [ ] `/knowledge` upload/list/delete/reindex routes implemented with validation, sanitization, and project scoping; TS client regenerated.
- [ ] KB Manager (upload, statuses, chunk preview, delete/reindex), Retrieval Playground (dense/lexical/RRF + deltas + rerank toggle), citations in spec/review cards, and MCP registry UI implemented with Vitest/MSW coverage.
- [ ] Golden retrieval dataset v1 (curated corpus + 30 queries with expected chunks) committed in manifest format for P13.
- [ ] Playwright E2E: upload standard → run → output cites/obeys; upload-security and injection tests green; project isolation test green.
- [ ] Embeddings confirmed local-only (zero cloud quota); fastembed footprint within ~0.4 GB.
- [ ] Partner PRs reviewed; RAG architecture doc updated as-built; user guide merged.
- [ ] Phase branch merged to `main`; retro completed and rebalancing decision logged.

---

### Phase 12 — Observability, Tracing & Performance Monitoring

#### Duration

- **Duration**: 1 week (cumulative weeks 17.5 → 18.5)
- **Branch**: `phase/phase-12-observability`
- **Technologies introduced**: OpenTelemetry SDK + OTLP, OpenInference instrumentors, Arize Phoenix (Compose profile `observability`), `@vercel/otel`, `web-vitals`

#### Objective

Add end-to-end **OpenTelemetry traces** spanning browser → API → ARQ worker → LangGraph node → LLM/tool/sandbox, viewable in **Arize Phoenix** (started only via the `observability` Compose profile), plus in-app per-run latency/provider-health views and frontend performance monitoring (Web Vitals + Playwright perf traces).

#### Why this phase matters

Up to this point debugging relies on structured logs and `llm_call_logs` (present since Phase 2) plus typed events. As the system gains more moving parts (worker queues, parallel worktrees, RAG, MCP), a single user action crosses many processes; a correlated trace is the fastest way to answer "where did this run spend time and why did it fail?" Phoenix is the lightweight OTel-native MVP observability choice ([research/TECHNOLOGY_COMPARISON.md](research/TECHNOLOGY_COMPARISON.md)), and the pluggable OTLP exporter keeps a future Langfuse path open. **Why only 1 week**: the telemetry *data* already exists — `llm_call_logs` since P2, typed events since P4, status transitions since P7 — so this phase mainly adds spans, propagation, and views (27 h planned per developer). Phoenix is introduced late and only under a Compose profile (~0.5–1 GB, `mem_limit: 1g`) so it never competes for RAM with the heavy build phases. Privacy is non-negotiable: a redaction span processor must ensure no secrets appear in span attributes.

#### Prerequisites
- Phase 11 complete: RAG + MCP; traces should cover retrieval and MCP calls too.
- Phase 10 complete: parallel worktrees/`Send` fan-out and ARQ worker jobs to instrument.
- Phase 7 complete: Redis/ARQ worker and `RunEvent` stream.
- Phase 2/5 telemetry data already persisted: `llm_call_logs` (tokens, provider, fallback flags, latency), `runs`, per-node token events.
- P0.1 recursive secret redaction utility available for the span processor.
- [SYSTEM_ARCHITECTURE.md](architecture/SYSTEM_ARCHITECTURE.md), [LLM_GATEWAY_ARCHITECTURE.md](architecture/LLM_GATEWAY_ARCHITECTURE.md), [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) reviewed; Compose profiles from P2/P7 understood.
- [reference/ENVIRONMENT_SETUP.md](reference/ENVIRONMENT_SETUP.md) updated with optional Phoenix profile and memory note (by docs worker/phase PR).

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 12 h Backend/AI + 10 h Frontend/UI)*

**P12-D1-01 — Research browser → backend `traceparent` propagation and Web Vitals collection (R, 2 h)**
- **Task description**: Research how to propagate `traceparent` from the Next.js browser client to the FastAPI backend and how to collect Core Web Vitals; choose implementation details for a 1-week phase.
- **Technical explanation**: Use `@vercel/otel` / OTel web instrumentation in Next.js and inject the W3C `traceparent` header in the existing typed fetch client (`openapi-fetch` middleware). Decide what spans the browser creates (page load, route transition, key user actions like starting a run) without bloating bundles. `web-vitals` reports LCP/CLS/INP/ttfb to a lightweight endpoint or logs locally; avoid third-party analytics. Record decisions and keep the implementation minimal.
- **Expected output**: Short research note (propagation approach, header injection point, Web Vitals reporting target, privacy considerations).
- **Estimated hours**: 2 h
- **Dependencies**: Phase 11 complete; [FRONTEND_ARCHITECTURE.md](architecture/FRONTEND_ARCHITECTURE.md).

**P12-D1-02 — Compose `phoenix` under `observability` profile; pluggable OTLP exporter (I, 2 h)**
- **Task description**: Add the `phoenix` service to `docker-compose.yml` under profile `observability` (memory-limited, localhost-bound, not started by default), and wire a pluggable OTLP exporter configured by environment variables.
- **Technical explanation**: Profiles ensure `docker compose up` before P12 (and normal dev) does not start Phoenix. Pin the Phoenix image tag/digest, set `mem_limit: 1g`, bind to `127.0.0.1`, and persist only optional local data. The exporter is configured via `OTEL_EXPORTER_OTLP_ENDPOINT` (empty = no export) and works with any OTLP-compatible backend. Default off so tests and CI incur no collector dependency.
- **Expected output**: Compose `phoenix` service + `.env.example` entries, exporter setup module with no-op default, and documented commands (`docker compose --profile observability up phoenix`).
- **Estimated hours**: 2 h
- **Dependencies**: P12-D2-01.

**P12-D1-03 — Store `trace_id` on runs/`llm_call_logs`; per-run trace link + latency breakdown API (I, 3 h)**
- **Task description**: Persist the root `trace_id` on runs (and on `llm_call_logs` rows where relevant), and expose a per-run trace link (to Phoenix when configured) plus a latency-breakdown API (e.g. queue wait, node durations, LLM time, sandbox time, total).
- **Technical explanation**: Storing `trace_id` on `runs` lets the UI deep-link to the trace and correlates DB records with telemetry. Add a nullable column via Alembic (safe, no backfill needed). The latency breakdown can be computed from existing run events/node spans or a small aggregation of `llm_call_logs`; return a typed response for the Observability screen. Handle the case where no trace backend is configured (return trace ID + breakdown but no Phoenix URL). Keep queries indexed by `run_id`.
- **Expected output**: Alembic migration for `trace_id` columns, trace-link and latency-breakdown endpoints with OpenAPI schemas, tests with seeded data, and migration up/down check.
- **Estimated hours**: 3 h
- **Dependencies**: P12-D2-02; P2 schema.

**P12-D1-04 — Tests: span attributes (in-memory exporter), redaction processor, overhead measurement (T, 4 h)**
- **Task description**: Write tests for span attributes/hierarchy using an in-memory exporter, tests proving the redaction processor strips secrets from attributes/events, and a measurement that instrumentation overhead stays below 5% of run latency.
- **Technical explanation**: In-memory exporter tests run without Phoenix or network and assert the expected spans exist with parent-child structure and required attributes (provider, tokens, fallback flag, node name, sandbox exit code). Redaction tests inject fake secrets into span attributes and assert they are removed/redacted. Overhead: run a representative cassette run with tracing disabled and enabled (local OTLP or no-op with span creation) and compare latency; record results in the PR. Keep tests deterministic (no wall-clock assertions beyond a generous ratio).
- **Expected output**: Backend test modules for tracing/redaction/overhead, measured overhead figure documented, and CI-safe (no collector required).
- **Estimated hours**: 4 h
- **Dependencies**: P12-D2-02.

**P12-D1-05 — Observability screen: per-run latency waterfall summary, "Open in Phoenix" links, provider health over time (I, 8 h)**
- **Task description**: Build the Observability screen: per-run latency waterfall/summary (from the breakdown API), "Open in Phoenix" deep links when configured, and provider health over time (429s, fallbacks, cooldowns) from `llm_call_logs`.
- **Technical explanation**: The waterfall summarizes phases (queue, plan, per-node, LLM, sandbox, total) using horizontal bars aligned to a timeline; keep it readable and accessible (labels, not color-only). "Open in Phoenix" links are built from the trace ID + Phoenix base URL when available; hide or disable when not configured with an inline hint. Provider health charts (Recharts) show rate-limit/fallback/cooldown frequency and latency trends per provider over a selectable period. Use TanStack Query for these history views; link rows to run detail and trace.
- **Expected output**: `/observability` route with run selector/waterfall, trace deep links, provider health charts, MSW fixtures, and Vitest tests for data transforms.
- **Estimated hours**: 8 h
- **Dependencies**: P12-D1-03 (breakdown/trace API); P9-D2-06 (Recharts patterns).

**P12-D1-06 — Review Dev 2 PRs; observability runbook (D, 2 h)**
- **Task description**: Review Dev 2's backend/frontend OTel instrumentation and 200-node perf PRs and write the observability runbook (how to start Phoenix, what each span shows, how to read a trace, privacy/redaction notes, troubleshooting).
- **Technical explanation**: The runbook is for a developer debugging a failed run: commands to start the profile, where trace links appear, common trace shapes (node retry, fallback, sandbox timeout), and how to correlate `run_id`/`trace_id`. Link ADR-015 and the app Observability screen instead of duplicating.
- **Expected output**: Approved PRs and merged observability runbook linked from docs/README.
- **Estimated hours**: 2 h
- **Dependencies**: P12-D2-03, P12-D1-05, P12-D2-04.

**P12-D1-07 — ⇄ Joint end-to-end trace verification (browser → worker → LLM) (X, 1 h)**
- **Task description**: Pair with Dev 2 to verify one trace spans the browser click → API → ARQ/worker → LangGraph node → LLM (and sandbox) in Phoenix.
- **Technical explanation**: Verify `traceparent` propagation from the browser's typed client through the API, into the ARQ job payload, into node and gateway spans. Debug gaps (missing context in a background task, detached spans without parents) together and fix at the source.
- **Expected output**: One complete end-to-end trace screenshot/link in the verification notes and any propagation fixes merged.
- **Estimated hours**: 1 h
- **Dependencies**: P12-D2-03.

**Developer 1 individual subtotal: 22 h** (2 + 2 + 3 + 4 + 8 + 2 + 1; 12 h BE + 10 h FE)
**Developer 1 total: 27 h** (22 individual + 5 shared)

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 10 h Backend/AI + 12 h Frontend/UI)*

**P12-D2-01 — Research OTel GenAI conventions, OpenInference for LangGraph/LiteLLM, Phoenix footprint; ADR-015 (R, 3 h)**
- **Task description**: Research OpenTelemetry GenAI semantic conventions, OpenInference instrumentation for LangGraph/LiteLLM, and Arize Phoenix's memory/port footprint on the 16 GB laptop; write ADR-015.
- **Technical explanation**: Decide attribute naming (model, provider, token counts, tool name, status), span hierarchy (run → node → LLM/tool/sandbox), context propagation format (`traceparent`/W3C) across HTTP and ARQ jobs, and sampling policy for local use. Confirm Phoenix's `mem_limit: 1g` and port binding to `127.0.0.1`. Decide that the exporter is pluggable (OTLP endpoint env var) so Langfuse or another OTel backend can be swapped later without touching instrumentation. Record redaction requirements: no prompt/completion bodies by default, no secrets/env values, no raw user files.
- **Expected output**: ADR-015 with span schema/attribute list, propagation design (including ARQ job context), Phoenix profile settings, redaction policy, and exporter pluggability.
- **Estimated hours**: 3 h
- **Dependencies**: Phase 11 complete; [SYSTEM_ARCHITECTURE.md](architecture/SYSTEM_ARCHITECTURE.md).

**P12-D2-02 — Instrument FastAPI, ARQ jobs, LangGraph nodes, gateway calls, tools/sandbox; redaction span processor (I, 7 h)**
- **Task description**: Instrument the backend end to end: FastAPI requests, ARQ job enqueue/execute (context propagation over Redis), LangGraph nodes, gateway LLM calls (tokens, provider, `fallback_used`), tool calls, and sandbox runs; add the redaction span processor.
- **Technical explanation**: Create spans around each unit with useful attributes and parent-child links so one run is one trace. Propagate `traceparent` through the job payload/headers when enqueuing ARQ jobs (so worker spans continue the API trace). LLM spans should record model alias, resolved provider/model, token usage, latency, retry/fallback flags — never raw secrets or full prompt text by default. Sandbox spans record command allowlist name, duration, exit code, truncated/scrubbed output size, not raw env. The redaction processor runs before export and recursively strips keys matching secret patterns (reuse P0.1 redactor) as defense in depth. Keep overhead low with short spans and batched export.
- **Expected output**: Instrumentation modules for API/worker/graph/gateway/tools/sandbox, W3C context propagation through ARQ, redaction span processor, unit tests using an in-memory exporter, and a sample trace visible in Phoenix.
- **Estimated hours**: 7 h
- **Dependencies**: P12-D1-02; P0.1 redaction utility; P7-D1-02 ARQ worker; P4 orchestrator.

**P12-D2-03 — Next.js OTel instrumentation + `traceparent` injection in typed client; Web Vitals reporting (I, 4 h)**
- **Task description**: Add Next.js OTel instrumentation (`@vercel/otel`) with an OTLP exporter configurable by env, inject `traceparent` into outgoing API requests from the typed client, and report Web Vitals.
- **Technical explanation**: Instrumentation must be disabled/no-op when no OTLP endpoint is configured (so tests and normal dev are unaffected). In the fetch middleware, generate/continue a trace context per user action and set `traceparent` so API spans join the browser trace. Report Web Vitals via `web-vitals` to a simple backend endpoint or console/telemetry sink kept local; do not send PII or full URLs with query secrets. Verify bundle impact is minimal (dynamic import if needed).
- **Expected output**: `instrumentation.ts` + OTel setup, typed-client middleware injecting `traceparent`, Web Vitals reporter, env docs, and Vitest tests for header injection.
- **Estimated hours**: 4 h
- **Dependencies**: P12-D1-01; P1-D2-06 (typed client).

**P12-D2-04 — Performance: Playwright perf traces for 200-node runs, SSE throughput test, fix hotspots (T, 5 h)**
- **Task description**: Measure frontend performance under load: Playwright performance traces for a synthetic 200-node run, an SSE throughput test (high-rate events), and fix identified hotspots (memoization, batched store updates).
- **Technical explanation**: Generate a 200-node graph and a high-frequency event stream (fixture/cassette), then record traces and measure frame/layout time, long tasks, and memory. Likely hotspots: re-rendering the whole graph per event, store updates triggering broad subscriptions, ELK layout recomputation, and log virtualization. Fix with selector-scoped Zustand subscriptions, `React.memo`, batching event application per animation frame, and stable node identity; keep the graph responsive (target: interactive at 200 nodes). Document before/after numbers.
- **Expected output**: Perf Playwright test/fixture, SSE throughput benchmark note, hotspot fixes with before/after metrics, and regression check in CI (or documented manual command if too heavy for CI).
- **Estimated hours**: 5 h
- **Dependencies**: P4, P10 (graph/lanes components); P9-D2-07 (perf tooling).

**P12-D2-05 — Review Dev 1's instrumentation PR; doc "Debugging a run with traces" (D, 2 h)**
- **Task description**: Review Dev 1's instrumentation PRs from the consumer side and write the user/developer doc "Debugging a run with traces".
- **Technical explanation**: Explain step by step how to take a failed run, find its `trace_id` in the UI, open it in Phoenix, and read the spans to locate the failing node/LLM/fallback/sandbox step; include screenshots or sample trace links and privacy/redaction notes. Link ADR-015 and the runbook.
- **Expected output**: Approved instrumentation PRs and merged "Debugging a run with traces" doc.
- **Estimated hours**: 2 h
- **Dependencies**: P12-D2-02.

**P12-D2-06 — ⇄ Joint end-to-end trace verification (X, 1 h)**
- **Task description**: Pair with Dev 1 to verify the browser → API → ARQ → node → LLM trace in Phoenix and fix propagation gaps.
- **Technical explanation**: Confirm that a click in the UI (e.g. "Start run") produces a browser span that is the parent of API and worker spans. Check CORS/header exposure for `traceparent` and that the trace context survives job enqueue. Record the resulting trace link as evidence.
- **Expected output**: Verified end-to-end trace + screenshot/link in phase notes; fixes merged if gaps found.
- **Estimated hours**: 1 h
- **Dependencies**: P12-D2-02.

**Developer 2 individual subtotal: 22 h** (3 + 7 + 4 + 5 + 2 + 1; 10 h BE + 12 h FE)
**Developer 2 total: 27 h** (22 individual + 5 shared)

#### Shared tasks

- **P12-S-01 — Kickoff & contract freeze (2 h each)**: Freeze the per-run latency breakdown response, trace-link response shape (trace ID + optional Phoenix URL), provider-health aggregation response, OTel attribute naming (`traceparent`/`trace_id` on runs), and any `RunEvent` additions for observability. Record in ADR-015/contract and regenerate the TS client.
- **P12-S-02 — Integration checkpoint (1 h each)**: Verify one trace spans browser click → API → ARQ worker → LangGraph node → LLM in Phoenix; fix propagation issues.
- **P12-S-03 — Demo, retro, and docs (2 h each)**: Demo the Observability screen + Phoenix trace + performance results; update `DEVELOPMENT_JOURNEY.md`, `PROJECT_STATUS.md`, `CHANGELOG.md`, est-vs-actual hours; rebalancing decision for Phase 13.
- **Shared subtotal: 5 h per developer.**

#### Parallel work

- **Developer 1 (Track A — Collector, Tests & Observability UI Slice)** builds the Compose `phoenix` `observability` profile + pluggable OTLP exporter and span/redaction/overhead tests on the backend, paired with browser `traceparent`/Web Vitals research and the Observability screen (latency waterfall, Phoenix links, provider health charts).
- **Developer 2 (Track B — Instrumentation & Perf Slice)** builds ADR-015, full backend OTel instrumentation (FastAPI, ARQ, LangGraph, gateway, sandbox + redaction processor), and `trace_id` storage + latency breakdown API, paired with Next.js OTel/`traceparent` + Web Vitals instrumentation and 200-node Playwright performance/SSE throughput benchmarks.

#### Integration checkpoints

- **IC-1 (P12-S-02, Thu)**: One trace in Phoenix links a browser click → API → ARQ → node → LLM call; the Observability screen shows the run's latency breakdown and a working "Open in Phoenix" link (when the profile is running).
- **Performance checkpoint**: Graph stays interactive at 200 nodes; SSE throughput test passes with the agreed event rate; before/after metrics recorded.
- **Demo gate (S-03)**: Provider health over time shows 429s/fallbacks/cooldowns from real (or cassette-seeded) data; redaction test proves no secrets in spans.

#### Weekly / Day-by-Day Schedule

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Milestone / checkpoint |
| :--- | :--- | :--- | :--- |
| Day 1 | P12-S-01 kickoff; P12-D1-02 Phoenix profile + OTLP exporter; P12-D1-01 research | P12-D2-01 research + ADR-015; P12-S-01 kickoff; P12-D2-03 Next.js OTel + `traceparent` injection starts | Contract frozen; ADR-015; Phoenix profile runs locally |
| Day 2 | redaction span processor; P12-D1-05 Observability screen starts | P12-D2-02 instrumentation: FastAPI + ARQ propagation; P12-D2-03 finish header injection + Web Vitals | API spans and trace context in ARQ job payload |
| Day 3 | P12-D1-05 latency waterfall + provider health charts | P12-D2-02 continue: LangGraph nodes, gateway, tools/sandbox | Run trace visible with node and LLM spans |
| Day 4 | P12-D1-03 trace_id storage + breakdown API; P12-D1-04 span/redaction tests; P12-D1-05 finish + MSW | P12-D2-04 perf traces + SSE throughput | **IC-1 target: S-02 joint end-to-end trace; breakdown API ready** |
| Day 5 | P12-D1-04 overhead measurement; P12-D1-07 joint trace verification; P12-D1-06 runbook + reviews | P12-D2-04 hotspot fixes; P12-D2-06 joint verification; P12-D2-05 review + doc; P12-S-03 demo, retro, docs | **IC passed; phase merged to `main`** |


#### Deliverables

- **Backend**: ADR-015, Compose `phoenix` service under `observability` profile + pluggable OTLP exporter, OTel instrumentation (FastAPI, ARQ, LangGraph nodes, gateway with token/provider/`fallback_used`, tools, sandbox), redaction span processor, `trace_id` persisted on runs/`llm_call_logs`, per-run trace-link + latency-breakdown API, span/redaction/overhead tests, observability runbook.
- **Frontend**: Next.js OTel instrumentation + `traceparent` injection in typed client, Web Vitals reporting, Observability screen (per-run latency waterfall summary, "Open in Phoenix" links, provider health over time), Playwright perf traces for 200-node runs + SSE throughput test and hotspot fixes, "Debugging a run with traces" doc.
- **Docs / architecture**: ADR-015, updated [SYSTEM_ARCHITECTURE.md](architecture/SYSTEM_ARCHITECTURE.md)/[SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) telemetry notes, optional Phoenix instructions in [reference/ENVIRONMENT_SETUP.md](reference/ENVIRONMENT_SETUP.md), `DEVELOPMENT_JOURNEY.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updates.

#### Acceptance criteria

1. A **single trace** links UI action → API → ARQ worker → LangGraph node → LLM call → sandbox (verified in Phoenix and recorded as evidence).
2. **No secrets** appear in span attributes/events (automated test with injected fake secrets passes; recursive redaction in place).
3. Instrumentation **overhead is < 5%** of run latency (measured with a representative cassette run, recorded in the PR/report).
4. Phoenix is **off by default** (only via Compose profile `observability`) and uses **≤ 1 GB** RAM when enabled (`mem_limit: 1g`).
5. The workflow graph remains **responsive at 200 nodes**; SSE throughput test passes with the agreed event rate; hotspot fixes have before/after numbers.
6. Per-run trace link and latency breakdown API work; the Observability screen renders latency waterfall, trace link (or graceful "not configured" hint), and provider health over time (429s, fallbacks, cooldowns).
7. `traceparent` propagates from browser client to API and into the worker job; browser spans join the backend trace.
8. Web Vitals are reported without third-party analytics or PII leakage.
9. All phase tests (`ruff`, `pytest`, `tsc`, `vitest`, Playwright perf test, tracing tests) pass in CI without requiring a collector.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters OpenTelemetry OTLP collector/Phoenix deployment behind opt-in Compose profiles, in-memory span/redaction testing, W3C `traceparent` propagation, and building latency-waterfall Observability screens.
- **Developer 2 (Full-Stack Track B)**: Masters multi-process async OTel instrumentation (FastAPI → ARQ → LangGraph → LLM → sandbox) with secret-redacting span processors, Next.js Web Vitals collection, and profiling 200-node React Flow + SSE performance on integrated graphics.

#### Risks and blockers

| Risk | Likelihood / Impact | Mitigation |
| :--- | :--- | :--- |
| Trace context lost across ARQ job boundary | Medium / Medium | Explicitly serialize `traceparent` into job payload; unit test propagation; joint verification checkpoint |
| Phoenix RAM/startup hurts the laptop | Low / Medium | Compose profile only, `mem_limit: 1g`, localhost bind; default off; document command in runbook |
| Secret leakage via span attributes/prompt content | Medium / High | No prompt/completion bodies by default; reusable recursive redactor as span processor; automated redaction tests in CI |
| Instrumentation slows runs or bloats frontend bundle | Low / Medium | No-op exporter default; batched export; short spans; injection only in typed client; bundle check |
| 200-node/SSE perf work expands | Medium / Low | Time-box to hotspot fixes (selector-scoped store, batching, memoization); de-scope Web Vitals first if time-constrained, never the redaction span processor |
| A week is tight for instrumentation + UI | Medium / Medium | Contract frozen Day 1; history UI built on MSW; tests in-memory; only 1 h joint integration needed |

#### GitHub workflow

- **Phase branch**: `phase/phase-12-observability` cut from `main` after Phase 11 merge.
- **Feature branches**:
  - Dev 1 (Track A): `feature/otel-phoenix-profile` (P12-D2-01, P12-D1-02), `feature/run-trace-breakdown-api` (P12-D1-03), `test/tracing-redaction` (P12-D1-04), `feature/browser-otel-web-vitals` (P12-D1-01, P12-D2-03), `feature/observability-screen` (P12-D1-05).
  - Dev 2 (Track B): `feature/backend-otel-instrumentation` (P12-D2-02), `test/graph-200-node-perf` (P12-D2-04).
  - Docs: `docs/observability-runbook`, `docs/debugging-run-with-traces`.
- **PR rules**: `est:Nh`/`act:Nh`; < 400 lines excluding lockfiles/generated files; partner approval. Since this is a 1-week phase, keep PRs especially small and merge to the phase branch daily; no large weekend batches.
- **Merge sequence**: features → phase branch daily → P12-S-02 dated checkpoint (Thu) → fixes → S-03 demo/retro (Fri) → PR `phase/phase-12-observability` → `main` with merge commit; update `CHANGELOG.md`/`PROJECT_STATUS.md`; cut `phase/phase-13-evaluation`.

#### Phase completion checklist

- [ ] P12-S-01 contract freeze recorded (breakdown API, trace-link shape, provider-health response, attribute naming, `trace_id` fields) and TS client regenerated.
- [ ] ADR-015 merged (OTel conventions, propagation incl. ARQ, Phoenix footprint, redaction policy, pluggable exporter).
- [ ] Compose `phoenix` service under `observability` profile (off by default, `mem_limit: 1g`, localhost-only) and pluggable OTLP exporter implemented.
- [ ] Instrumentation covers FastAPI, ARQ jobs, LangGraph nodes, gateway calls (tokens, provider, `fallback_used`), tools, and sandbox, with W3C context propagation.
- [ ] Redaction span processor implemented and tested (secrets stripped from attributes/events).
- [ ] `trace_id` stored on runs/`llm_call_logs`; trace-link and per-run latency breakdown APIs implemented and tested.
- [ ] Span attribute/in-memory exporter tests, redaction tests, and overhead (< 5%) measurement recorded.
- [ ] Next.js OTel instrumentation + `traceparent` injection in typed client + Web Vitals reporting implemented (no-op without endpoint).
- [ ] Observability screen: per-run latency waterfall summary, "Open in Phoenix" links, provider health over time.
- [ ] 200-node graph responsiveness + SSE throughput test done; hotspots fixed with before/after metrics.
- [ ] End-to-end trace verified across browser → API → ARQ → node → LLM (evidence linked).
- [ ] Partner PRs reviewed; observability runbook and "Debugging a run with traces" docs merged.
- [ ] Phase branch merged to `main`; retro completed and rebalancing decision logged.

---

### Phase 13 — Agent & RAG Evaluation

#### Duration

- **Duration**: 1.5 weeks (cumulative weeks 18.5 → 20.0)
- **Branch**: `phase/phase-13-evaluation`
- **Technologies introduced**: DeepEval, Ragas, benchmark runner, `eval_results` table, GitHub Actions eval workflow (`workflow_dispatch`)

#### Objective

Build a **reproducible 4-layer evaluation** — deterministic sandbox pass@1, DeepEval agent/trajectory metrics, Ragas retrieval metrics, and human review — across the full corpus and multiple providers (Gemini Free, Groq Free, Ollama `qwen2.5-coder:3b`), publish a multi-provider benchmark report, and expose results in an Evaluation Dashboard with regression diffing and CI integration.

#### Why this phase matters

A portfolio-grade agent system must show *measured* quality, not anecdotes. Up to now we have pass/fail evidence per run (from the QA loop) and retrieval tooling; this phase turns that into a rigorous, repeatable benchmark: pass@1, retries, tokens, latency per provider, trajectory faithfulness/validity/tool correctness, and RAG retrieval quality with/without rerank and with/without the Next.js docs in the knowledge base. It also fulfills the "RAG improves full-stack generation" hypothesis with a measurable before/after, which is a strong portfolio result and guides future work. Reproducibility is essential: cached judge verdicts and cassette mode mean the same numbers come out on re-run without burning free-tier quota. The evaluation workflow runs in cassette mode on PRs and live mode via `workflow_dispatch`, keeping CI cheap and quota-safe. `eval_results` persistence makes regressions detectable across commits.

#### Prerequisites
- Phase 12 complete: OpenTelemetry traces to derive trajectory evaluations from (spec faithfulness, plan validity, tool correctness).
- Phase 11 complete: golden retrieval dataset v1 (curated corpus + 30 queries with expected chunks), hybrid retrieval with optional rerank, error-memory/KB.
- Phase 10 complete: full-stack prompts (notes app with UI, inventory dashboard) and Node sandbox verification.
- Phase 5 complete: benchmark prompt corpus v1 (5 FastAPI prompts with expected spec properties).
- Phase 6/8 complete: cassettes (record/replay provider) so deterministic and eval modes work offline; QA verification reports as the deterministic pass source.
- `eval_results` schema agreed at P13-S-01; `llm_call_logs` populated since P2.
- [research/TECHNOLOGY_COMPARISON.md](research/TECHNOLOGY_COMPARISON.md) and [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md) reviewed for DeepEval/Ragas roles; quota limits from [research/FREE_LLM_PROVIDER_RESEARCH.md](research/FREE_LLM_PROVIDER_RESEARCH.md) considered for judge pacing/caching.

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 18 h Backend/AI + 16 h Frontend/UI)*

**P13-D1-01 — Research eval presentation (regression detection, showing variance for small samples) (R, 3 h)**
- **Task description**: Research how to present evaluation results well: regression detection across runs/commits, and honest display of variance for small samples (n=5–7 prompts).
- **Technical explanation**: With small corpora, a single flipped result changes pass@1 by ~14–20 percentage points; the UI should show counts (e.g. 4/5) alongside percentages and handle missing/skipped/rate-limited cases explicitly. Regression detection compares a run against a baseline (previous commit/provider) and highlights per-case changes (fixed/regressed/unchanged) rather than just a headline delta. Consider confidence/ranges qualitatively, not fake precision. Also research compact table and chart patterns suitable for the Evaluation Dashboard.
- **Expected output**: Short research note with presentation rules (counts + percentages, skipped states, baseline diff semantics, variance caveats) shared with Dev 1 and used in the dashboard design.
- **Estimated hours**: 3 h
- **Dependencies**: Phase 12 complete; [design/DESIGN_SYSTEM.md](design/DESIGN_SYSTEM.md); [design/UI_UX_GUIDELINES.md](design/UI_UX_GUIDELINES.md).

**P13-D1-02 — Deterministic benchmark runner over corpus v2: pass@1, retries, tokens, latency per provider with quota-aware pacing (I, 7 h)**
- **Task description**: Build the deterministic benchmark runner over corpus v2 measuring pass@1, retry counts, tokens, and latency per provider (Gemini Free / Groq Free / Ollama 3B), with quota-aware pacing.
- **Technical explanation**: For each corpus case, run the pipeline (in cassette mode for regression, live for authoritative numbers) and record whether the final `VerificationReport` passed (exit code 0 + generated-app checks) as pass@1, plus retries, token totals by provider, and end-to-end latency. Pacing: throttle requests per provider limits, back off on 429, and preferably run providers sequentially or with low concurrency to avoid rate-limit noise; record skipped/rate-limited cases explicitly rather than silently failing. Align corpus cases with Dev 2's corpus v2 hidden acceptance suites and rubric. Include a mode that reuses cached judge verdicts for speed.
- **Expected output**: Benchmark runner module + CLI that executes all suites/corpus cases across the three providers in both modes, outputs a structured results file and DB rows, and a documented command for the authoritative run.
- **Estimated hours**: 7 h
- **Dependencies**: P13-D2-02; P13-D2-07 (corpus v2 acceptance); P9/P10 corpus runs.

**P13-D1-03 — Ragas evals on the golden 30-query set (context precision/recall, faithfulness); rerank on/off comparison (I, 5 h)**
- **Task description**: Implement Ragas evaluation on Dev 2's golden 30-query dataset: context precision, context recall, and faithfulness (answer grounded in retrieved context), with a rerank on/off comparison.
- **Technical explanation**: Run retrieval + (optionally) a generated answer for each of the 30 queries using the golden expected chunks/reference answers. Context precision/recall compare retrieved vs expected chunks; faithfulness checks whether the generated answer is supported by retrieved chunks (or, if no answer generation is desired, use an equivalent groundedness setup). Run the suite twice — `flashrank` rerank disabled and enabled — and store both result sets tagged with the mode. Cache judge verdicts. Keep it quota-safe and optionally runnable with local judge/alias fallback. Report per-query details so the Dashboard can drill down to the Retrieval Playground.
- **Expected output**: Ragas suite adapter, rerank on/off runs persisted in `eval_results`, per-query + aggregate report, tests with fake judge, and a comparison summary (does rerank help precision/recall and at what latency cost).
- **Estimated hours**: 5 h
- **Dependencies**: P13-D2-02; P11-D2-09 (golden dataset); P11-D1-03 (rerank toggle).

**P13-D1-04 — Harness tests (fake judge), reproducibility check in cassette mode (T, 4 h)**
- **Task description**: Write harness tests with a fake judge and a reproducibility check: re-running the benchmark in cassette mode produces identical numbers.
- **Technical explanation**: Fake judges return deterministic verdicts so unit tests do not need network/quota. The reproducibility test runs a fixed cassette-mode benchmark twice (same commit/corpus/trace) and asserts identical pass@1/token/latency aggregates (allowing for explicitly excluded wall-clock unless cassette-timing is fixed; define what is asserted). Test caching: a judge verdict cached from run 1 is reused in run 2. Also test schema persistence, filtering by provider/model/commit, and failure handling for rate-limited cases.
- **Expected output**: Test modules for harness/judges/caching/reproducibility, CI-safe (no live API), and a documented reproducibility verification command.
- **Estimated hours**: 4 h
- **Dependencies**: P13-D1-02.

**P13-D1-05 — Evaluation Dashboard: provider/model benchmark table, pass@1/latency/tokens charts, run-to-run regression diff (I, 9 h)**
- **Task description**: Build the Evaluation Dashboard: a TanStack Table of provider/model benchmark results, charts for pass@1/latency/tokens, and a run-to-run regression diff view.
- **Technical explanation**: The table lists suite/case results by provider and model with pass@1 as counts+percentages, retries, tokens, latency, and commit/baseline selector. Charts use Recharts (bar/line) for per-provider comparisons and trends; accessible with labels/tables fallback. Regression diff selects a baseline `benchmark_run_id` and highlights per-case fixed/regressed/unchanged plus aggregate deltas, with skipped/rate-limited cases clearly marked. Drill-down for RAG metrics links to the Retrieval Playground (P11-D1-06) per P13-D1-03 results. Use TanStack Query for fetching; handle empty states (no benchmark run yet) with the command to run one.
- **Expected output**: `/evaluations` route with benchmark table, charts, run/baseline selectors, regression diff view, MSW fixtures, and Vitest tests for data transforms/diff logic.
- **Estimated hours**: 9 h
- **Dependencies**: P13-D2-02 (results API/schema); P13-S-01; P1-D1-05 design system; P2 TanStack Table patterns.

**P13-D1-06 — Vitest/Playwright for eval screens; report-generator validation (T, 4 h)**
- **Task description**: Add Vitest and Playwright tests for the eval screens and validate the report generator's output against a known fixture.
- **Technical explanation**: Vitest covers table sorting/filtering, pass@1 formatting (counts + percentages), regression-diff classification, and rerank delta logic. Playwright runs against seeded/MSW data to verify the dashboard renders a benchmark run, switches baseline, and drills into a RAG query. Generator validation compares generated Markdown for a fixed dataset against an expected snapshot (stable formatting).
- **Expected output**: Vitest tests for eval components/transforms, Playwright spec for Evaluation Dashboard and RAG drill-down, report-generator snapshot test, all green in CI.
- **Estimated hours**: 4 h
- **Dependencies**: P13-D1-05; P13-D2-04; P13-D2-08.

**P13-D1-07 — Review Dev 2 PRs; evaluation methodology doc (D, 2 h)**
- **Task description**: Review Dev 2's corpus v2, Evaluation Dashboard, eval CI workflow, and report-generator PRs; write the evaluation methodology doc.
- **Technical explanation**: The methodology doc explains the 4 layers, metrics definitions, judge strategy and caching, sample sizes and caveats, provider aliases/models, corpus description, how to reproduce (commands + workflow_dispatch), and how to read results/regressions. Link ADR-016 and the published benchmark report.
- **Expected output**: Approved PRs and merged evaluation methodology doc under `docs/`.
- **Estimated hours**: 2 h
- **Dependencies**: P13-D2-07, P13-D1-05, P13-D2-04, P13-D2-08, P13-D1-06, P13-D2-05.

**Developer 1 individual subtotal: 34 h** (3 + 7 + 5 + 4 + 9 + 4 + 2; 18 h BE + 16 h FE)
**Developer 1 total: 40 h** (34 individual + 6 shared)

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 16 h Backend/AI + 18 h Frontend/UI)*

**P13-D2-01 — Research DeepEval metrics, Ragas metrics, quota-safe LLM judges with cached verdicts; ADR-016 (R, 4 h)**
- **Task description**: Research the DeepEval metrics for agent/trajectory evaluation (task completion, tool correctness, G-Eval) and Ragas metrics for retrieval (context precision/recall, faithfulness), plus a quota-safe design for LLM judges with cached verdicts; write ADR-016.
- **Technical explanation**: Decide which metrics are deterministic (sandbox pass@1) vs judge-based. Judge-based metrics cost LLM calls and are nondeterministic; therefore cache verdicts keyed by (suite, case, prompt/model version, commit) so reruns reuse them, and design pacing against free-tier limits. Choose judge model/alias carefully (e.g. a reasoning alias on cloud, or local fallback) and record the rationale. Define the four layers and their data sources: (1) deterministic sandbox pass@1/retries from QA reports; (2) DeepEval trajectory metrics from traces/artifacts; (3) Ragas on golden retrieval dataset; (4) human review rubric. Specify the statistical framing for small samples (report n, variance/confidence caveats) so the dashboard does not over-claim.
- **Expected output**: ADR-016 (metrics list, judge strategy + caching, pacing, 4-layer model, result schema, reporting caveats, rerank/before-after comparison plan).
- **Estimated hours**: 4 h
- **Dependencies**: Phase 12 complete; [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md); [AGENT_ARCHITECTURE.md](architecture/AGENT_ARCHITECTURE.md).

**P13-D2-02 — `eval_results` migration + `ai_factory/evals/` harness (pluggable suites, provider/model/commit metadata) (I, 5 h)**
- **Task description**: Add the `eval_results` table via Alembic and build the `ai_factory/evals/` harness: pluggable suites, run metadata (provider, model, commit, prompt version, mode), and result persistence.
- **Technical explanation**: The harness should be able to run one suite or all, in cassette or live mode, and write structured rows per case/metric plus an aggregate summary keyed by a `benchmark_run_id`. Schema fields include suite name, case ID, provider, model, pass flag, scores, retries, tokens, latency, commit SHA, timestamps, and arbitrary JSON detail. Keep the harness independent from specific LLM SDKs (use the gateway/replay provider) so tests can run with fake judges. Ensure migrations follow Phase 2 conventions and up/down round-trip.
- **Expected output**: Alembic revision for `eval_results`, harness package with suite registry, CLI/entrypoints, persistence layer, unit tests with a fake suite, and docs/comments on adding a suite.
- **Estimated hours**: 5 h
- **Dependencies**: P13-S-01; P13-D2-01; P2 Alembic setup; P5-D2-04 replay provider.

**P13-D2-03 — DeepEval trajectory evals from traces: spec faithfulness, plan validity, tool correctness (I, 6 h)**
- **Task description**: Implement DeepEval-based trajectory evaluations fed from Phase 12 traces: spec faithfulness to the user prompt, plan validity (DAG sanity, task coverage), and tool correctness (right tools called in order/context).
- **Technical explanation**: Use the OTel trace/artifacts from a run to extract the agent trajectory (prompt → spec → plan → tool calls → verification). Map the three metrics to concrete assertions where possible (deterministic checks) and LLM-judge metrics where needed (G-Eval style), with judge outputs cached. Keep sensitive data out of judge prompts; use redacted traces. DeepEval results are persisted via the harness with the same metadata and can be filtered by provider/model/commit. Make the test suite runnable with a fake judge for CI.
- **Expected output**: DeepEval suite adapter with trajectory extraction from traces/artifacts, 3 metric implementations, cached-judge mechanism, fixture/fake-judge tests, and recorded sample results on cassette runs.
- **Estimated hours**: 6 h
- **Dependencies**: P13-D2-02; Phase 12 traces; P8 artifacts.

**P13-D2-04 — RAG eval view: per-query precision/recall, drill-down to Retrieval Playground (I, 4 h)**
- **Task description**: Build the RAG evaluation view: per-query context precision/recall/faithfulness with rerank on/off comparison and a drill-down link to the Retrieval Playground for any query.
- **Technical explanation**: Show a query table with per-query metrics and aggregate summaries for both rerank modes, highlighting the delta. Selecting a query opens a detail view (or navigates to the playground pre-filled with that query and mode) showing expected chunks vs retrieved chunks. Keep expected-vs-retrieved provenance visible so the numbers are explainable. Handle missing/failed judge results gracefully.
- **Expected output**: RAG eval section on the Evaluation Dashboard (or separate tab) with per-query table, rerank comparison, query detail/drill-down to playground, MSW fixtures, and Vitest tests.
- **Estimated hours**: 4 h
- **Dependencies**: P13-D1-03; P11-D1-06 (playground); P13-D1-05.

**P13-D2-05 — Review Dev 1's Track A PRs (benchmark runner, Ragas, Evaluation Dashboard); publish benchmark report draft in `docs/` (D, 2 h)**
- **Task description**: Review Dev 1's harness/suite/benchmark PRs and publish the benchmark report draft in `docs/`.
- **Technical explanation**: The draft (or final if live run completed) should state the environment and commit, provider/model aliases and dated free-tier caveats, sample size, per-provider pass@1/retries/tokens/latency, DeepEval trajectory results, Ragas results with/without rerank and with/without Next.js docs in the KB, limitations, and reproduction commands. It must clearly separate cassette-mode results from live runs. Link ADR-016, the methodology doc, and the Evaluation Dashboard.
- **Expected output**: Approved eval PRs and merged benchmark report draft in `docs/` linked from README/journey.
- **Estimated hours**: 2 h
- **Dependencies**: P13-D1-02.

**P13-D2-06 — ⇄ Joint benchmark run + results triage (X, 1 h)**
- **Task description**: Run the joint benchmark (cassette and a paced live run) with Dev 2 and triage surprising results together.
- **Technical explanation**: Triage categories: harness bug, corpus/expectation issue, real model regression, provider quota/rate-limit artifact, or environment issue. Agree on what goes into the published report and what needs follow-up. Capture the exact commit SHA and commands used so the numbers are traceable.
- **Expected output**: Jointly verified benchmark results and triage notes; fixes/known-limitations list for the report.
- **Estimated hours**: 1 h
- **Dependencies**: P13-D2-08; P13-D1-02.

**P13-D2-07 — ⇄ Corpus v2: 5 FastAPI + 2 full-stack prompts with hidden acceptance suites and scoring rubric (X, 7 h)**
- **Task description**: Build corpus v2: the 5 FastAPI prompts plus the 2 full-stack prompts, each with a hidden acceptance suite (tests/checks not shown to the agent) and a scoring rubric.
- **Technical explanation**: This is a cross-stack swing task (fixtures/datasets). "Hidden" acceptance means the agent cannot read the checks during generation, so pass@1 measures real spec compliance. For FastAPI prompts, acceptance suites exercise the specified endpoints/tables; for full-stack prompts, they include backend pytest and frontend typecheck/unit checks, possibly e2e-lite assertions. Rubric defines scoring per case (pass/fail gates, partial credit rules for pass@1 reporting) and metadata that the harness consumes. Keep prompts/acceptance aligned with P5 corpus v1 and P10 corpus entries, deduplicating/upgrading rather than creating unrelated prompts. Validate that acceptance suites run deterministically in the sandbox (Python/Node, offline).
- **Expected output**: Corpus v2 directory with 7 prompt entries, hidden acceptance suites, rubric/scoring metadata (YAML/JSON manifest), and validation that suites execute offline in their sandboxes.
- **Estimated hours**: 7 h
- **Dependencies**: P5-D2-08 (corpus v1); P10-D2-07 (full-stack prompts); P13-S-01.

**P13-D2-08 — ⇄ GitHub Actions eval workflow (cassette mode on PR, live via `workflow_dispatch`) + Markdown benchmark report generator (X, 5 h)**
- **Task description**: Add a GitHub Actions evaluation workflow that runs in cassette mode on PRs (fast, deterministic, no quota) and live mode only via manual `workflow_dispatch`, plus a Markdown benchmark report generator from `eval_results`.
- **Technical explanation**: The PR job should run the cassette-mode suite and fail on harness/suite errors — and optionally on defined regression thresholds (clearly documented so it is not noisy). The live job is manual (`workflow_dispatch` with inputs like providers/suites) and uses repository secrets for provider keys, with pacing in the runner. The report generator reads an eval run and writes a Markdown table/summary (counts, percentages, tokens, latency, RAG rerank comparison, commit SHA, date) suitable for committing under `docs/` as the published benchmark report. Keep the generator deterministic and tested.
- **Expected output**: `.github/workflows/eval.yml` (PR cassette job + `workflow_dispatch` live job), report generator script with tests, and a sample generated report artifact.
- **Estimated hours**: 5 h
- **Dependencies**: P13-D1-02; P1-D2-09 (CI foundation).

**Developer 2 individual subtotal: 34 h** (4 + 5 + 6 + 4 + 2 + 1 + 7 + 5; 16 h BE + 18 h FE)
**Developer 2 total: 40 h** (34 individual + 6 shared)

#### Shared tasks

- **P13-S-01 — Kickoff & contract freeze (2 h each)**: Freeze the `eval_results` schema, benchmark run/summary response shapes, provider/model metadata fields, corpus v2 manifest + rubric schema, RAG eval response shape, and regression-diff semantics. Record in contract/ADR-016 and regenerate the TS client.
- **P13-S-02 — Integration checkpoint (2 h each)**: Cassette-mode benchmark is green in CI and populates `eval_results`; the Evaluation Dashboard renders a real (cassette-mode) benchmark run with baseline diff and RAG drill-down.
- **P13-S-03 — Demo, retro, and docs (2 h each)**: Demo the Evaluation Dashboard + published benchmark report; update `DEVELOPMENT_JOURNEY.md`, `PROJECT_STATUS.md`, `CHANGELOG.md`, est-vs-actual hours; rebalancing decision for Phase 14 (security hardening targets the failure modes found here).
- **Shared subtotal: 6 h per developer.**

#### Parallel work

- **Developer 1 (Track A — Benchmark Runner & Eval Dashboard Slice)** builds the deterministic multi-provider benchmark runner, Ragas 30-query evals, and harness reproducibility tests on the backend, paired with eval presentation research, the Evaluation Dashboard (benchmark table, charts, regression diff), and Vitest/Playwright eval tests.
- **Developer 2 (Track B — Harness, Trajectory Evals & CI Slice)** builds ADR-016, the `eval_results` migration + pluggable `ai_factory/evals/` harness, and DeepEval trajectory evals on the backend, paired with Corpus v2 (5 FastAPI + 2 full-stack hidden suites), the RAG Eval view, and the GitHub Actions eval workflow + Markdown report generator.

#### Integration checkpoints

- **IC-1 (P13-S-02, end of week 1)**: Cassette-mode benchmark runs in CI, writes `eval_results`, and the Evaluation Dashboard shows the run with provider/model table, charts, and regression diff; RAG eval drill-down links to the playground.
- **IC-2 (end of week 1.5)**: A paced live benchmark populates the dashboard with Gemini Free / Groq Free / Ollama 3B results; the published report draft holds per-provider pass@1/latency/tokens and the Ragas rerank/Next.js-docs comparisons.
- **Reproducibility gate**: Re-running cassette mode on the same commit yields identical numbers (harness test + documented check).

#### Weekly / Day-by-Day Schedule

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Milestone / checkpoint |
| :--- | :--- | :--- | :--- |
| Day 1 | P13-S-01 kickoff (schema/manifest freeze); P13-D1-01 eval presentation research | P13-D2-01 research + ADR-016; P13-S-01 kickoff; P13-D2-07 corpus v2 starts | Contract frozen; rubric/manifest shape agreed |
| Day 2 | — | P13-D2-02 `eval_results` migration + harness skeleton; P13-D2-07 corpus v2 + hidden acceptance suites | Migration up/down green |
| Day 3 | P13-D1-02 benchmark runner starts; P13-D1-05 Evaluation Dashboard starts | P13-D2-02 finish (pluggable suites, persistence); P13-D2-07 finish | Harness runs a fake suite end to end |
| Day 4 | P13-D1-02 runner + pacing; P13-D1-03 Ragas suite starts; P13-D1-05 table + charts | P13-D2-04 RAG eval view | Corpus v2 suites validated offline |
| Day 5 | P13-D1-03 finish; P13-D1-05 regression diff | P13-D2-03 DeepEval trajectory evals; P13-D2-04 finish; P13-D2-08 eval workflow + report generator starts | **IC-1 target: P13-S-02 cassette benchmark in CI; dashboard shows run** |
| Day 6 | P13-D1-04 harness/reproducibility tests; P13-D1-06 Vitest/Playwright | P13-D2-08 finish | Cassette re-run identical numbers |
| Day 7 | P13-D1-07 reviews/methodology | P13-D2-06 joint benchmark + triage; P13-D2-05 benchmark report draft; eval screen tests; P13-D2-08 workflow_dispatch live run | **IC-2 target: live benchmark + report draft** |
| Day 8 | P13-S-02 fixes; P13-S-03 demo, retro, docs; phase merge | P13-S-02 fixes; P13-S-03 demo, retro, docs | Phase merged to `main` |


#### Deliverables

- **Backend**: ADR-016, `eval_results` migration, `ai_factory/evals/` harness with pluggable suites and metadata, deterministic benchmark runner (pass@1, retries, tokens, latency per provider with quota-aware pacing), DeepEval trajectory suite (spec faithfulness, plan validity, tool correctness) from traces, Ragas suite on the 30-query golden set with rerank on/off comparison, fake-judge tests + reproducibility check, evaluation methodology doc.
- **Frontend**: corpus v2 (5 FastAPI + 2 full-stack prompts with hidden acceptance suites and rubric), Evaluation Dashboard (benchmark table, pass@1/latency/tokens charts, run-to-run regression diff), RAG eval view with drill-down to Retrieval Playground, GitHub Actions eval workflow (PR cassette mode + `workflow_dispatch` live), Markdown benchmark report generator, Vitest/Playwright tests, published benchmark report draft.
- **Docs / architecture**: ADR-016, methodology doc, published benchmark report in `docs/`, `DEVELOPMENT_JOURNEY.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updates.

#### Acceptance criteria

1. A **reproducible benchmark table** compares **Gemini Free vs Groq Free vs Ollama `qwen2.5-coder:3b`** on pass@1, latency, and tokens over corpus v2.
2. **Ragas metrics** are reported with and without rerank and with and without the Next.js docs in the knowledge base; rerank comparison is visible in the RAG eval view.
3. Re-running the benchmark in **cassette mode gives identical numbers** (automated reproducibility check passes in CI).
4. `eval_results` persists per-case and aggregate results with provider, model, commit, and mode metadata; the dashboard can compare a run against a baseline and classify fixed/regressed/unchanged cases.
5. The GitHub Actions eval workflow runs in cassette mode on PRs (no quota, deterministic) and live only via `workflow_dispatch`; PR jobs do not consume provider keys.
6. DeepEval trajectory metrics (spec faithfulness, plan validity, tool correctness) are computed from redacted traces with cached judge verdicts and covered by fake-judge tests.
7. Corpus v2 contains 5 FastAPI + 2 full-stack prompts, each with a hidden acceptance suite and rubric; suites execute offline in the Python/Node sandboxes.
8. Small-sample presentation shows counts alongside percentages and handles skipped/rate-limited cases explicitly.
9. All phase tests (`ruff`, `pytest`, `tsc`, `vitest`, Playwright, report snapshot) pass in CI.
10. The benchmark report draft is published in `docs/` with commit SHA, commands, dated provider caveats, and limitations.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters deterministic multi-provider `pass@1` benchmarking, Ragas retrieval evaluation (precision/recall/faithfulness with rerank comparison), and building regression-aware Evaluation Dashboards.
- **Developer 2 (Full-Stack Track B)**: Masters pluggable evaluation harness design, DeepEval trajectory scoring with cached judges, hidden acceptance corpus authoring, RAG drill-down views, and automated GitHub Actions eval reporting.

#### Risks and blockers

| Risk | Likelihood / Impact | Mitigation |
| :--- | :--- | :--- |
| Judge LLM calls exhaust free-tier quota | Medium / High | Cache verdicts keyed by prompt/model/commit; pace with limits; cassette/fake judge for CI; local alias fallback for judge where feasible |
| Live benchmark too noisy / rate-limited to finish | Medium / Medium | Run providers sequentially with low concurrency; mark skipped cases explicitly; publish both cassette and paced live results with caveats |
| Ragas/DeepEval dependency install or API mismatch | Low / Medium | Pin versions; isolate adapters behind the harness; fake-judge tests don't require the library's network paths; ADR-016 records versions |
| Corpus v2 acceptance suites are flaky or too strict | Medium / Medium | Validate suites offline in sandboxes; compare against corpus v1; rubric defines partial vs pass; allow rubric correction with a logged note |
| Results presentation over-claims with n=5–7 | Medium / Medium | Show counts + percentages + n; regression is per-case; caveats in methodology/report; no confidence claims without support |
| Live workflow secrets misconfigured | Low / Medium | `workflow_dispatch` only; document required secrets; fail fast with clear error; never print keys |
| Scope creep in dashboard (extra metrics) | Medium / Low | Freeze responses at S-01; de-scope rerank comparison only if forced (never the reproducible pass@1 table) |

#### GitHub workflow

- **Phase branch**: `phase/phase-13-evaluation` cut from `main` after Phase 12 merge.
- **Feature branches**:
  - Dev 1 (Track A): `feature/benchmark-runner` (P13-D1-02), `feature/ragas-golden-evals` (P13-D1-03), `test/eval-reproducibility` (P13-D1-04), `feature/eval-presentation-research` (P13-D1-01), `feature/evaluation-dashboard` (P13-D1-05), `test/eval-screens` (P13-D1-06).
  - Dev 2 (Track B): `feature/eval-results-harness` (P13-D2-01, P13-D2-02), `feature/deepeval-trajectory-evals` (P13-D2-03), `test/corpus-v2-acceptance` (P13-D2-07), `feature/rag-eval-view` (P13-D2-04), `chore/eval-workflow-report` (P13-D2-08).
  - Docs: `docs/evaluation-methodology`, `docs/benchmark-report`.
- **PR rules**: `est:Nh`/`act:Nh`; < 400 lines excluding lockfiles/generated files; partner approval. Report generator output changes are reviewed as docs PRs; workflow secret names are never committed (only documentation).
- **Merge sequence**: features → phase branch daily; S-02 checkpoint (cassette benchmark in CI); report draft PR; S-03 demo/retro; PR `phase/phase-13-evaluation` → `main` with merge commit; update `CHANGELOG.md`/`PROJECT_STATUS.md`; cut `phase/phase-14-reliability-security`.
- **Data/artifact discipline**: corpus v2 and golden datasets are versioned in-repo; benchmark run IDs/commit SHAs recorded in reports; never commit API keys or unredacted traces.

#### Phase completion checklist

- [ ] P13-S-01 contract freeze recorded (`eval_results` schema, benchmark/dashboard responses, corpus v2 manifest/rubric, regression-diff semantics) and TS client regenerated.
- [ ] ADR-016 merged (metrics, judge strategy + caching, pacing, 4-layer model, reporting caveats).
- [ ] `eval_results` migration + `ai_factory/evals/` harness with pluggable suites and provider/model/commit metadata.
- [ ] Deterministic benchmark runner over corpus v2 measures pass@1, retries, tokens, latency per provider with quota-aware pacing.
- [ ] DeepEval trajectory evals from redacted traces (spec faithfulness, plan validity, tool correctness) with cached judge verdicts.
- [ ] Ragas evals on 30 golden queries (context precision/recall, faithfulness) with rerank on/off comparison.
- [ ] Fake-judge harness tests and cassette-mode reproducibility check green in CI.
- [ ] Corpus v2 (5 FastAPI + 2 full-stack prompts, hidden acceptance suites, rubric) committed and validated offline.
- [ ] Evaluation Dashboard (provider/model table, pass@1/latency/tokens charts, run-to-run regression diff) and RAG eval view with playground drill-down implemented and tested.
- [ ] GitHub Actions eval workflow: cassette mode on PR, live via `workflow_dispatch`; report generator tested.
- [ ] Benchmark report draft published in `docs/` with commit SHA, commands, caveats, limitations; methodology doc merged.
- [ ] Partner PRs reviewed; est-vs-actual hours recorded; phase merged to `main`; retro completed and rebalancing decision logged.

---

### Phase 14 — Reliability, Security & Production Readiness

#### Duration

- **Duration**: 1.5 weeks (cumulative weeks 20.0 → 21.5)
- **Branch**: `phase/phase-14-reliability-security`
- **Technologies introduced**: Trivy, pip-audit, `pnpm audit`, Next.js CSP / security headers, local API-token auth, Next.js standalone Docker image, Compose `full` profile, `pg_dump` backup scripts

#### Objective

Harden the as-built system for dependable, production-like operation on the laptop: **resilience** (ARQ retries/idempotency, stale-run reaper, graceful shutdown, provider-outage degradation to `LOCAL_ONLY`, quota guardrails), **security** (local API-token auth, rate/size limits, MCP/tool allowlist audit, supply-chain scans, CSP/headers, sanitization audit, dependency-install approval enforcement), **data lifecycle** (checkpoint pruning, workspace cleanup, `pg_dump` backup/restore), **accessibility**, and a **one-command production-like deployment** (`docker compose --profile full up`).

#### Why this phase matters

Phases 1–13 built features; this phase makes failure modes survivable and the system safe to run as a real local product. Hardening comes **after** evaluation (P13) deliberately: the benchmark reveals which failures actually matter (provider outages, rate-limit storms, mid-node worker kills, stale runs), so fixes target real weaknesses instead of hypothetical ones. Baseline security has existed since P0.1 (redaction) and P3 (path jail, sandbox hardening), so nothing unsafe ships before now; P14 closes the remaining gaps: authentication on the local API, CSP and header hygiene for the frontend, offline image vulnerability scans, backups, and chaos tests that prove recovery without data loss. It also delivers the production build path (`Next.js standalone Docker image` + Compose `full` profile: db, redis, api, worker, web, Phoenix optional) that the final demo and anyone evaluating the project will use. The acceptance bar is concrete: chaos scenarios recover without data loss, Trivy reports zero critical CVEs in sandbox images, zero serious axe violations, and the whole `full` profile runs within ~8 GB container memory.

#### Prerequisites
- Phase 13 complete: benchmark results identify failure modes to harden; `v1.0.0` is one phase away.
- Phase 12 complete: tracing available to observe failures/retries; redaction in place.
- Phase 11 complete: RAG + MCP exist and must be in the threat model and allowlist audit.
- Phase 9 complete: dashboard + Low-Power Mode integration point; Phase 8/10 verification runs.
- Phase 7 complete: ARQ/Redis worker and HITL gates (idempotency, retries, reaper build on these).
- Phase 3 complete: sandbox hardening and red-team corpus to regress.
- [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) (STRIDE threat model), [reference/ENVIRONMENT_SETUP.md](reference/ENVIRONMENT_SETUP.md), [design/UI_UX_GUIDELINES.md](design/UI_UX_GUIDELINES.md) (accessibility criteria), [FRONTEND_ARCHITECTURE.md](architecture/FRONTEND_ARCHITECTURE.md) reviewed.
- Hardware note: the `full` profile adds the web container + api/worker/phoenix; target total container memory ≤ ~8 GB within the 16 GB laptop.

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 18 h Backend/AI + 17 h Frontend/UI)*

**P14-D1-01 — Resilience: ARQ retries + idempotency keys, stale-run reaper, graceful shutdown, provider-outage → `LOCAL_ONLY`, per-run quota guardrails (I, 7 h)**
- **Task description**: Implement resilience mechanisms: bounded ARQ job retries with idempotency keys for start/resume, a stale-run reaper, graceful shutdown of API/worker, automatic degradation to `LOCAL_ONLY` on provider outage, and per-run quota guardrails.
- **Technical explanation**: Idempotency: a start/resume job may be delivered twice; key by `run_id` + action + attempt, and make handlers check current run state so duplicates are no-ops. Retries: use ARQ retry settings with backoff for transient infra failures, but never blindly retry a run that is awaiting HITL or cancelled. Stale-run reaper: periodically find runs marked `running` whose worker heartbeat is gone past a threshold and mark them failed/resumable so the UI is honest after crashes. Graceful shutdown: finish/checkpoint current node or release the job cleanly on SIGTERM so LangGraph checkpoints remain resumable. Provider outage: after repeated 429/5xx/timeouts, flip the run (or gateway policy) to `LOCAL_ONLY` when Ollama is available, surfacing a visible event; if not available, fail clearly. Per-run quota guardrails: cap token/retry budgets per run/provider and emit an event when nearing the cap, preventing runaway spend/quota burn.
- **Expected output**: Idempotency keys + state-guarded handlers, ARQ retry policy, stale-run reaper task + tests, graceful shutdown handling, outage→`LOCAL_ONLY` degradation with event, per-run quota guard, and unit/integration tests for each (no data loss).
- **Estimated hours**: 7 h
- **Dependencies**: P14-D2-01; P7-D1-02 ARQ worker; P4 checkpoints; gateway cooldown logic.

**P14-D1-02 — Chaos + security tests: kill worker mid-node, Redis/Postgres restarts, 429 storm, sandbox-escape regression suite (T, 7 h)**
- **Task description**: Write and run chaos and security tests: kill the worker mid-node, restart Redis and Postgres, simulate a 429 storm across providers, and run the sandbox-escape regression suite (including the red-team corpus and Node image).
- **Technical explanation**: Chaos tests should run in a controlled, isolated environment (Compose test profile or dedicated harness) and assert data loss does not occur: after a worker kill, the run can resume from the last checkpoint or is correctly marked; after Redis/Postgres restart, the API/worker reconnects and queued state is consistent; under a 429 storm, cooldown/fallback/`LOCAL_ONLY` degradation engages without crashing or infinite retries. Security regression re-runs all Phase 3 red-team payloads plus sandbox escapes on both images, verifying `--network=none`, path jail, pid/memory limits, and timeout kills. Record results and make the tests repeatable in CI (subset) and by script (full suite).
- **Expected output**: Chaos test suite (worker kill, Redis/Postgres restart, 429 storm) with assertions and evidence, security regression suite covering both sandbox images, CI-friendly subset, and a documented run command for the full chaos suite.
- **Estimated hours**: 7 h
- **Dependencies**: P14-D1-01, P14-D2-03; Phase 3 security tests; Phase 10 Node image.

**P14-D1-03 — Frontend resilience: per-panel error boundaries, SSE disconnect banners, offline state, retry UX, idempotent approval buttons (I, 6 h)**
- **Task description**: Implement frontend resilience: per-panel error boundaries, SSE disconnect/reconnect banners, offline state indication, retry UX, and idempotent approval buttons.
- **Technical explanation**: Wrap independent panels in error boundaries with informative fallbacks and a retry that re-mounts the panel. The SSE hook already reconnects with Last-Event-ID; surface connection state ("reconnecting…", "offline") and recover smoothly on reconnect without duplicate events. Approval/decision buttons must disable while in-flight and be safe to double-click (server idempotency too); show optimistic state with error rollback. For offline state, show a non-blocking banner and disable actions that need the API, with clear messaging.
- **Expected output**: Error boundary component + panel wrapping, connection/offline banner, idempotent action buttons, retry controls, MSW disconnection scenarios, and Vitest/RTL tests.
- **Estimated hours**: 6 h
- **Dependencies**: P14-D2-02; P4-D2-05 SSE hook; P7-D2-04 approval cards.

**P14-D1-04 — Accessibility audit: axe across all screens, keyboard-only walkthrough, WCAG AA contrast; fixes (T, 6 h)**
- **Task description**: Run a full accessibility audit: axe across all screens, a keyboard-only walkthrough, and WCAG AA contrast checks; fix the issues found.
- **Technical explanation**: Expand `@axe-core/playwright` scans to every major screen (dashboard, projects, run detail graph/logs, spec, approvals/inbox, verification/review, knowledge, playground, MCP registry, observability, evaluations, settings, login). Do a real keyboard-only pass: tab order, focus visibility, focus trapping in dialogs, escape/close, no keyboard traps, skip links, accessible names on icon buttons. Check contrast against the design tokens in light/dark themes and against the 4.5:1 requirement; check that reduced motion, graph keyboard operation, and chart/table alternatives work. Fix root causes in shared components rather than per-screen patches; document any accepted exceptions with rationale.
- **Expected output**: Accessibility audit report with before/after axe results, fixed components, keyboard walkthrough notes, and final scan showing zero serious axe violations.
- **Estimated hours**: 6 h
- **Dependencies**: all screens (P1–P11); [design/UI_UX_GUIDELINES.md](design/UI_UX_GUIDELINES.md); [design/DESIGN_SYSTEM.md](design/DESIGN_SYSTEM.md).

**P14-D1-05 — Review Dev 2 PRs; `SECURITY_ARCHITECTURE.md` update (D, 2 h)**
- **Task description**: Review Dev 2's Track B security, supply-chain, CSP/auth, chaos E2E, and System Settings PRs, and update [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) to as-built.
- **Technical explanation**: Verify CSP/headers do not break required functionality, auth token handling in the frontend is safe (no logging/leaking), sanitization audit findings are addressed, and the Compose `full` profile respects memory limits and localhost bindings. Update the security architecture doc with auth, headers, supply-chain scanning, upload sanitization, and residual risks from ADR-017.
- **Expected output**: Approved PRs and updated [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) + linked operations notes.
- **Estimated hours**: 2 h
- **Dependencies**: P14-D1-03, P14-D2-06, P14-D1-07, P14-D1-04, P14-D2-07, P14-D2-08.

**P14-D1-06 — ⇄ Joint verification of the Compose `full` profile (X, 2 h)**
- **Task description**: Pair with Dev 2 to verify `docker compose --profile full up` runs the whole stack (db, redis, api, worker, web; phoenix optional) within the memory budget and passes a smoke run.
- **Technical explanation**: Test from a clean-ish state: bring up the full profile, run migrations, create a project, run a cassette/demo workflow with HITL and verify export, and monitor memory. Check that Phoenix is optional and off by default, ports are localhost-bound, and logs are readable. Fix wiring issues (env vars, healthchecks, depends_on, service names) found during the joint session.
- **Expected output**: `full` profile verified with measured total memory (≤ ~8 GB), smoke-run evidence, and any fixes merged.
- **Estimated hours**: 2 h
- **Dependencies**: P14-D1-07.

**P14-D1-07 — ⇄ Production build: Next.js standalone Dockerfile + Compose `full` profile (db, redis, api, worker, web; phoenix optional) with memory limits (X, 5 h)**
- **Task description**: Build the production path: a Next.js standalone Dockerfile and the Compose `full` profile (db, redis, api, worker, web; Phoenix optional) with memory limits that fit the laptop budget.
- **Technical explanation**: Use `output: 'standalone'` in Next.js and a multi-stage Dockerfile (deps/build/runner) with non-root user, minimal runtime image, and healthcheck. In Compose, add `api`, `worker`, and `web` services wired via env vars, healthchecks and `depends_on` conditions, with `mem_limit` values and localhost port bindings; keep `observability` as a separate profile so `full` doesn't force Phoenix. Ensure the web container can reach the API inside the Compose network and that SSE works through it. Measure total memory with all services up and ensure it stays within ~8 GB container memory. Document commands to build/up/down and the env file.
- **Expected output**: `frontend/Dockerfile` (standalone multi-stage, non-root), Compose `full` profile, env wiring, healthchecks, memory limits, measured memory report, and a short "Production-like local deployment" doc.
- **Estimated hours**: 5 h
- **Dependencies**: P14-S-01; P2/P7 Compose services; P14-D2-03 auth env.

**Developer 1 individual subtotal: 35 h** (7 + 7 + 6 + 6 + 2 + 2 + 5; 18 h BE + 17 h FE)
**Developer 1 total: 41 h** (35 individual + 6 shared)

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 17 h Backend/AI + 18 h Frontend/UI)*

**P14-D2-01 — STRIDE threat-model refresh over the as-built system incl. RAG/MCP; ADR-017 (R, 4 h)**
- **Task description**: Refresh the STRIDE threat model over the system as built, explicitly including RAG ingestion/retrieval and MCP client/server, and record decisions in ADR-017.
- **Technical explanation**: Walk each trust boundary: browser ↔ API, API ↔ worker/Redis, worker ↔ LLM providers, worker ↔ sandbox containers, ingestion ↔ uploaded documents, agent ↔ MCP servers, exports/backups. For each STRIDE category identify threats and existing controls, and list gaps to close in this phase (e.g., unauthenticated local API, rate limits, upload sanitization, MCP allowlist audit, supply chain, log/span leakage). Prioritize by realistic risk on a single-user localhost deployment. Record accepted residual risks with rationale.
- **Expected output**: Updated STRIDE threat model + ADR-017 with prioritized gap list mapped to P14 tasks and accepted residual risks.
- **Estimated hours**: 4 h
- **Dependencies**: Phase 13 complete; [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md); [RAG_ARCHITECTURE.md](architecture/RAG_ARCHITECTURE.md).

**P14-D2-02 — Research CSP with Motion/R3F inline styles; error-boundary strategy (R, 3 h)**
- **Task description**: Research a Next.js Content-Security-Policy compatible with Motion and R3F inline styles/WebGL, and define the frontend error-boundary strategy.
- **Technical explanation**: Strict CSP often conflicts with inline styles/scripts used by animation libraries and Next.js hydration. Determine the practical policy (nonces for scripts if feasible, `style-src` needs, `worker-src`/`connect-src` for SSE/API/OTLP, `img-src`, `frame-ancestors`), test it against the real app in dev/prod, and avoid unsafe workarounds that negate the benefit. Error boundaries: decide granularity (per-panel, per-route, root) so one failing panel (graph, dashboard chart, 3D hub) does not blank the app; define fallback UI and "retry" behavior. Record decisions.
- **Expected output**: Short research note + proposed CSP/header set and error-boundary map (which boundaries wrap which panels).
- **Estimated hours**: 3 h
- **Dependencies**: Phase 13 complete; [FRONTEND_ARCHITECTURE.md](architecture/FRONTEND_ARCHITECTURE.md); [design/ANIMATION_AND_3D_STRATEGY.md](design/ANIMATION_AND_3D_STRATEGY.md).

**P14-D2-03 — Security: local API-token auth, run-creation rate limit, input size limits, MCP/tool allowlist audit, dependency-install approval enforcement test (I, 6 h)**
- **Task description**: Implement local API-token authentication (for API access when enabled), run-creation rate limiting, request input size limits, an MCP/tool allowlist audit, and a test that dependency-install actions require approval.
- **Technical explanation**: Auth is local and simple but real: a token generated/configured via env (e.g. `AI_FACTORY_API_TOKEN`), checked by middleware on `/api/v1` routes except health checks, rejected with 401/`problem+json` when missing/invalid; the frontend sends it via header from the login screen. Rate limit run-creation (per token/IP) to prevent accidental loops; enforce max body/upload sizes at the API boundary with clear 413 responses. Audit every tool/MCP registration path for allowlist enforcement and ensure non-allowlisted tools cannot be invoked by nodes. Dependency installs (pip/pnpm) must require a HITL approval gate and be logged; add a regression test that attempts an install without approval and asserts it is blocked. Document auth enable/disable for local single-user use.
- **Expected output**: Auth middleware + config + tests, rate limiter, size limits, allowlist audit report with fixes, dependency-install approval enforcement test, and short security configuration docs.
- **Estimated hours**: 6 h
- **Dependencies**: P14-D2-01; Phase 7 HITL; Phase 11 MCP allowlist; Phase 3 sandbox command allowlist.

**P14-D2-04 — Supply chain: pip-audit + Trivy scans of sandbox images in CI, pinned image digests (I, 3 h)**
- **Task description**: Add supply-chain scanning: `pip-audit` for Python dependencies and Trivy scans of the sandbox images (Python and Node) in CI, and pin image digests.
- **Technical explanation**: Pin base images and sandbox images by digest for reproducibility. Run Trivy (image scan, severity high/critical) on `ai-factory-sandbox:py312` and `ai-factory-sandbox:node22`, and fail or report clearly on critical CVEs; triage/fix by updating base packages or documenting exceptions with justification/expiry. `pip-audit` runs against the locked Python environment; `pnpm audit` (Dev 2) covers the frontend. Add workflow jobs/steps to the existing CI and keep runtime reasonable with caching.
- **Expected output**: CI jobs/steps for `pip-audit` and Trivy sandbox image scans, pinned digests in Dockerfiles/compose, scan reports, and triage notes for any accepted findings.
- **Estimated hours**: 3 h
- **Dependencies**: P14-D2-01; P1-D2-09 CI; Phase 3/10 Dockerfiles.

**P14-D2-05 — Data lifecycle: checkpoint pruning, workspace cleanup, `pg_dump` backup/restore scripts (I, 4 h)**
- **Task description**: Implement data lifecycle management: pruning old LangGraph checkpoints, cleaning abandoned workspaces/worktrees/sandbox artifacts, and `pg_dump` backup/restore scripts.
- **Technical explanation**: Checkpoints grow forever; add a pruning job/policy that keeps checkpoints for active/recent runs and removes old completed/cancelled ones while preserving the ability to inspect recent runs (define retention). Workspace cleanup removes worktrees/temp dirs from failed/old runs and orphaned directories, with dry-run/list options and safety checks (never delete outside `WORKSPACES_DIR`). Backup scripts use `pg_dump` (custom format or SQL) with a documented restore command, plus include what to back up (DB is source of truth; workspaces optional) and retention guidance. Test restore into a clean database.
- **Expected output**: Checkpoint prune task/script + retention config, workspace/worktree cleanup script/task with safety guards, `pg_dump` backup and restore scripts with docs, and restore verification test evidence.
- **Estimated hours**: 4 h
- **Dependencies**: P14-D2-01; Phase 2 Postgres; Phase 4 `AsyncPostgresSaver`; Phase 10 worktrees.

**P14-D2-06 — Security: CSP + security headers, local-token login screen, Markdown/HTML sanitization audit, `pnpm audit` in CI (I, 6 h)**
- **Task description**: Implement CSP and security headers in Next.js, a local-token login screen, a Markdown/HTML sanitization audit across rendered content, and `pnpm audit` in CI.
- **Technical explanation**: Configure headers (CSP, `X-Content-Type-Options`, `Referrer-Policy`, `X-Frame-Options`/`frame-ancestors`, `Permissions-Policy`, HSTS only if HTTPS) in Next.js config/middleware without breaking SSE, OTLP, or inline Motion/R3F styles (verify in a production build). Add a login screen that captures the local API token, stores it safely (httpOnly cookie via a small route handler or memory/localStorage per ADR decision — document trade-off), and sends it as the auth header via the typed client; handle 401 by redirecting to login. Audit all Markdown/HTML render sites (KB chunks, SKILL.md, review cards, docs) for sanitization (no raw HTML/script, safe link protocols), fix any gaps. Add `pnpm audit` (or equivalent) to CI with sensible severity handling.
- **Expected output**: CSP/header config + tests, login screen + token provider + 401 handling, sanitization audit report with fixes, `pnpm audit` CI step, and docs on local auth.
- **Estimated hours**: 6 h
- **Dependencies**: P14-D2-03; P14-D2-02; P1-D2-06 typed client.

**P14-D2-07 — Chaos E2E from UI: kill worker during run → reconnect → resume; provider outage banner (T, 4 h)**
- **Task description**: Write UI-level chaos E2E tests: kill the worker during a run, verify the UI shows the interrupted state, reconnects, and resumes; simulate a provider outage and verify the degradation banner appears.
- **Technical explanation**: The test controls the worker process/container (stop/start) or uses a test hook to simulate heartbeat loss, then asserts the UI's state transitions: event stream disconnects and reconnects, run status is accurate (no phantom success), resume action works when a resumable checkpoint exists, and no duplicate events render. For provider outage, mock/force 429/5xx from providers and assert cooldown/fallback/`LOCAL_ONLY` messaging appears and the run either continues on the local fallback or reports a clear failure.
- **Expected output**: Playwright chaos specs with helper controls for worker restart and provider fault injection, assertions for recovery/data integrity, and CI-compatible configuration (or documented script for the full chaos E2E).
- **Estimated hours**: 4 h
- **Dependencies**: P14-D1-01; P14-D1-03.

**P14-D2-08 — System Settings: Low-Power Mode (disables 3D + heavy motion), data-retention settings (I, 3 h)**
- **Task description**: Build the System Settings page: Low-Power Mode (disables 3D/hub and heavy motion, uses static fallbacks) and data-retention settings (checkpoint/workspace retention and what deletion does).
- **Technical explanation**: Low-Power Mode persists a user preference that the hub/motion components read (e.g. from a settings store/endpoint) and forces SVG/static fallbacks; toggling it updates the UI immediately and survives reload. Data-retention settings expose the backend retention knobs (e.g. days/counts for checkpoints and old workspaces) via validated inputs, with clear consequences and confirmation; changes persist through the settings API and are respected by the lifecycle jobs/scripts. Include provider/LLM mode visibility if useful, but keep scope to the settings listed.
- **Expected output**: `/settings` route with Low-Power Mode toggle (wired to hub/motion), data-retention controls wired to backend settings, MSW fixtures, and Vitest tests.
- **Estimated hours**: 3 h
- **Dependencies**: P9-D1-03 (hub/fallback); P14-D2-05 (retention backend); P11/P6 settings patterns.

**P14-D2-09 — Review Dev 1's Track A resilience, chaos, production build, and a11y PRs; ops runbook (D, 2 h)**
- **Task description**: Review Dev 1's resilience, auth, supply-chain, and lifecycle PRs from the consumer side, and write the ops runbook's frontend sections.
- **Technical explanation**: The ops runbook should explain how to run the `full` profile, enable auth and sign in, back up/restore the DB, rotate the token, read health signals, recover from a crashed worker or provider outage, run the chaos/security suites, and where logs/traces live. Frontend sections cover CSP/header behavior, login/401 handling, Low-Power Mode, and production build commands.
- **Expected output**: Approved hardening PRs and merged ops runbook (with Dev 1's backend sections and Dev 2's frontend sections).
- **Estimated hours**: 2 h
- **Dependencies**: P14-D1-01.

**Developer 2 individual subtotal: 35 h** (4 + 3 + 6 + 3 + 4 + 6 + 4 + 3 + 2; 17 h BE + 18 h FE)
**Developer 2 total: 41 h** (35 individual + 6 shared)

#### Shared tasks

- **P14-S-01 — Kickoff & contract freeze (2 h each)**: Freeze the settings/retention API shapes, auth configuration contract (token env name, header, 401 behavior), provider-outage/degradation event shape, resilience event additions (stale run, quota warning, outage), and Compose `full` env/ports contract. Record in ADR-017/contract and regenerate the TS client.
- **P14-S-02 — Integration checkpoint (2 h each)**: `docker compose --profile full up` runs the whole stack (migrations applied, auth enabled and working, SSE through web, healthchecks green) within the measured memory budget; auth-enabled browser flow works end to end.
- **P14-S-03 — Demo, retro, and docs (2 h each)**: Demo resilience (chaos) + security posture + `full` profile + a11y results; update `DEVELOPMENT_JOURNEY.md`, `PROJECT_STATUS.md`, `CHANGELOG.md`, est-vs-actual hours; confirm final-phase plan.
- **Shared subtotal: 6 h per developer.**

#### Parallel work

- **Developer 1 (Track A — Resilience, Chaos & Production Build Slice)** builds backend resilience (ARQ retries/idempotency, stale-run reaper, graceful shutdown, `LOCAL_ONLY` degradation, quota guardrails) and chaos/security tests, paired with frontend resilience (error boundaries, SSE disconnect banners, idempotent buttons), Next.js standalone Dockerfile + Compose `full` profile, and full WCAG AA accessibility audit.
- **Developer 2 (Track B — Security, Supply Chain & Hardening Slice)** builds ADR-017 (STRIDE refresh), local API-token auth/rate limits/MCP allowlist audit, `pip-audit`/Trivy CI scans, and checkpoint pruning/`pg_dump` scripts on the backend, paired with CSP/security headers, local-token login, Markdown sanitization + `pnpm audit`, Chaos E2E from UI, and System Settings (Low-Power Mode).

#### Integration checkpoints

- **IC-1 (P14-S-02, end of week 1)**: `docker compose --profile full up` brings up db, redis, api, worker, web (phoenix optional); migrations run; login works with the local token; SSE flows through the web container; measured total container memory ≤ ~8 GB.
- **IC-2 (end of week 1.5)**: Chaos suite passes from both API and UI (worker kill → reconnect/resume with no data loss; Redis/Postgres restart recovery; 429 storm degradation/fallback); Trivy shows zero critical CVEs in sandbox images; sandbox-escape regression passes on both images; zero serious axe violations across screens.
- **Hardening gate**: ADR-017 gap list closed or explicitly accepted with rationale; `SECURITY_ARCHITECTURE.md` updated as-built.

#### Weekly / Day-by-Day Schedule

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Milestone / checkpoint |
| :--- | :--- | :--- | :--- |
| Day 1 | P14-S-01 kickoff (settings/auth/events/Compose contract) | P14-D2-01 STRIDE refresh + ADR-017; P14-S-01 kickoff; P14-D2-02 CSP/error-boundary research | Contract frozen; gap list agreed with owners |
| Day 2 | P14-D1-01 resilience: idempotency keys + retries start; P14-D1-03 error boundaries + connection banners | P14-D2-06 CSP/headers + login screen starts | ADR-017 merged |
| Day 3 | P14-D1-01 continue: reaper, graceful shutdown, `LOCAL_ONLY` degradation, quota guard; P14-D1-07 Dockerfile/Compose `full` starts | P14-D2-06 login/401 handling + sanitization audit + `pnpm audit` | Auth middleware + login working locally |
| Day 4 | P14-D1-07 finish Compose `full`; P14-D1-04 accessibility audit starts | P14-D2-03 auth, rate limits, size limits, allowlist audit, install-approval test | **IC-1 target: P14-S-02 `full` profile up + auth + SSE within memory budget** |
| Day 5 | P14-D1-04 a11y fixes | P14-D2-04 supply-chain scans/pinned digests; P14-D2-05 lifecycle pruning/cleanup/backup-restore starts; P14-D2-08 System Settings (Low-Power, retention) | Trivy/pip-audit in CI; backup/restore tested |
| Day 6 | P14-D1-02 chaos/security tests start; P14-D1-04 finish | P14-D2-05 finish; P14-D2-07 chaos E2E (worker kill, outage banner) | Sandbox escape regression green on both images |
| Day 7 | P14-D1-02 finish (chaos suite, 429 storm); P14-D1-05 reviews/docs | P14-D2-09 reviews/ops runbook; chaos E2E green in CI | **IC-2 target: chaos suite passes API + UI; Trivy zero critical; axe zero serious** |
| Day 8 | P14-D1-06 joint `full` verification; P14-S-02 fixes; P14-S-03 demo, retro, docs; phase merge; P14-D1-06 joint verification | P14-S-02 fixes; P14-S-03 demo, retro, docs | Phase merged to `main`; Phase 15 prep |


#### Deliverables

- **Backend**: ADR-017 + refreshed STRIDE threat model, resilience package (ARQ retries + idempotency keys, stale-run reaper, graceful shutdown, provider-outage → `LOCAL_ONLY` degradation, per-run quota guardrails), local API-token auth + rate limit + input size limits, MCP/tool allowlist audit, dependency-install approval enforcement test, supply-chain CI (`pip-audit`, Trivy on Python/Node sandbox images, pinned digests), data lifecycle (checkpoint pruning, workspace/worktree cleanup, `pg_dump` backup/restore scripts), chaos + security regression test suites, updated [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md).
- **Frontend**: per-panel error boundaries, SSE disconnect/offline banners, retry UX, idempotent approval buttons, CSP/security headers, local-token login screen + token handling, Markdown/HTML sanitization audit + fixes, `pnpm audit` in CI, Next.js standalone Dockerfile + Compose `full` profile with memory limits, accessibility audit + fixes (axe all screens, keyboard walkthrough, WCAG AA contrast), chaos E2E (worker kill → reconnect → resume; provider outage banner), System Settings (Low-Power Mode, data-retention settings), ops runbook frontend sections.
- **Deployment**: one-command `docker compose --profile full up` production-like stack (db, redis, api, worker, web; Phoenix optional) within ~8 GB container memory.
- **Docs**: ADR-017, updated [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md), [reference/ENVIRONMENT_SETUP.md](reference/ENVIRONMENT_SETUP.md) (full profile), ops runbook, accessibility audit report, `DEVELOPMENT_JOURNEY.md`/`PROJECT_STATUS.md`/`CHANGELOG.md` updates.

#### Acceptance criteria

1. All chaos scenarios recover **without data loss**: worker kill mid-node (resume from checkpoint or clean failure state), Redis restart, Postgres restart, and 429 storm (cooldown/fallback/`LOCAL_ONLY` degradation, no infinite retries or duplicate effects).
2. **Trivy reports zero critical CVEs** in the sandbox images (`ai-factory-sandbox:py312`, `ai-factory-sandbox:node22`); `pip-audit`/`pnpm audit` run in CI with triaged output.
3. **Zero serious axe violations** across all screens; keyboard-only walkthrough is possible for core flows; WCAG AA contrast verified; reduced motion respected.
4. The whole **Compose `full` profile** (db, redis, api, worker, web; phoenix optional) runs within **~8 GB** container memory; Phoenix remains off by default.
5. **Unauthenticated API calls are rejected** when auth is enabled (401 with proper error envelope); the frontend login/token flow works and handles 401; rate limits and input size limits return clear errors.
6. Dependency-install attempts without approval are **blocked** (enforced by test); MCP/tool allowlist audit shows no bypass path.
7. Sandbox-escape regression suite passes on both images: path jail, `--network=none`, read-only rootfs, capabilities dropped, pid/memory limits enforced, timeout kill works.
8. Data lifecycle works: checkpoint pruning respects retention, workspace cleanup never deletes outside `WORKSPACES_DIR`, `pg_dump` backup restores into a clean database successfully.
9. Frontend resilience: panel errors are contained, SSE reconnect and offline states are surfaced, approval buttons are idempotent, provider outage banner appears.
10. All phase tests (`ruff`, `pytest`, `tsc`, `vitest`, Playwright including axe + chaos, security suite, contract tests) pass in CI (with the full chaos suite runnable by documented command).

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters multi-service async resilience (idempotency, stale-run reaping, graceful shutdown, chaos testing), frontend error boundaries and reconnect UX, standalone Next.js production containers, and full WCAG 2.1 AA accessibility auditing.
- **Developer 2 (Full-Stack Track B)**: Masters STRIDE threat modeling across RAG/MCP, local API-token auth and rate limiting, `pip-audit`/Trivy/`pnpm audit` supply-chain CI, CSP hardening, `pg_dump` backup/restore, and Low-Power Mode system settings.

#### Risks and blockers

| Risk | Likelihood / Impact | Mitigation |
| :--- | :--- | :--- |
| CSP breaks Motion/R3F/Next.js hydration or SSE/OTLP connections | Medium / Medium | Research-driven policy (P14-D2-02); test in production build; use nonces/hashes where needed; verify SSE/OTLP endpoints are allowed; do not disable CSP wholesale |
| Chaos tests flaky or slow in CI | Medium / Medium | Isolate heavy chaos in a script/Compose test profile; CI runs a deterministic subset; explicit timeouts/retries with assertions on final state, not timing |
| Trivy critical CVEs in base images unfixable quickly | Medium / Medium | Update base image to patched digest; if none exists, document accepted risk with rationale/expiry in ADR-017; never silently ignore criticals |
| `full` profile exceeds memory budget | Medium / Medium | Tune `mem_limit`s (db/redis/api/worker/web); keep Phoenix out of `full`; measure before/after; de-scope order allows cutting local token auth (single-user localhost) — not chaos recovery or Trivy scan |
| Auth token handling introduces UX or security holes | Low / High | Follow ADR decision on token storage; never log the token; test 401 flows; allow disabling auth for local dev with clear docs |
| Accessibility fixes cascade across shared components | Medium / Medium | Start audit early (Day 4); fix shared primitives once; leave time in week 2 for regressions; lock screen scope for final scan |
| A11y/CSP/resilience work + production build exceeds 1.5 weeks | Medium / Medium | Contract frozen Day 1; parallelize scans/audit with builds; use mock/fault injection for E2E; prioritize acceptance criteria over polish |

#### GitHub workflow

- **Phase branch**: `phase/phase-14-reliability-security` cut from `main` after Phase 13 merge.
- **Feature branches**:
  - Dev 1 (Track A): `feature/backend-resilience` (P14-D1-01), `test/chaos-security-regression` (P14-D1-02), `feature/frontend-resilience` (P14-D2-02, P14-D1-03), `feature/production-compose-full` (P14-D1-07), `fix/accessibility-audit` (P14-D1-04).
  - Dev 2 (Track B): `feature/threat-model-refresh` (P14-D2-01), `feature/local-auth-security-limits` (P14-D2-03), `chore/supply-chain-scans` (P14-D2-04), `feature/data-lifecycle-backup` (P14-D2-05), `feature/csp-auth-sanitization` (P14-D2-06), `test/chaos-ui-e2e` (P14-D2-07), `feature/system-settings` (P14-D2-08).
  - Docs: `docs/ops-runbook`, `docs/security-as-built`.
- **PR rules**: `est:Nh`/`act:Nh`; < 400 lines excluding lockfiles/generated files; partner approval. Security-sensitive PRs (auth, CSP, sanitization, allowlist) require explicit security-focused review comment from the partner before merge. No secrets or real tokens in code/tests/fixtures.
- **Merge sequence**: features → phase branch daily; S-02 checkpoint (full profile up + auth); S-03 demo/retro; PR `phase/phase-14-reliability-security` → `main` with merge commit; update `CHANGELOG.md`/`PROJECT_STATUS.md`; cut `phase/phase-15-final-demo-portfolio`.
- **Release hygiene**: note the `full` profile and auth env in the phase PR description; do not change published tags.

#### Phase completion checklist

- [ ] P14-S-01 contract freeze recorded (settings/retention API, auth config, degradation/resilience events, Compose `full` env/ports) and TS client regenerated.
- [ ] ADR-017 + refreshed STRIDE threat model merged (incl. RAG/MCP), gap list closed or accepted with rationale.
- [ ] Resilience: ARQ retries + idempotency keys, stale-run reaper, graceful shutdown, outage→`LOCAL_ONLY` degradation, per-run quota guardrails implemented and tested.
- [ ] Local API-token auth, run-creation rate limit, input size limits, MCP/tool allowlist audit, dependency-install approval enforcement test implemented.
- [ ] Supply chain: `pip-audit` + Trivy scans of Python and Node sandbox images in CI; pinned digests; zero critical CVEs (or accepted exception documented).
- [ ] Data lifecycle: checkpoint pruning, workspace/worktree cleanup with safety guards, `pg_dump` backup/restore verified into a clean DB.
- [ ] Chaos + security suites: worker kill mid-node, Redis/Postgres restarts, 429 storm, sandbox-escape regression on both images — all green.
- [ ] Frontend resilience: per-panel error boundaries, SSE disconnect/offline banners, retry UX, idempotent approval buttons.
- [ ] CSP + security headers working in production build; local-token login screen + 401 handling; sanitization audit fixes; `pnpm audit` in CI.
- [ ] Next.js standalone Dockerfile + Compose `full` profile with memory limits; measured total ≤ ~8 GB; Phoenix optional/off by default.
- [ ] Accessibility audit complete: axe across all screens shows zero serious violations; keyboard-only walkthrough and WCAG AA contrast verified; fixes merged.
- [ ] Chaos E2E from UI passes (worker kill → reconnect/resume; provider outage banner); System Settings (Low-Power Mode, data retention) implemented.
- [ ] Ops runbook and updated [SECURITY_ARCHITECTURE.md](architecture/SECURITY_ARCHITECTURE.md) merged; partner PRs reviewed; est-vs-actual hours recorded.
- [ ] Phase branch merged to `main`; retro completed; Phase 15 kickoff prepared.

---

### Phase 15 — Final Integration, Demonstration & Portfolio

#### Duration

- **Duration**: 1.5 weeks (cumulative weeks 21.5 → 23.0)
- **Branch**: `phase/phase-15-final-demo-portfolio`
- **Technologies introduced**: none. Demo replay mode reuses P5 cassettes and P7 Redis event streams. `v1.0.0` release tag.

#### Objective

Release **`v1.0.0`** with a **quota-free demo replay mode**, final cross-provider benchmarks, as-built documentation and API reference, a technical write-up, a 3–5 minute demo video, and a portfolio case study — so that a fresh clone can be brought to a working demo by following only the docs, demo mode works offline with zero API keys, and either developer can present the whole system end to end.

#### Why this phase matters

The work is only valuable if someone else can understand, run, and evaluate it. This closing phase converts 22 weeks of engineering into durable artifacts: documentation that matches the as-built code, a repeatable demo that does not depend on daily free-tier quota (critical because providers and quotas change), a benchmark report with a defined release commit, and a portfolio narrative that helps the two developers show the project in interviews. It also forces a final bug bash and a clean-machine verification, which catches the "works on my machine" gaps that documentation-only work would miss. No new technologies are introduced on purpose: the last phase should reduce risk, not add it. Acceptance is deliberately strict about reproducibility — a fresh clone, following docs only, reaches the demo; demo mode replays a full run with networking disabled.

#### Prerequisites
- Phase 14 complete: hardened system, `full` Compose profile, auth, resilience, a11y fixes, ops runbook.
- Phase 13 complete: benchmark harness, corpus v2, eval results, report generator.
- Phase 12 complete: traces/observability; Phase 11 RAG/MCP; Phase 10 full-stack + worktrees; Phase 9 MVP UIs; Phase 5 cassettes; Phase 7 Redis event streams.
- Phase 0.1 stabilization report and all architecture docs available for final as-built updates.
- Release checklist/versioning conventions reviewed in [reference/GIT_WORKFLOW.md](reference/GIT_WORKFLOW.md) and [development/CONTRIBUTING.md](development/CONTRIBUTING.md).
- No new external services or accounts; demo mode must work offline with zero API keys (reuse recorded cassettes + Redis event streams).

#### Developer 1 tasks
*(Role: Full-Stack AI Engineer — Track A: 17 h Backend/AI + 17 h Frontend/UI)*

**P15-D1-01 — Final cross-provider benchmark on release candidate; results analysis for portfolio (R, 4 h)**
- **Task description**: Run the final cross-provider benchmark (Gemini Free / Groq Free / Ollama `qwen2.5-coder:3b`) on the release candidate, and analyze results for the technical write-up and portfolio.
- **Technical explanation**: Use the Phase 13 corpus v2, hidden acceptance suites, and harness on the frozen release-candidate commit (same SHA for all providers). Run paced live where quota allows and cassette mode for reproducibility; record pass@1, retries, tokens, latency, DeepEval/Ragas metrics, RAG comparisons (rerank on/off, with/without Next.js docs), and caveats. Analysis should highlight: where cloud and local models diverge, failure categories, cost/quota implications, evidence that RAG/skills/HITL improved outcomes, and limitations. Save the results/report so the write-up cites exact numbers/commit.
- **Expected output**: Final benchmark results persisted + report (generated via P13 generator), analysis notes for the write-up with commit SHA, dated provider caveats, and reproducible commands.
- **Estimated hours**: 4 h
- **Dependencies**: Phase 14 complete; P13 harness/corpus/report generator.

**P15-D1-02 — Demo mode UI: "Watch a recorded run" + guided tour overlay (I, 5 h)**
- **Task description**: Build the demo mode UI: a "Watch a recorded run" entry point and a guided tour overlay that explains the main screens/steps during replay.
- **Technical explanation**: Use the `DEMO_MODE` backend to list recorded runs/scenarios and start replay; the UI should clearly label demo/recorded content (banner/badge) and never require API keys. A guided tour overlay highlights the key regions on each screen (graph, logs, approval card, verification/review, dashboard, observability, evaluations, knowledge base) with short tooltips/popovers, next/back controls, keyboard support, and a "skip tour" option. Keep the overlay dismissible and reduced-motion friendly; ensure it does not block interactions it doesn't need to. If a viewer clicks approve during replay, show the resulting pre-recorded outcome.
- **Expected output**: Demo landing/"Watch a recorded run" UI, guided tour overlay component with steps and a11y support, demo-mode API integration, MSW/fixture tests, and Vitest/Playwright coverage for the replay flow.
- **Estimated hours**: 5 h
- **Dependencies**: P15-D2-02.

**P15-D1-03 — Frontend bug-bash fixes + UI polish (I, 8 h)**
- **Task description**: Spend a focused bug-bash on frontend issues and final UI polish found during integration, demo rehearsal, accessibility follow-up, and clean-machine testing.
- **Technical explanation**: Prioritize demo-blocking defects and broken flows, then layout/state edge cases (empty/loading/error), inconsistent copy, mobile/tablet responsiveness where relevant, and visual polish consistent with the design system. Keep changes low-risk; add tests for fixes where practical. Avoid new features. Track all items with disposition; unresolved items go into known limitations.
- **Expected output**: Merged fix/polish PRs, tests where applicable, final issue disposition list.
- **Estimated hours**: 8 h
- **Dependencies**: P15-S-01 kickoff + joint bug bash.

**P15-D1-04 — Final E2E regression across all screens in demo + live modes; Chromium/Firefox/Edge (T, 4 h)**
- **Task description**: Run the final end-to-end regression across all screens in both demo and live (cassette) modes, including Chromium, Firefox, and Edge where feasible.
- **Technical explanation**: The full regression should cover: shell, projects, run detail (graph/logs), spec approval, verification/review, export, dashboard, 3D hub + fallback, knowledge base, playground, MCP registry, observability, evaluations, settings/login, and demo replay + guided tour. Run in demo mode offline (no API keys) and in live/cassette mode; check cross-browser behavior in Playwright projects for Chromium, Firefox, and Edge (de-scope beyond Chromium only if time-constrained). Fix regressions found, or document as known limitations if non-blocking.
- **Expected output**: Final E2E regression run report (screens × modes × browsers) with pass/fail evidence and fixes merged; CI matrix configured for the supported browsers (or documented).
- **Estimated hours**: 4 h
- **Dependencies**: P15-D1-03.

**P15-D1-05 — As-built architecture docs, ADR index, API reference export (D, 5 h)**
- **Task description**: Update as-built architecture docs, compile an ADR index, and export an API reference from OpenAPI.
- **Technical explanation**: Verify each architecture doc under `docs/architecture/` matches the shipped system (auth, resilience, full profile, RAG/MCP, evals, OTel) and fix drift rather than appending contradictions. Create a single ADR index listing ADR-001…ADR-017/final with status and links. Generate API reference (e.g., from `openapi.json` using a Markdown/HTML generator, or a curated endpoint reference if generator noise is high) and link it from the docs index. Ensure all preserved docs use canonical relative paths per the docs consolidation map (architecture/, design/, reference/, research/, development/).
- **Expected output**: Updated architecture docs, ADR index, exported API reference document, and repaired internal links.
- **Estimated hours**: 5 h
- **Dependencies**: Phase 14 as-built docs; OpenAPI snapshot.

**P15-D1-06 — Technical write-up: gateway resilience, LangGraph HITL, hybrid RAG, eval results (D, 5 h)**
- **Task description**: Write the technical write-up covering gateway resilience, LangGraph orchestration/HITL, hybrid RAG + MCP, skills/repo map, evaluation results, and security/production posture.
- **Technical explanation**: This is the long-form engineering narrative for the portfolio: problem statement and constraints (16 GB laptop, $0 quota target, small local models, CPU-first), architecture decisions and trade-offs (why LangGraph, why Postgres+pgvector, why HITL gates, why hybrid RAG), what was built phase by phase (brief), failure modes and how they are handled, benchmark results with real numbers and caveats (citing P15-D1-01), and lessons learned. Keep it readable and honest; link architecture/ADRs/benchmark report/journey rather than duplicating everything. No over-claims about free-tier terms — use the dated research snapshot.
- **Expected output**: Technical write-up document (Markdown, linked from README/portfolio), reviewed by Dev 2, with accurate numbers and links.
- **Estimated hours**: 5 h
- **Dependencies**: P15-D1-01.

**P15-D1-07 — ⇄ Demo script rehearsal + backend scenario seeding (X, 3 h)**
- **Task description**: Rehearse the final demo script with Dev 2 and prepare/seeded demo scenarios on the backend (demo project, recorded runs, approvals, deterministic artifacts).
- **Technical explanation**: The demo should be repeatable in a fixed sequence within the time limit: show a project, watch a recorded full-stack or FastAPI run replay with graph/logs, pause at an approval gate and make a decision, show verification proof and review card, show export, show dashboard, observability trace, evaluation dashboard, and knowledge base. Seed the backend demo data (via fixtures/scripts/demo mode) so the sequence is deterministic and doesn't depend on live quota; run it end to end in demo mode offline. Capture timing and trim anything that doesn't earn its place.
- **Expected output**: Timed demo script with roles/transitions, seed/demo scenario data, two successful rehearsals (including one offline/demo-mode run), and a list of fixes for P15-D2-03/P15-D1-03.
- **Estimated hours**: 3 h
- **Dependencies**: P15-D2-02.

**Developer 1 individual subtotal: 34 h** (4 + 5 + 8 + 4 + 5 + 5 + 3; 17 h BE + 17 h FE)
**Developer 1 total: 40 h** (34 individual + 6 shared)

#### Developer 2 tasks
*(Role: Full-Stack AI Engineer — Track B: 17 h Backend/AI + 17 h Frontend/UI)*

**P15-D2-01 — Research portfolio case-study structure (what interviewers scan first) (R, 2 h)**
- **Task description**: Research how to structure a portfolio case study and what reviewers/interviewers scan first (headline, problem, architecture diagram, results, demo, code links, lessons).
- **Technical explanation**: Technical portfolio readers skim for: a one-line value statement, a visual (diagram/screenshot/GIF/video), measurable results with context, architecture and key trade-offs, evidence of engineering rigor (tests, evals, security, observability), and links to code/docs. Identify a clear narrative arc and length for the case-study page and where it should live (README-adjacent page in docs/ or repo root `docs/`). Note accessibility and async-loading concerns for media.
- **Expected output**: Short research note with the chosen case-study outline/sections and media plan (what visuals/diagrams/screenshots are needed).
- **Estimated hours**: 2 h
- **Dependencies**: Phase 14 complete.

**P15-D2-02 — Demo replay mode backend (`DEMO_MODE`): replay recorded run events + artifacts with zero LLM quota (I, 5 h)**
- **Task description**: Implement backend `DEMO_MODE` that replays recorded run events (from Phase 5 cassettes/recorded runs and Phase 7 Redis event streams) and artifacts with zero LLM quota.
- **Technical explanation**: Demo mode should let a viewer start or select a recorded run and watch the real UI stream events, see artifacts (spec, plan, verification, review card), and walk through gates as if a live run were happening — without calling providers or needing API keys. Design: load recorded event streams (ordered with timings/cassette metadata) and publish them to the existing SSE channel/event bus (reuse Redis stream mechanism where available), replay artifacts from stored/recorded files, optionally compress timings for demo pacing, and clearly mark runs as "recorded/demo" in the API/UI. Store recordings in a stable repo/fixture location with a manifest (prompt, run type, duration, artifacts). Handle approval gates by replaying a pre-approved decision or allowing the viewer to click approve which resumes replay deterministically. Must work with networking disabled and zero provider env vars; must not write fake data into production tables in a way that corrupts real analytics (scope by demo project/flag).
- **Expected output**: `DEMO_MODE` backend implementation, recording loader + manifest, replay publisher over existing SSE/event mechanism, seeded demo scenarios, tests proving a full replay works offline with zero provider calls, and docs for adding recordings.
- **Estimated hours**: 5 h
- **Dependencies**: P5-D2-04 (cassettes/replay provider); P7-D1-03 (Redis event streams); Phase 14.

**P15-D2-03 — Backend bug-bash fixes (I, 8 h)**
- **Task description**: Spend a focused bug-bash on backend issues found during final integration, demo rehearsal, benchmark runs, and clean-machine testing.
- **Technical explanation**: Triage issues by severity: blockers for the demo/clean setup first; then data correctness and error handling; then polish. Fix root causes, add regression tests for each fix, and avoid feature additions or refactors that risk regressions. Keep a running list from P15-S-01 (joint bug bash) and the clean-machine run (P15-D2-04). Anything not fixed must be documented as a known limitation in the release notes.
- **Expected output**: Merged fix PRs with regression tests, issue list with disposition per item, and updated known-limitations notes.
- **Estimated hours**: 8 h
- **Dependencies**: P15-S-01 kickoff + joint bug bash.

**P15-D2-04 — Release verification: clean-machine setup from docs (fresh clone → `uv sync` → compose up), full suites (T, 4 h)**
- **Task description**: Verify the release from a clean machine state: fresh clone, follow only the docs (`uv sync`, `pnpm install`, compose up, migrations, etc.), and run the full test suites.
- **Technical explanation**: Clean-machine verification catches hidden local state, undocumented env vars, missing migrations, or stale caches. Use a fresh clone directory (and ideally a clean Docker volume state / cleared caches) and follow [reference/ENVIRONMENT_SETUP.md](reference/ENVIRONMENT_SETUP.md) + README literally; log every missing/incorrect instruction. Run backend and frontend test suites, contract/security suites, and the demo flow in replay mode. Fix docs/code blockers, and re-verify. This is the acceptance gate for "a fresh clone reaches a working demo by following only the docs".
- **Expected output**: Clean-machine verification log (steps, outcomes, issues found/fixed), updated setup docs, and evidence of all suites green.
- **Estimated hours**: 4 h
- **Dependencies**: P15-D2-03.

**P15-D2-05 — README overhaul (screenshots/GIFs), diagram refresh, user guide (D, 5 h)**
- **Task description**: Overhaul the README with screenshots/GIFs, refresh diagrams, and finalize the user guide.
- **Technical explanation**: README should lead with the value proposition, a couple of strong visuals (dashboard/3D hub with fallback, run graph/logs, review card, evaluation results), quickstart pointing only to validated setup docs, architecture overview/diagram, feature/status summary, links to the technical write-up, case study, benchmark report, docs index, and limitations. Refresh diagrams (system overview, agent workflow, DB ERD, gateway flow) so they match the as-built system, especially the `full` profile, RAG/MCP, evals, observability. The user guide bundles the per-phase guides with a coherent flow and table of contents. Keep canonical links and remove stale master-doc-first navigation.
- **Expected output**: Rewritten README with visuals, updated diagrams under `docs/diagrams/`, and finalized user guide/table of contents with working links.
- **Estimated hours**: 5 h
- **Dependencies**: Phase 14 as-built; P9/P11 user guides; P15-D1-02 for demo visuals.

**P15-D2-06 — Demo video (3–5 min): script, record, edit; portfolio case-study page (D, 6 h)**
- **Task description**: Produce a 3–5 minute demo video (script, record, edit) and write the portfolio case-study page.
- **Technical explanation**: The video should follow the demo script: quick problem framing → create/select project → replay/live run showing graph/logs → HITL approval → verification proof/review card → export → dashboard/observability/evaluations → knowledge base/RAG citation → wrap-up with results. Record at readable resolution, add captions and a clear pacing; avoid live-quota dependence by recording the demo/replay mode (or a successful prepared live run). The case-study page follows the P15-D2-01 outline: headline, problem/constraints, architecture with diagram, key engineering decisions/trade-offs, measured results (benchmark pass@1/evals/RAG comparisons), demo video/GIFs, links to code/docs/technical write-up, and lessons learned. Keep claims accurate and dated where provider limits are concerned.
- **Expected output**: Final demo video (3–5 min, with captions) hosted/linked appropriately and a portfolio case-study page (Markdown/HTML) linked from README.
- **Estimated hours**: 6 h
- **Dependencies**: P15-D1-02; P15-D1-01/P15-D1-06 results.

**P15-D2-07 — ⇄ Demo rehearsal; release notes + `v1.0.0` tag checklist (X, 4 h)**
- **Task description**: Rehearse the demo with Dev 1 and finalize release notes + the `v1.0.0` tag checklist.
- **Technical explanation**: Release notes summarize what `v1.0.0` includes, how to run it (fresh clone → `uv sync`/`pnpm install` → compose profile), known limitations, benchmark highlights, and where the docs/demo live. The tag checklist verifies: CI green on `main`, all acceptance suites pass, docs/links valid, demo mode works offline, clean-machine verification done, changelog updated, version/tag created (`v1.0.0`), README/case-study links live, and both developers can present. Run at least two full rehearsals, including one timed offline rehearsal in demo mode, and fix blockers via P15-D2-03/P15-D1-03.
- **Expected output**: Final demo script + rehearsal notes (two runs), release notes, completed `v1.0.0` tag checklist, and the tag/release created after sign-off.
- **Estimated hours**: 4 h
- **Dependencies**: P15-D1-04.

**Developer 2 individual subtotal: 34 h** (2 + 5 + 8 + 4 + 5 + 6 + 4; 17 h BE + 17 h FE)
**Developer 2 total: 40 h** (34 individual + 6 shared)

#### Shared tasks

- **P15-S-01 — Kickoff + joint bug bash (2 h each)**: Kick off the final phase; run a joint bug bash across demo flows and previously deferred items; ticketed priorities (demo blockers → correctness → polish) and assign. Freeze the list of scope for `v1.0.0` — anything not fixed becomes a known limitation.
- **P15-S-02 — Integration / release-candidate checkpoint (2 h each)**: Both developers verify the demo flow end to end in demo mode offline, review the release-candidate docs, and sign off RC (commit SHA). Confirm clean-machine verification evidence and CI green.
- **P15-S-03 — Final demo + project retrospective (2 h each)**: Deliver the final demo; retrospective covering what worked, what did not, est-vs-actual hours per phase, and lessons learned; update `DEVELOPMENT_JOURNEY.md` status, `PROJECT_STATUS.md`, `CHANGELOG.md`; confirm the `v1.0.0` tag was cut.
- **Shared subtotal: 6 h per developer.**

#### Parallel work

- **Developer 1 (Track A — Benchmarks, Demo UI & E2E Polish Slice)** runs the final cross-provider release benchmark, authors as-built architecture docs/ADR index and the deep-dive technical write-up, and leads the Demo Mode UI + guided tour, frontend bug-bash/UI polish, and cross-browser E2E regression.
- **Developer 2 (Track B — Demo Backend, Clean-Machine & Launch Slice)** builds the zero-quota `DEMO_MODE` replay backend, leads backend bug-bash fixes and clean-machine release verification, and produces the README overhaul, 3–5 min demo video + portfolio case study, and `v1.0.0` release notes/tag checklist.

#### Integration checkpoints

- **IC-1 (P15-S-02, early week 2)**: Demo mode replays a full run with networking disabled and zero API keys; guided tour works; RC sign-off by both developers (recorded commit SHA).
- **IC-2 (end of phase, release gate)**: Fresh clone reaches working demo following docs only; all CI suites green on the RC/`main`; release notes, README, case study, technical write-up, and video exist and link correctly; `v1.0.0` tag created and checklist complete.
- **Final demo (P15-S-03)**: Both developers present/answer questions; retrospective completed.

#### Weekly / Day-by-Day Schedule

| Day | Developer 1 (Full-Stack Track A) | Developer 2 (Full-Stack Track B) | Milestone / checkpoint |
| :--- | :--- | :--- | :--- |
| Day 1 | P15-S-01 kickoff + joint bug bash; P15-D1-01 final benchmark starts | P15-S-01 kickoff + joint bug bash; P15-D2-01 portfolio research | Scope frozen; bug list prioritized |
| Day 2 | P15-D1-01 finish + analysis; P15-D1-02 demo mode UI + tour starts | P15-D2-02 `DEMO_MODE` backend starts; P15-D2-05 README/diagrams starts | Benchmark results saved; demo recordings manifest drafted |
| Day 3 | P15-D1-02 finish; P15-D1-03 frontend bug-bash/polish starts | P15-D2-02 finish + offline test; P15-D2-03 backend bug-bash starts | `DEMO_MODE` replays a run offline |
| Day 4 | P15-D1-05 as-built docs/ADR index/API reference; P15-D1-03 continues | P15-D2-03 continues; P15-D2-05 README + diagrams + guide | API reference exported; demo UI usable |
| Day 5 | P15-D1-05 finish; P15-D1-06 technical write-up starts | P15-D2-05 finish; P15-D2-06 video script + case study draft | Docs aligned to as-built; write-up draft |
| Day 6 | P15-D1-06 finish; P15-D1-04 final E2E regression starts | P15-D2-04 clean-machine verification starts; P15-D2-06 record/edit video | **IC-1 target: P15-S-02 demo-mode offline replay + RC sign-off** |
| Day 7 | P15-D1-07 demo rehearsal + seeding; P15-D1-04 finish (modes/browsers) | P15-D2-04 finish + fixes; P15-D2-07 rehearsal + release notes/checklist | Clean-machine pass; cross-browser results; rehearsal 1 |
| Day 8 | P15-S-02 RC finalize; P15-S-03 final demo + retro; tag `v1.0.0`; P15-D1-03 residual fixes | P15-D2-03/P15-D2-04 residual fixes; P15-D2-07 rehearsal 2 + release notes; P15-S-02 RC finalize; P15-S-03 final demo + retro | **Final release gate: all suites green; `v1.0.0` tagged** |


#### Deliverables

- **Backend**: final cross-provider benchmark results + analysis, `DEMO_MODE` replay backend (recorded events/artifacts, zero quota, offline), backend bug-bash fixes with regression tests, as-built architecture docs, ADR index, exported API reference, technical write-up, clean-machine verification log, demo scenario seeding.
- **Frontend**: demo mode UI ("Watch a recorded run") + guided tour overlay, frontend bug-bash/polish fixes, README overhaul with screenshots/GIFs, refreshed diagrams, finalized user guide, 3–5 min demo video with captions, portfolio case-study page, final E2E regression report across demo + live modes and browsers, release notes + `v1.0.0` tag checklist.
- **Release**: `v1.0.0` tag on `main` with all CI suites green, fresh-clone docs path verified, demo mode offline verified, updated `CHANGELOG.md`/`PROJECT_STATUS.md`/`DEVELOPMENT_JOURNEY.md`.

#### Acceptance criteria

1. A **fresh clone** reaches a working demo by following **only the docs** (clean-machine verification log with commands and outcomes).
2. **Demo mode works offline** with **zero API keys** and networking disabled: a full recorded run replays with events, artifacts, approvals, and clear demo labeling.
3. All **CI suites are green** on the release candidate/`main`: backend, frontend, contract, security, accessibility, E2E (demo + live/cassette), chaos subset.
4. **Both developers can each present the whole system end to end** (demonstrated in the final demo/rehearsals).
5. Final benchmark report compares providers with repository commit SHA, commands, and dated caveats; results are reproducible in cassette mode.
6. Technical write-up, as-built architecture docs, ADR index, and API reference are complete, accurate, and linked from README/portfolio.
7. README, user guide, and diagrams match the as-built system; all internal links resolve; demo video (3–5 min) and portfolio case-study page are published/linked.
8. Release notes and the `v1.0.0` tag checklist are complete; `v1.0.0` tag is created on `main` and `CHANGELOG.md` reflects the release.
9. Known limitations are documented honestly (no over-claims about free-tier limits or unverified features).
10. No new technologies or unplanned features were introduced in this phase; all changes reduce risk or document the system.

#### Learning outcomes

- **Developer 1 (Full-Stack Track A)**: Masters release-candidate cross-provider benchmarking, as-built architecture/ADR documentation, deep technical writing, interactive Demo Mode + guided-tour UX, and cross-browser E2E release verification.
- **Developer 2 (Full-Stack Track B)**: Masters zero-quota deterministic `DEMO_MODE` replay backends, clean-machine reproducibility testing, developer-first README/diagram presentation, demo video production, and `v1.0.0` portfolio case-study packaging.

#### Risks and blockers

| Risk | Likelihood / Impact | Mitigation |
| :--- | :--- | :--- |
| Final benchmark blocked by free-tier quota or provider changes | Medium / Medium | Prioritize cassette-mode reproducible results; run paced live where possible; use dated caveats in reports; never make the demo depend on live quota |
| Demo mode needs recordings whose formats drifted from current events/artifacts | Medium / Medium | Freeze replay schema early; validate recordings in `DEMO_MODE` tests; record fresh demo runs on the RC if needed; store manifest + version |
| Bug bash finds more than 8 h of blockers | Medium / High | Triage by demo/release impact; fix blockers, document the rest as known limitations; use shared bug bash to parallelize backend/frontend |
| Clean-machine verification fails near the end | Medium / High | Run it on Day 5–6, not Day 8; fix setup docs/code immediately; re-run from a fresh clone; make setup the first thing docs validate |
| Docs/links/media creation eats the phase | Medium / Medium | Use the frozen outlines (P15-D2-01) and reuse phase guides; video time-boxed to 3–5 min; no new features during doc work |
| Cross-browser E2E reveals browser-specific issues | Medium / Low | Chromium first; fix serious issues; de-scope browsers beyond Chromium if time-constrained, never demo mode |
| One presenter unavailable for final demo | Low / Medium | Two rehearsals with recorded fallback; demo mode lets either developer run the same script |

#### GitHub workflow

- **Phase branch**: `phase/phase-15-final-demo-portfolio` cut from `main` after Phase 14 merge.
- **Feature branches**:
  - Dev 1 (Track A): `docs/final-benchmark` (P15-D1-01), `docs/as-built-adr-index-api-reference` (P15-D1-05), `docs/technical-writeup` (P15-D1-06), `feature/demo-tour-ui` (P15-D1-02), `fix/frontend-bugbash-polish` (P15-D1-03), `test/final-e2e-regression` (P15-D1-04).
  - Dev 2 (Track B): `feature/demo-replay-mode` (P15-D2-02), `fix/backend-bugbash` (P15-D2-03), `test/clean-machine-release-verification` (P15-D2-04), `docs/portfolio-structure` (P15-D2-01), `docs/readme-diagrams-user-guide` (P15-D2-05), `docs/demo-video-case-study` (P15-D2-06).
  - Release: `chore/release-notes-v1.0.0` (P15-D2-07 checklist + notes).
- **PR rules**: `est:Nh`/`act:Nh`; < 400 lines excluding lockfiles/generated files; partner approval. Media files (video/GIFs) are committed/linked per repo size policy; prefer optimized sizes or linked releases. All docs PRs checked for canonical links.
- **Merge sequence**: features → phase branch → P15-S-02 RC fix PRs → final docs/media PRs → P15-S-03 sign-off → PR `phase/phase-15-final-demo-portfolio` → `main` with merge commit → create annotated tag **`v1.0.0`** on `main` (after checklist complete) → GitHub release with notes; update `CHANGELOG.md`, `PROJECT_STATUS.md`, `DEVELOPMENT_JOURNEY.md`. No direct commits to `main`; `v1.0.0` marks the completed journey.
- **Post-release**: no `phase/phase-16-...`; future work starts from `main` in new `feature/`/`fix/` branches under normal PR rules.

#### Phase completion checklist

- [ ] P15-S-01 kickoff + joint bug bash completed; scope frozen; bug list prioritized with owners.
- [ ] Final cross-provider benchmark on the RC commit finished; results saved; analysis notes written with dated caveats.
- [ ] `DEMO_MODE` backend implemented and tested offline (zero provider calls/keys); recording loader + manifest + seeded scenarios.
- [ ] Demo mode UI ("Watch a recorded run") + guided tour implemented; demo labeling visible; works with networking disabled.
- [ ] Backend and frontend bug-bash fixes merged with tests; unresolved items documented as known limitations.
- [ ] As-built architecture docs updated; ADR index compiled; API reference exported; internal links repaired.
- [ ] Technical write-up merged with accurate benchmark numbers and links.
- [ ] Clean-machine verification performed from a fresh clone following docs only; issues fixed; log recorded.
- [ ] README overhauled with screenshots/GIFs; diagrams refreshed; user guide finalized; canonical links checked.
- [ ] Demo video (3–5 min, captions) and portfolio case-study page completed and linked.
- [ ] Final E2E regression across all screens in demo + live (cassette) modes and supported browsers; report recorded; fixes merged.
- [ ] Demo rehearsed at least twice (one offline in demo mode); both developers can present the whole system.
- [ ] Release notes + `v1.0.0` tag checklist complete; all CI suites green on `main`.
- [ ] P15-S-02 RC sign-off and P15-S-03 final demo + retrospective completed; `DEVELOPMENT_JOURNEY.md`, `PROJECT_STATUS.md`, `CHANGELOG.md` updated.
- [ ] Phase branch merged to `main`; annotated tag `v1.0.0` created; release published.

---

## 8. Cumulative Two-Developer Workload Balance Audit

This audit covers **all 15 future phases** (Phases 1–15). Values match the verified phase task tables in Sections 6 and 7 (every subtotal equals the sum of its individual and shared task rows). Shared hours count once for each developer.

### Phase-by-phase balance table

| Phase | Weeks | Shared (each) | Dev 1 individual | Dev 2 individual | **Dev 1 total** | **Dev 2 total** | Delta (D1 − D2) | Variance (totals) | Variance (individual only) |
| :--- | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P1 — API + Frontend Foundation | 1.5 | 6 | 34 | 34 | **40** | **40** | 0 | 0.0% | 0.0% |
| P2 — Database Architecture & Persistence | 1.5 | 6 | 34 | 34 | **40** | **40** | 0 | 0.0% | 0.0% |
| P3 — Secure File Ops & Docker Sandbox | 1.5 | 6 | 35 | 34 | **41** | **40** | +1 | 2.4% | 2.9% |
| P4 — LangGraph Foundation & SSE | 1.5 | 6 | 34 | 35 | **40** | **41** | −1 | 2.4% | 2.9% |
| P5 — Agent Roles & Task Delegation | 1.5 | 6 | 35 | 34 | **41** | **40** | +1 | 2.4% | 2.9% |
| P6 — SKILL.md & Repo Map | 1.5 | 6 | 34 | 35 | **40** | **41** | −1 | 2.4% | 2.9% |
| P7 — HITL & Workflow Control | 1.5 | 6 | 35 | 34 | **41** | **40** | +1 | 2.4% | 2.9% |
| P8 — QA, Self-Correction & Code Review | 1.5 | 6 | 34 | 35 | **40** | **41** | −1 | 2.4% | 2.9% |
| P9 — FastAPI Generation E2E & MVP 🏁 | 1.5 | 6 | 34 | 35 | **40** | **41** | −1 | 2.4% | 2.9% |
| P10 — Full-Stack & Parallel Worktrees | 2.0 | 8 | 46 | 46 | **54** | **54** | 0 | 0.0% | 0.0% |
| P11 — RAG Knowledge Base & MCP | 2.0 | 8 | 46 | 46 | **54** | **54** | 0 | 0.0% | 0.0% |
| P12 — Observability & Performance | 1.0 | 5 | 22 | 22 | **27** | **27** | 0 | 0.0% | 0.0% |
| P13 — Agent & RAG Evaluation | 1.5 | 6 | 34 | 34 | **40** | **40** | 0 | 0.0% | 0.0% |
| P14 — Reliability, Security & Readiness | 1.5 | 6 | 35 | 35 | **41** | **41** | 0 | 0.0% | 0.0% |
| P15 — Final Integration, Demo & Portfolio | 1.5 | 6 | 34 | 34 | **40** | **40** | 0 | 0.0% | 0.0% |
| **Phases 1–8 subtotal** | **12.0** | **48** | **275** | **275** | **323** | **323** | **0** | **0.0%** | **0.0%** |
| **Phases 9–15 subtotal** | **11.0** | **45** | **251** | **252** | **296** | **297** | **−1** | **0.34%** | **0.40%** |
| **Journey total (P1–P15)** | **23.0** | **93** | **526** | **527** | **619** | **620** | **−1** | **0.16%** | **0.19%** |

**Checks**

- **Phases 1–8 totals**: Dev 1 = 40+40+41+40+41+40+41+40 = **323 h**; Dev 2 = 40+40+40+41+40+41+40+41 = **323 h**. ✔
- **Phases 9–15 totals**: Dev 1 = 40+54+54+27+40+41+40 = **296 h**; Dev 2 = 41+54+54+27+40+41+40 = **297 h**. ✔
- **Grand total**: 323 + 296 = **619 h** (Dev 1) · 323 + 297 = **620 h** (Dev 2) · shared sum = 48 + 45 = **93 h** each. ✔
- **Variance formula**: `|Dev1 − Dev2| / max(Dev1, Dev2) × 100`.
  - Overall: |619 − 620| / 620 × 100 = 1 / 620 × 100 = **0.16%**. ✔ (target ≤ 10%, hard limit 15%)
  - Phases 9–15: 1 / 297 × 100 = **0.34%**.
  - Worst single phase: **2.4%** (1 h on a 41 h phase), well within the 10% target and 15% limit.
  - Individual-only check (excluding shared hours): overall |526 − 527| / 527 = **0.19%**; worst phase 2.9% on 35 h. ✔
- **Capacity check**: 23 weeks × 30 h = **690 h** committed per developer. Planned 619/620 h = **89.7% / 89.9%**, leaving ~70 h per developer of unplanned buffer (~10%).
- **Per-phase load vs capacity**: 1.5-week phases 40–41 h of 45 h (89–91%); 2-week phases 54 of 60 h (90%); 1-week phase 27 of 30 h (90%).

### Backend vs. Frontend full-stack balance audit

Every phase allocates **both Backend/AI and Frontend/UI work equally** to both developers (individual hours, excluding 93 h of shared kickoff/integration/demo sessions):

| Developer | Backend / AI Hours | Backend % | Frontend / UI Hours | Frontend % | Total Individual Hours |
| :--- | ---: | ---: | ---: | ---: | ---: |
| **Developer 1 (Full-Stack Track A)** | **269 h** | **51.1%** | **257 h** | **48.9%** | **526 h** |
| **Developer 2 (Full-Stack Track B)** | **257 h** | **48.8%** | **270 h** | **51.2%** | **527 h** |
| **Combined** | **526 h** | **50.0%** | **527 h** | **50.0%** | **1,053 h** |

Every individual phase (Phases 1–15) keeps each developer within **±1–3 hours of an exact 50/50 Backend/Frontend split**, ensuring both developers build production Python/FastAPI/LangGraph/RAG systems and Next.js/React/TypeScript interfaces in every single phase.

### Breakdown by activity type

Mapping used: individual task types `R`→Research, `I`→Implementation, `T`→Testing, `D`→Docs/Review, `X`→Integration. **Shared hours** (93 h each) are classified as **Integration** for kickoff/contract freezes and integration checkpoints (63 h) and **Docs/Review** for demo/retro/docs blocks (30 h), because those are the activities they represent. Shared hours count once for each developer.

| Activity | Dev 1 h | Dev 1 % | Dev 2 h | Dev 2 % | Combined h | Notes |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **Research / spikes / ADRs** | 43 | 6.9% | 57 | 9.2% | 100 | Timeboxed; both developers author backend and frontend ADRs (2–4 h per phase) |
| **Implementation** | 321 | 51.9% | 301 | 48.5% | 622 | Balanced full-stack implementation across both `backend/` and `frontend/` in every phase |
| **Testing / verification** | 97 | 15.7% | 72 | 11.6% | 169 | Both developers write `pytest` backend tests, Vitest component tests, and Playwright E2E suites |
| **Docs / review** | 67 | 10.8% | 68 | 11.0% | 135 | Individual full-stack PR reviews/docs + shared demo/retro/docs (30 h each) |
| **Integration / cross-stack** | 91 | 14.7% | 122 | 19.7% | 213 | Individual `X`/⇄ tasks + shared kickoff/contract/IC hours (63 h each) |
| **Total** | **619** | **100%** | **620** | **~100%** | **1,239** | Individual 526 + 527 = 1,053; shared 93 × 2 = 186; 1,053 + 186 = 1,239 ✔ |

Percentages are rounded and may not sum to exactly 100.0%.

**What the breakdown shows**

- Both developers spend **~50% of their individual time on Backend/AI and ~50% on Frontend/UI**, and **~50% of total hours on hands-on implementation** across both stacks.
- Both developers author ADRs, write `pytest` and Playwright/Vitest tests, maintain OpenAPI/SSE contracts, and review each other's full-stack PRs—eliminating knowledge silos and ensuring either developer can explain and maintain any layer of the system.
- Totals differ by 1 h across 23 weeks (0.16%), and every phase stays within 2.4% variance.

### Rebalancing rule (recap)

Each PR is labelled `est:Nh` and `act:Nh`. At every phase retro, if actual hours drift more than **10%** between developers, the next phase moves one **swing task** (marked ⇄ in the phase sections) to the other developer. Swing tasks are cross-stack items either developer can do: contract tests, fixtures/corpora, CI jobs, joint debugging, dev scripts, dataset creation, upload routes. Swing-task candidates across Phases 1–15 are:

- P1: `P1-D1-10` ↔ `P1-D2-09` (OpenAPI export script; GitHub Actions CI setup)
- P2: `P2-D1-08` ↔ `P2-D2-08` / `P2-D1-09` (`seed_demo.py`; Schemathesis CI job; `scripts/dev.ps1`)
- P3: `P3-D1-10` ↔ `P3-D2-09` (CI security integration; red-team corpus fixtures)
- P4: `P4-D1-08` ↔ `P4-D2-09` (SSE stream contract test; `RunEvent` contract & codegen)
- P5: `P5-D1-09` ↔ `P5-D2-08` (property-check script run; benchmark prompt corpus v1)
- P6: `P6-D2-09` ↔ `P6-D2-10` (CI `SKILL.md` lint integration; lint script & authoring guide)
- P7: `P7-D2-07` ↔ `P7-D2-08` (joint resume/reconnect debugging; gate payload contract & MSW)
- P8: `P8-D1-08` ↔ `P8-D2-08` (QA fixture integration; seeded-bug fixtures)
- P9: `P9-D1-07` ↔ `P9-D2-09` (triage/cassettes vs export UI/merge polish)
- P10: `P10-D1-09` ↔ `P10-D2-10` (joint debugging, by design shared)
- P11: `P11-D1-09` ↔ `P11-D2-08` / `P11-D2-09` (playground pairing; upload routes; golden dataset)
- P12: `P12-D1-07` ↔ `P12-D2-06` (joint trace verification, by design shared)
- P13: `P13-D2-06` ↔ `P13-D2-07` / `P13-D2-08` (joint benchmark triage; corpus v2; eval workflow/report)
- P14: `P14-D1-06` ↔ `P14-D1-07` (joint `full` profile verification; production build/Compose)
- P15: `P15-D1-07` ↔ `P15-D2-07` (demo rehearsal; release notes/tag checklist)

---

## 9. End-to-End Cross-Phase Dependency Map

The diagram below shows the **technical** dependency graph (what must exist before a phase can start), not the calendar. The heavy-bordered nodes mark the **critical path** from foundation to MVP and from MVP to the final portfolio release. Labels are quoted so punctuation and parentheses render correctly in Mermaid.

```mermaid
flowchart TD
    P0["Phase 0: Environment & Provider-Independent LLM Gateway ✅"] --> P01["Phase 0.1: Gateway Stabilization & Journey (Pending Final Verification)"]
    P01 --> P1["Phase 1: API Foundation, Projects & Frontend Foundation"]
    P1 --> P2["Phase 2: Database Architecture & Persistence"]
    P1 --> P3["Phase 3: Secure File Ops & Docker Sandbox"]
    P2 --> P3
    P2 --> P4["Phase 4: LangGraph Orchestration & Live Event Streaming"]
    P3 --> P5["Phase 5: Specialized Agent Roles & Task Delegation"]
    P4 --> P5
    P5 --> P6["Phase 6: Skill-Based Capabilities (SKILL.md & Repo Map)"]
    P4 --> P7["Phase 7: Human Approval (HITL) & Workflow Control"]
    P6 --> P7
    P7 --> P8["Phase 8: Automated Testing, Self-Correction & Code Review"]
    P6 --> P8
    P8 --> P9["Phase 9: FastAPI Generation E2E & MVP Command Centre 🏁 (v0.9.0-mvp)"]
    P9 --> P10["Phase 10: Full-Stack Generation & Parallel Worktrees"]
    P8 --> P11["Phase 11: RAG Knowledge Base & MCP Integration"]
    P7 --> P11
    P10 --> P11
    P10 --> P12["Phase 12: Observability, Tracing & Performance"]
    P11 --> P13["Phase 13: Agent & RAG Evaluation"]
    P12 --> P13
    P13 --> P14["Phase 14: Reliability, Security & Production Readiness"]
    P14 --> P15["Phase 15: Final Integration, Demo & Portfolio (v1.0.0)"]

    classDef critical fill:#fde68a,stroke:#b45309,stroke-width:3px,color:#111827
    classDef foundation fill:#d1fae5,stroke:#047857,stroke-width:2px,color:#111827
    classDef release fill:#bfdbfe,stroke:#1d4ed8,stroke-width:3px,color:#111827
    class P0,P01 foundation
    class P1,P2,P4,P5,P6,P7,P8,P9,P10,P11,P13,P14,P15 critical
    class P9,P15 release
```

### How to read the critical path

1. **Foundation → MVP (Phases 0 → 0.1 → 1 → 2 → 4 → 5 → 6 → 7 → 8 → 9)**
   - `P0` / `P0.1` provide the gateway, provider abstraction, fallback/cooldown, redaction, and tests that every later phase builds on.
   - `P1` gives the FastAPI control plane + frontend shell + contract pipeline; `P2` gives durable Postgres (and `pgvector` in the image from day 1). `P3` (sandbox + file tools) is also required before `P5` so agents have jailed tools and real execution.
   - `P4` adds the LangGraph `StateGraph`, checkpoints, and SSE event stream. `P5` adds real Spec/Planner/Engineer agents + TaskPlan DAG + deterministic replay. `P6` adds skills + Repo Map. `P7` adds Redis/ARQ, worker exit at HITL gates, and resume. `P8` adds execution-grounded QA, the bounded correction loop, and the Reviewer.
   - **`P9` is the MVP gate** (end of week 13.5, `v0.9.0-mvp`): it needs P1–P8 (hardened FastAPI generation requires P8's verifier) and delivers verified generation + export + the MVP Command Centre (dashboard, motion, selective 3D hub with fallback).

2. **MVP → Portfolio release (Phases 9 → 10 → 11 → 13 → 14 → 15)**
   - `P10` depends on `P9` (MVP generation/harness) and groups three coupled subsystems: Git worktrees + `Send()` fan-out, merge/integration verification, and the Node sandbox + `frontend-nextjs` skill.
   - `P11` (RAG + MCP) depends on `P10` (full-stack corpus, `Send`/event tagging), `P8` (episodic error memory to index), and `P7` (Redis/ARQ + HITL for ingestion and sensitive MCP tools). It is deliberately after full-stack so `P13` can compare full-stack pass rate with/without curated Next.js docs.
   - `P12` (observability) depends on `P10` (parallel/worker traces) and is deliberately before `P13`: DeepEval trajectory metrics and failure triage need traces. `P12` is only 1 week because telemetry data already exists.
   - `P13` (evaluation) depends on `P11` (RAG + golden dataset), `P12` (traces), `P10` (full-stack prompts), and `P5` (corpus v1).
   - `P14` (reliability/security) depends on `P13` so hardening targets failure modes the benchmarks revealed; baseline security was already present since P0.1 and P3.
   - `P15` depends on `P14` (hardened `full` profile, a11y, resilience) and closes with `v1.0.0`.

3. **Not on the highlighted path but required earlier for specific branches**
   - `P3` feeds `P5` (tools/sandbox) and `P10` (Node image parity) and `P14` (security regression).
   - `P12` is a sibling of `P11`: both feed `P13`, and `P10` feeds `P12`.
   - `P2`'s `pgvector` image and migration `0001` mean `P11` needs only an Alembic migration, not an image swap.

### Milestone markers

| Milestone | End of phase | Cumulative week | Release tag | Verified evidence |
| :--- | :---: | :---: | :---: | :--- |
| Gateway stabilized + journey authored | Phase 0.1 (Pending Final Verification) | — | — | [PHASE_0_1_STABILIZATION_REPORT.md](PHASE_0_1_STABILIZATION_REPORT.md) |
| Verified FastAPI generation in the Command Centre (**MVP**) | **Phase 9** | **13.5** | `v0.9.0-mvp` | ≥ 4/5 corpus apps on cloud; ≥ 1 in `LOCAL_ONLY`; MVP E2E on cassettes; zero serious axe |
| Parallel full-stack verified app | Phase 10 | 15.5 | — | ≥ 1/2 full-stack corpus on cloud; `pytest` + `tsc --noEmit`; peak RAM < ~13 GB |
| Hybrid RAG + MCP usable by agents | Phase 11 | 17.5 | — | Uploaded standard cited/obeyed; injection + isolation tests pass |
| End-to-end trace + eval benchmark | Phases 12–13 | 20.0 | — | Single browser→LLM trace; reproducible pass@1 table across providers; Ragas rerank comparison |
| Hardened, production-like local deployment | Phase 14 | 21.5 | — | Chaos suite passes; Trivy zero critical; axe zero serious; `full` profile ≤ ~8 GB |
| **Final portfolio release** | **Phase 15** | **23.0** | **`v1.0.0`** | Fresh clone → demo from docs only; demo mode offline with zero API keys; all CI green |

---

## 10. Beginner's Glossary of Key Technical Terms

Plain-English definitions of the core terms used throughout this journey, with why each matters to **AI-AGENT-SYSTEM**.

| # | Term | What it is | Why it matters to AI-AGENT-SYSTEM |
| :---: | :--- | :--- | :--- |
| 1 | **LLM Gateway** | A single internal layer (built on LiteLLM Router) that every part of the app calls instead of calling AI providers directly. It picks the provider/model, applies retries and fallbacks, tracks token usage, and validates structured output. | Keeps the system provider-independent and runnable on free tiers and local models. If Gemini is rate-limited or a provider changes, only the gateway config changes — not the agents. All call telemetry (`llm_call_logs`) flows through it. |
| 2 | **Provider Alias & `CLOUD_FREE` / `LOCAL_ONLY` modes** | An alias is a capability name like `reasoning`, `coder`, `fast`, or `local` that maps to real providers/models. `CLOUD_FREE` allows the free cloud providers; `LOCAL_ONLY` forces local Ollama (`qwen2.5-coder:3b`). | Agents ask for capabilities, not vendors, which makes the code portable. The modes let tests/demos run offline and let the project respect a $0 budget and privacy needs on a 16 GB laptop. |
| 3 | **Cooldown & fallback** | When a provider returns 429 (rate limit), 5xx, or times out, the gateway marks it unavailable for a cooldown period (e.g. 60 s) and tries the next provider in the alias chain. | Free tiers have small rate limits; fallback keeps runs moving instead of crashing. Bounded retries avoid infinite loops and surprise quota burn. `fallback_used` is recorded for observability. |
| 4 | **Token budget** | A limit on how many tokens (pieces of text) are allowed in a prompt/response or across a run — e.g., the Repo Map capped at 2,000 tokens, retrieval context capped to top-5, or a per-node budget. | Models have context limits and cost/quota implications. Explicit budgets force the system to choose the most relevant context (repo map, skills, retrieved docs) instead of blindly stuffing everything in, which keeps small local models usable. |
| 5 | **Async semaphore** | A concurrency permit in async Python: e.g., "at most 1 local Ollama call at a time" or "at most 2 parallel tasks." Callers wait when all permits are taken. | The laptop has 16 GB RAM and local inference is slow; unbounded concurrency would thrash memory and CPU. The gateway's local semaphore = 1 and parallel execution limit (`max_parallel=2`, 1 in `LOCAL_ONLY`) keep the machine responsive. |
| 6 | **LangGraph `StateGraph`** | A framework for expressing an agent workflow as a graph of nodes (steps) and edges (transitions) sharing a typed state object. It supports conditional edges, retries, interrupts, and parallel branches. | It is the deterministic backbone: agents are explicit steps (Spec → Plan → Engineer → QA → Review) with bounded retries and human gates, rather than an untraceable autonomous loop. Graph state and transitions are inspectable and testable. |
| 7 | **Checkpoint** | A saved snapshot of the graph state at a point in execution, stored in Postgres via `AsyncPostgresSaver` and addressed by `thread_id` (here `run_id`). | If the API or worker crashes, the run can resume from the last checkpoint instead of starting over. It is also what makes HITL work: the worker can exit at a gate and later resume from the saved state. |
| 8 | **HITL gate** | "Human-in-the-loop" checkpoint where a run pauses (`interrupt()`) and waits for a person to approve, edit, or request changes before resuming (`Command(resume=…)`). | Protects the user from unwanted actions: spec approval, dependency installs, unsafe commands/escalations, and merging generated code. Proof-backed cards show diff/test evidence so the human decision is informed. While waiting, no worker process runs. |
| 9 | **Task DAG** | A directed acyclic graph of tasks: nodes are tasks, edges are "depends on" relationships, with no cycles. Each task lists which files it owns (`owned_files`) and which skill it uses. | The Planner produces the DAG; a deterministic validator rejects cycles or overlapping file ownership. The DAG decides execution order and what can run in parallel (`Send()` fan-out) without conflicts. |
| 10 | **`Send()` fan-out & fan-in** | LangGraph's mechanism to dynamically spawn multiple parallel branches from one node (`Send`) and combine their results via a reducer (fan-in). | Enables parallel independent tasks (e.g., backend and frontend) in isolated worktrees. Deterministic fan-in means results are merged by task ID, not by whichever finishes first. |
| 11 | **Git worktree** | A second working directory attached to the same Git repository, checked out on its own branch. Multiple worktrees can coexist without copying the repo. | Each parallel task edits its own worktree/branch, so concurrent agents cannot clobber each other's files. Completed branches are then merged into an integration branch and verified. `owned_files` is enforced at write time too. |
| 12 | **Docker sandbox** | A locked-down container that runs generated code and tests: non-root, `--network=none`, read-only filesystem, all Linux capabilities dropped, no-new-privileges, memory/CPU/PID limits, a 60 s timeout, tmpfs `/tmp`, and only the workspace mounted. | This is the core safety boundary: AI-generated code is untrusted. It cannot reach the internet, access host files, fork-bomb the machine, or read secrets. QA only accepts results from real sandbox `exit_code == 0`. A separate Node image verifies frontend code offline. |
| 13 | **SSE (Server-Sent Events)** | A one-way HTTP stream where the server pushes text events to the browser over a long-lived connection, with `Last-Event-ID` for reconnect replay. | Powers the live workflow graph, log terminal, and progress updates while a run executes. Unlike polling, it streams updates as they happen. Reconnect with `Last-Event-ID` avoids duplicate or lost events (using a capped Redis stream since Phase 7). |
| 14 | **MSW (Mock Service Worker)** | A library that intercepts network requests in the browser/tests and returns fixtures you define, letting the frontend run against fake API responses. | Because the API contract is frozen at each phase kickoff, both developers can build UI screens in parallel before the corresponding backend endpoints exist. MSW also makes UI tests and visual/state scenarios deterministic and fast. |
| 15 | **OpenAPI codegen (`openapi-typescript` + `openapi-fetch`)** | The backend exports an OpenAPI specification; a generator turns it into TypeScript types; a typed fetch client uses them for requests and responses. | This is the contract-first glue between the two developers. If the backend changes a response shape, the frontend's typecheck fails instead of breaking silently at runtime. `openapi.json` snapshots and Schemathesis add drift/contract protection. |
| 16 | **Hybrid RAG (pgvector + `tsvector` + RRF)** | Retrieval-Augmented Generation that finds relevant knowledge in two ways — semantic similarity with pgvector embeddings (`fastembed`, 384-dim) and keyword search with Postgres `tsvector` — then fuses the ranked lists using Reciprocal Rank Fusion (score = Σ 1/(60 + rank)). | Semantic search finds paraphrases; keyword search finds exact names/error codes. Fusing both is more reliable than either alone, and doing it in Postgres keeps the stack simple with zero cloud embedding quota. Metadata filters prevent one project's documents leaking into another's responses; results are cited. |
| 17 | **`SKILL.md` & Repo Map** | A `SKILL.md` is a versioned Markdown instruction pack (with frontmatter) that teaches the Engineer a stack (e.g., `backend-fastapi`, `frontend-nextjs`). The Repo Map is a compact ranked summary of the codebase (Tree-sitter symbols + Personalized PageRank, seeded on owned files) capped at 2,000 tokens. | Small local models cannot hold an entire repo or long prompts. Progressive skill loading plus a token-budgeted, relevance-ranked map gives them the right conventions and code context in a small prompt, improving edit success. |
| 18 | **MCP (Model Context Protocol)** | An open standard for exposing tools and resources to AI applications. A client discovers and calls tools on an MCP server; this project implements both a client (inside agent nodes) and a read-only server (projects, spec, KB search). | MCP lets agents use external tools in an interoperable way instead of bespoke integrations. The implementation adds an allowlist, timeouts, and HITL approval for sensitive tools so untrusted tool output can't silently escalate actions. |
| 19 | **OpenTelemetry (OTel) & Arize Phoenix** | OTel is a vendor-neutral standard/SDK for traces, metrics, and logs; spans are linked into traces and exported over OTLP. Phoenix is a local trace viewer (Compose profile `observability`, off by default). | A single user action crosses browser, API, worker queue, nodes, LLM calls, and sandbox. One trace shows exactly where time went and where a failure happened. A redaction processor keeps secrets out of spans; a pluggable exporter leaves room for other backends. |
| 20 | **DeepEval & Ragas** | Evaluation libraries: DeepEval measures agent/trajectory quality with metrics like task completion, tool correctness, and G-Eval-style LLM judges; Ragas measures retrieval quality (context precision/recall, faithfulness) for RAG. | They turn "it seems to work" into measured, repeatable numbers across providers, and let the project show RAG improvements (rerank on/off, with/without Next.js docs). Judge verdicts are cached and cassette mode reproduces results without burning free-tier quota; pass@1 from sandbox verification remains the deterministic core metric. |

---
