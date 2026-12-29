# Team Responsibilities & Module Ownership

**Team size:** 2 developers. **Primary plan:** [Development Journey](docs/DEVELOPMENT_JOURNEY.md). **Branch and PR rules:** [Git Workflow](docs/reference/GIT_WORKFLOW.md).

## Module ownership

| Domain | Primary owner | Secondary reviewer | Responsibilities |
| :--- | :--- | :--- | :--- |
| Backend AI and execution: `backend/src/ai_factory/llm/`, `orchestrator/`, `agents/`, `api/`, `db/`, `sandbox/`, `tools/`, `rag/`, `evals/` | **Dev 1 — AI Engineering & Backend** | Dev 2 | Gateway and provider routing, orchestration and agent roles, API and persistence, sandbox and tools, RAG and evaluation services, security and backend observability. |
| `frontend/` | **Dev 2 — Frontend Engineering & Product Experience** | Dev 1 | Next.js and TypeScript application, design system, workflow visualization, run and review interfaces, observability and evaluation UIs. |
| API and event contract workflow | **Shared; Dev 2 coordinates frontend consumption** | Both | OpenAPI contract co-design, TypeScript code generation, MSW mocks, E2E Playwright and UI tests, and integration against backend-owned behavior. |
| Architecture, phase documentation, ADRs | **Shared** | Both | Keep documentation aligned with implemented behavior and the journey. |

## Shared contract decisions

Both developers review changes to `FactoryState`, database schemas and migrations, OpenAPI endpoints, and SSE/`RunEvent` payloads before implementation depends on them. Agree on the contract first and record it in the appropriate schema or documentation.

## Collaboration

- Work from the active phase branch using `feature/` branches as described in the [Git workflow](docs/reference/GIT_WORKFLOW.md).
- Keep PRs small and review the other developer’s changes within 24 hours where practical.
- Use MSW mocks while the backend endpoint is unfinished, then verify the real integration at the journey’s checkpoints.
- Include a short “AI Engineering Concept Demonstrated” note in each PR for cross-learning.
- The [Development Journey](docs/DEVELOPMENT_JOURNEY.md) owns phase sequence, task allocation, dependencies, and acceptance criteria; this file owns stable module boundaries and collaboration rules.
