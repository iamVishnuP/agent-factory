# UI/UX Guidelines — AI Engineering Command Centre

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)

## 1. Design Philosophy & Reference Inspiration

AI-AGENT-SYSTEM must feel like a **precision AI engineering command centre** (comparable to Linear, Vercel, Raycast, and OpenHands Canvas)—not a generic SaaS CRUD table.

### Patterns Adapted from Reference Repositories
- **From `infinitary-labs/infinitary-apps`**: **Proof-Backed Review Cards** — instead of dumping walls of LLM prose, HITL checkpoints present a crisp card showing (a) summary of changes, (b) real sandbox test results, (c) risk badge, and (d) explicit **Approve / Request Changes / Edit** actions.
- **From `desplega-ai/agent-swarm`**: Clear **Hub-and-Spoke** mental model separating the Orchestrator control plane from isolated worker execution tracks.

---

## 2. Information Architecture & 13 Core Screens

| # | Screen | Primary Purpose | Key Interactive Elements |
| :--- | :--- | :--- | :--- |
| 1 | **Main Dashboard** | Command-centre overview | Selective 3D Neural Orchestration Hub (hero), active runs strip, provider quota health pills, quick-launch bar. |
| 2 | **Project Creation** | Requirement intake wizard | Natural-language brief editor, target stack selector (FastAPI / Full-stack), LLM mode toggle (`CLOUD_FREE` / `LOCAL_ONLY`), standards attachment. |
| 3 | **Project Workspace** | Unified split-pane IDE | Resizable panels combining Workflow Graph, File Explorer, Code Viewer, and Live Logs. |
| 4 | **Agent Execution Monitor** | Real-time run telemetry | Live node timeline, active role badge, token counter, latency sparkline, pause/cancel controls. |
| 5 | **Interactive Agent Workflow** | Visual DAG canvas (`@xyflow/react`) | ELK.js auto-layout showing Orchestrator, 5 roles, parallel worktree lanes, animated active edges, retry loops, and HITL pause nodes. |
| 6 | **Code Viewer** | Syntax-highlighted file & diff inspection | Side-by-side `git diff` view, file tabs, copy/search, line-level review annotations. |
| 7 | **File Explorer** | Workspace tree navigation | Collapsible folder tree with Git status indicators (`A`, `M`, `D`) and file-ownership badges per task. |
| 8 | **Terminal / Execution Logs** | Live SSE log console | Virtualized monospace stream with severity filters (`INFO`, `TOOL`, `SANDBOX`, `ERROR`) and auto-scroll lock. |
| 9 | **Test Results** | Deterministic verification proof | Parsed `pytest` / `ruff` pass/fail matrix, expandable stack traces, retry attempt selector (Attempt 1 → 2 → 3). |
| 10 | **Evaluation Dashboard** | Objective quality & benchmarks | Recharts pass@1, Ragas (Faithfulness/Precision/Recall), DeepEval tool accuracy, provider comparison tables. |
| 11 | **RAG / Knowledge Base Manager** | Document & standards ingestion | Upload Markdown/ADRs, view chunk count, test Hybrid Search (`pgvector` + `tsvector` + RRF) with live score breakdown. |
| 12 | **Model Provider Settings** | $0 LLM routing control | View configured aliases (`reasoning`, `coder`, `fast`, `local`), test provider connectivity, inspect cooldown status & local Ollama models. |
| 13 | **System Settings** | UX, safety & performance controls | Dark/Light theme switch, **Reduced Motion / Disable 3D** toggle, sandbox memory/timeout caps, Phoenix OTLP link. |

---

## 3. Responsive & Accessibility Strategy

- **Layout**: Desktop-first split-pane command centre (`≥1280px`), collapsible sidebars on tablet (`768px–1279px`), stacked single-column cards on mobile (`<768px`, with 3D hero replaced by lightweight SVG).
- **Accessibility (WCAG 2.1 AA)**: Built on Radix UI (full keyboard navigation, focus traps, ARIA live regions for SSE status updates), minimum 4.5:1 text contrast in both Dark and Light themes, and strict respect for `prefers-reduced-motion`.
