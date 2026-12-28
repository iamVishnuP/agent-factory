# AI-AGENT-SYSTEM — AI Software Factory

> A multi-agent AI software engineering platform that transforms natural-language software requirements into verified, tested, and reviewed software projects—engineered from first principles for **$0 API cost** and deep practical mastery of **AI Engineering**.

---

## Overview

**AI-AGENT-SYSTEM** is a stateful, tool-using multi-agent software engineering platform built with **Python 3.12 (LangGraph, PydanticAI, LiteLLM, FastAPI, PostgreSQL + pgvector)** and **TypeScript (Next.js, React, Tailwind CSS, shadcn/ui, React Flow, Motion, selective React Three Fiber)**.

Unlike toy chatbots that simulate agents "chatting" about code, AI-AGENT-SYSTEM executes a controlled, inspectable engineering pipeline:

1. **Specification & Architecture** — Converts a natural-language prompt into a validated `ProjectSpec` (user stories, API contracts, schema, file plan).
2. **Human-in-the-Loop (HITL) Gate** — Pauses execution via durable LangGraph checkpoints so a developer can inspect, edit, or approve the blueprint.
3. **Task Planning** — Generates a typed **Task DAG** with explicit file ownership and skill profiles (`backend`, `frontend`, `database`).
4. **Code Generation & Execution** — Software Engineer agent(s) apply `SEARCH/REPLACE` edits in isolated Git worktrees using `SKILL.md` profiles and Tree-sitter Repo Maps.
5. **Deterministic Verification (QA)** — Runs *real* `pytest`, `ruff`, and type-checkers inside a hardened Docker sandbox (`--network=none`, non-root) and loops real stack traces back for bounded self-correction.
6. **Code Review & Documentation** — Audits diffs against requirements and security rules, producing a **Proof-Backed Review Card** before final human approval.

---

## Key Engineering Highlights

- **$0 Budget Multi-Provider LLM Gateway**: Powered by **LiteLLM Router** across **Google Gemini (Free Tier)**, **Groq (Free Tier)**, **OpenRouter (`:free`)**, and local CPU-friendly **Ollama (`qwen2.5-coder:3b` / `7b`)** with task-tier routing, token budgeting, and automatic `429` cooldown/fallback.
- **1 Orchestrator + 5 Logical Roles**: Avoids the context-rot and coordination bloat of 9+ chatty agents by parameterizing a single Software Engineer engine with reusable **`SKILL.md`** profiles.
- **Hybrid Code Intelligence**: Combines **Tree-sitter + PageRank Repo Maps** (for code structure) with **PostgreSQL `pgvector` + `tsvector` + Reciprocal Rank Fusion (RRF)** (for ADRs, coding standards, framework docs, and episodic error memory).
- **Observability & 4-Layer Evaluation**: Instrumented via **OpenTelemetry + Arize Phoenix** (modular for future Langfuse adoption) and evaluated with deterministic sandbox tests + **DeepEval** + **Ragas**.
- **AI Command-Centre UI**: Next.js + shadcn/ui + `@xyflow/react` (ELK.js) workflow graphs + Motion + selective low-poly React Three Fiber hub optimized for integrated graphics.

---

## Documentation Index

Start with the **[Master Documentation](docs/AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)** (25 comprehensive sections), or jump directly to any module:

| Category | Documents |
| :--- | :--- |
| **Master Spec** | [Master Documentation](docs/AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md) · [Project Status](PROJECT_STATUS.md) · [Team Responsibilities](TEAM_RESPONSIBILITIES.md) · [Changelog](CHANGELOG.md) |
| **Architecture** | [System](docs/architecture/SYSTEM_ARCHITECTURE.md) · [Agents](docs/architecture/AGENT_ARCHITECTURE.md) · [LLM Gateway](docs/architecture/LLM_GATEWAY_ARCHITECTURE.md) · [RAG](docs/architecture/RAG_ARCHITECTURE.md) · [Database](docs/architecture/DATABASE_ARCHITECTURE.md) · [Frontend](docs/architecture/FRONTEND_ARCHITECTURE.md) · [Security](docs/architecture/SECURITY_ARCHITECTURE.md) |
| **Design & UX** | [UI/UX Guidelines](docs/design/UI_UX_GUIDELINES.md) · [Design System](docs/design/DESIGN_SYSTEM.md) · [Animation & 3D Strategy](docs/design/ANIMATION_AND_3D_STRATEGY.md) |
| **Development** | [Development Roadmap](docs/development/DEVELOPMENT_ROADMAP.md) · [Phase 0 Implementation](docs/development/PHASE_0_IMPLEMENTATION.md) · [Environment Setup](docs/development/ENVIRONMENT_SETUP.md) · [Contributing](docs/development/CONTRIBUTING.md) · [Git Workflow](docs/development/GIT_WORKFLOW.md) |
| **Research** | [Repository Analysis](docs/research/REPOSITORY_ANALYSIS.md) · [Technology Comparison](docs/research/TECHNOLOGY_COMPARISON.md) · [Free LLM Providers](docs/research/FREE_LLM_PROVIDER_RESEARCH.md) · [Learning Resources](docs/research/LEARNING_RESOURCES.md) |
| **Diagrams** | [System Overview](docs/diagrams/SYSTEM_OVERVIEW.md) · [Agent Workflow](docs/diagrams/AGENT_WORKFLOW.md) · [Database ERD](docs/diagrams/DATABASE_ERD.md) · [LLM Gateway Flow](docs/diagrams/LLM_GATEWAY_FLOW.md) |

---

## Project Status

Currently entering **Phase 0 — Environment & Provider-Independent LLM Gateway**. See [PROJECT_STATUS.md](PROJECT_STATUS.md) for live progress and milestones.

---

## Hardware & Isolation Guarantee

Engineered for a **Windows laptop (Intel Core i5 12th Gen, 16 GB RAM, Intel integrated graphics, CPU-first local inference)**. All Python dependencies live in a project-local `uv` `.venv` (Python 3.12), Node dependencies live in `frontend/node_modules`, and external services run in isolated Docker containers. Zero global package pollution.
