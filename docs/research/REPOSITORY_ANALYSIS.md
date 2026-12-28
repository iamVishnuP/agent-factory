# Open-Source Repository Analysis

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)

## 1. User Reference Repositories

### 1.1 `desplega-ai/agent-swarm`
- **URL**: https://github.com/desplega-ai/agent-swarm
- **Category & Status**: Production-oriented open-source "Company Agentic OS"; actively maintained.
- **Tech Stack**: TypeScript / Bun / Node.js, Docker, SQLite, MCP (HTTP/stdio).
- **Architecture**: Hub-and-spoke topology with a Lead Agent coordinating isolated Docker Worker Agents via a central MCP Control Plane (`port 3013`). Uses lifecycle hooks (`src/hooks/hook.ts`) for heartbeats, guardrails, and shared vector memory ("Swarm Brain"), plus identity files (`SOUL`, `CLAUDE.md`).
- **Pros / Cons**: Strong non-root Docker isolation and clean control-plane separation; wraps paid external CLI harnesses rather than teaching raw Python LLM agent loops.
- **Adapted Patterns**: Hub-and-spoke control plane, lifecycle hooks for telemetry/guardrails, externalized agent instruction files.

### 1.2 `infinitary-labs/infinitary-apps`
- **URL**: https://github.com/infinitary-labs/infinitary-apps
- **Category & Status**: Production-oriented local-first multi-agent coding studio; actively maintained.
- **Tech Stack**: TypeScript, Electron, Node.js, TLS 1.3 local IPC, iOS companion.
- **Architecture**: Strictly decouples `src/core/` (headless orchestration engine) from the Electron UI. Uses a "First Mate" orchestrator dispatching "Crewmates" into isolated working copies. Introduces **Proof-Backed Review Cards** (diffs + test evidence + risk assessment + HITL approval) and fast/slow System 1/System 2 model routing.
- **Pros / Cons**: Best-in-class human-in-the-loop coding UX; desktop + mobile client scope is too heavy for a 2-student project.
- **Adapted Patterns**: Headless core engine decoupled from UI, Proof-Backed HITL Review Cards, fast-vs-reasoning tier routing.

### 1.3 GitHub Topic: `agent-swarm`
- **URL**: https://github.com/topics/agent-swarm
- **Key Takeaways**: Git worktree isolation and MCP-first tooling are the dominant patterns among serious coding swarms, while many smaller repos are fragile prompt wrappers lacking sandboxing or evals.

---

## 2. Additional Benchmark Open-Source Systems

| Repository | Status & Type | Architecture Highlights | Key Pattern Adapted |
| :--- | :--- | :--- | :--- |
| **[All-Hands-AI/OpenHands](https://github.com/All-Hands-AI/OpenHands)** | Actively maintained (Production) | Python SDK + Agent Server + React Canvas + Docker/K8s + LiteLLM + CAID Git worktrees | Clean 3-layer SDK/Server/UI split & LiteLLM provider abstraction |
| **[SWE-agent](https://github.com/SWE-agent/SWE-agent) & [SWE-ReX](https://github.com/SWE-agent/SWE-ReX)** | Actively maintained (Research → Prod) | Agent-Computer Interface (ACI) + `RemoteRuntime`/`LocalRuntime` sandbox decoupling | Concise, syntax-checked ACI file tools & real sandbox test loops |
| **[Aider-AI/aider](https://github.com/Aider-AI/aider)** | Actively maintained (Production CLI) | Tree-sitter + NetworkX Personalized PageRank Repo Map + `SEARCH/REPLACE` diffs + Git commits | Token-budgeted Tree-sitter Repo Map & `SEARCH/REPLACE` edits |
| **[FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT)** | Slower/sporadic maintenance (Research) | `Code = SOP(Team)` virtual company exchanging structured PRDs/specs | Structured artifact handoffs instead of raw multi-agent chat |
| **[OpenBMB/ChatDev](https://github.com/OpenBMB/ChatDev)** | Actively maintained (ChatDev 2.0/DevAll) | YAML DAG/cyclic workflow engine, blackboard memory, MCP | Declarative workflow graph & blackboard shared state |
