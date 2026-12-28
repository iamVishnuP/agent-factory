# Diagram — System Overview

```mermaid
flowchart TB
    User["User (Web Browser)"] --> NextUI["Next.js + TypeScript Command Centre"]
    NextUI -->|"REST API (Projects, HITL Decisions)"| API["FastAPI Control Plane (Python 3.12)"]
    API -->|"SSE Stream (Live Nodes, Logs, Tokens)"| NextUI

    API --> Redis["Redis 7 (ARQ Queue + Pub/Sub)"]
    Redis --> Worker["ARQ Async Worker"]
    Worker --> Orch["LangGraph Orchestrator (StateGraph)"]

    subgraph Agents["5 Logical Agent Roles (PydanticAI + SKILL.md)"]
        Spec["Spec & Architect"]
        Plan["Task Planner"]
        Eng["Software Engineer (Backend / Frontend / DB)"]
        QA["Verifier & QA"]
        Rev["Code Reviewer & Docs"]
    end

    Orch --> Spec
    Orch --> Plan
    Orch --> Eng
    Orch --> QA
    Orch --> Rev

    Agents --> Gateway["LiteLLM Provider Gateway (Gemini / Groq / OpenRouter / Ollama)"]
    Agents --> Tools["Tool & MCP Layer (Repo Map, File Edit, Git Worktree)"]
    Agents --> RAG["Hybrid RAG (pgvector + tsvector + RRF)"]

    Tools --> Sandbox["Hardened Docker Sandbox (Non-root, --network=none)"]

    Orch --> PG[("PostgreSQL 16 + pgvector (State, Checkpoints, Vectors)")]
    RAG --> PG
    API --> PG

    Orch -.->|"OpenTelemetry (OTLP)"| Phoenix["Arize Phoenix (localhost:6006)"]
    Gateway -.->|"Token & Latency Spans"| Phoenix
```
