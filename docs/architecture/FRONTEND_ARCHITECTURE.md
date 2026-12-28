# Frontend Architecture — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)
> Design Specs: [UI_UX_GUIDELINES.md](../design/UI_UX_GUIDELINES.md) · [DESIGN_SYSTEM.md](../design/DESIGN_SYSTEM.md) · [ANIMATION_AND_3D_STRATEGY.md](../design/ANIMATION_AND_3D_STRATEGY.md)

## 1. Core Stack (TypeScript + Next.js App Router)

- **Framework**: Next.js (App Router, React 19, TypeScript strict mode).
- **Styling & Accessible UI**: Tailwind CSS v4 + **shadcn/ui** (built on **Radix UI** primitives for WCAG 2.1 AA keyboard/ARIA compliance) + **Lucide React** icons.
- **Interactive Workflow Graph**: **`@xyflow/react` (React Flow)** + **ELK.js** (automatic hierarchical & nested-subflow DAG layout).
- **Animation & Motion**: **Motion (`motion/react`)** for layout transitions, `AnimatePresence`, and live status indicators + lightweight CSS animations.
- **Selective 3D**: **React Three Fiber + Three.js + Drei**, dynamically imported (`ssr: false`, `dpr={[1, 1.5]}`), used *only* for the Central Orchestration Neural Hub on the Main Dashboard hero.
- **State, Streaming & Data**:
  - **TanStack Query**: Historical projects, runs, artifacts, evaluation results, and mutations.
  - **Zustand / Local React State**: High-frequency live SSE stream buffers (logs, node statuses, streaming tokens) — never thrash TanStack Query cache on token chunks!
  - **TanStack Table**: Filterable logs, tasks, and evaluation benchmark tables.
  - **Recharts**: Token consumption, latency, provider breakdown, and pass-rate charts.
  - **`openapi-typescript`**: Auto-generates TypeScript types from FastAPI's `/openapi.json` — zero duplicated schemas.

---

## 2. Frontend Directory Structure (`frontend/src/`)

```text
frontend/src/
├── app/                            # Next.js App Router pages (13 screens)
│   ├── layout.tsx                  # Theme provider, command-centre shell, MotionConfig
│   ├── page.tsx                    # Main Dashboard (Hero 3D Hub + Active Runs + Metrics)
│   ├── projects/new/page.tsx       # Project Creation Wizard
│   ├── projects/[id]/page.tsx      # Project Workspace (Graph + Code + Logs + HITL)
│   ├── evaluations/page.tsx        # Evaluation & Provider Benchmark Dashboard
│   ├── knowledge/page.tsx          # RAG / Knowledge Base Manager
│   └── settings/                   # Model Provider Settings & System Settings
├── components/
│   ├── ui/                         # shadcn/ui (Radix) primitives
│   ├── three/                      # Dynamic-imported R3F Orchestration Hub (ssr: false)
│   ├── workflow/                   # @xyflow/react custom agent nodes & ELK layout hook
│   └── review/                     # Proof-Backed HITL Review Cards (diffs + test proof)
├── hooks/
│   └── useRunEventStream.ts        # EventSource / fetch-SSE consumer with auto-reconnect
└── lib/
    └── api/                        # OpenAPI-generated types & typed fetch client
```

---

## 3. Streaming & Performance Discipline

- **SSE over WebSockets**: Agent execution is predominantly server → client; SSE works natively over HTTP, auto-reconnects, and uses less memory. Human approvals use standard `POST` mutations.
- **Integrated Graphics Guard**: The 3D hub automatically pauses its `useFrame` loop when scrolled out of view or when `document.hidden` is true, and falls back to a crisp SVG/CSS illustration when `prefers-reduced-motion: reduce` is active.
