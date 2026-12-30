# Team Responsibilities & Full-Stack Ownership

**Team size:** 2 developers (both full-stack). **Primary plan:** [Development Journey](docs/DEVELOPMENT_JOURNEY.md). **Branch and PR rules:** [Git Workflow](docs/reference/GIT_WORKFLOW.md).

## Equal full-stack ownership model

Both developers work **equally on both backend/AI and frontend/product** (`~50%` Backend/AI + `~50%` Frontend/UI) in **every phase** rather than splitting into a backend-only and a frontend-only developer. Within each phase, work is divided into two balanced full-stack tracks (**Track A** for Dev 1, **Track B** for Dev 2) using vertical feature slices whenever possible so each developer builds end-to-end capabilities across `backend/` and `frontend/` while avoiding concurrent edits to the same files.

| Track / Area | Primary owner | Secondary reviewer | Responsibilities |
| :--- | :--- | :--- | :--- |
| **Full-Stack Track A** (`backend/` + `frontend/` slices per phase) | **Dev 1 — Full-Stack AI Engineer (Track A)** | Dev 2 | Owns ~50% of Backend/AI and ~50% of Frontend/UI tasks in each phase (`269 h` BE + `257 h` FE across Phases 1–15), e.g., FastAPI core + design system/shell (P1), Spec Agent + Spec Viewer (P5), Repo Map backend + UI (P6), QA Agent + Verification Report UI (P8), Hybrid Retrieval + Playground (P11), Resilience BE + FE (P14). |
| **Full-Stack Track B** (`backend/` + `frontend/` slices per phase) | **Dev 2 — Full-Stack AI Engineer (Track B)** | Dev 1 | Owns ~50% of Backend/AI and ~50% of Frontend/UI tasks in each phase (`257 h` BE + `270 h` FE across Phases 1–15), e.g., Workspace/Projects CRUD + Next.js scaffold/screens (P1), Task Planner/Engineer v0 + TaskPlan DAG UI (P5), `SKILL.md` backend + Skills Library UI (P6), Code Reviewer + Review Card UI (P8), Dashboard Metrics API + Main Dashboard (P9), KB Ingestion/MCP + UI (P11), Security BE + FE (P14). |
| **API, event, and schema contracts** | **Shared (both developers)** | Both | OpenAPI contract co-design, TypeScript code generation (`openapi-typescript`), MSW mocks, Schemathesis/Playwright integration, and keeping frontend consumption aligned with backend behavior. |
| **Architecture, phase documentation, ADRs** | **Shared (both developers)** | Both | Both developers author backend and frontend ADRs and keep documentation aligned with implemented behavior and the journey. |

## Shared contract decisions

Both developers review changes to `FactoryState`, database schemas and migrations, OpenAPI endpoints, and SSE/`RunEvent` payloads before implementation depends on them. Agree on the contract first in a small Contract PR and record it in the appropriate schema or documentation.

## Collaboration

- Work from the active phase branch using `feature/` branches as described in the [Git workflow](docs/reference/GIT_WORKFLOW.md).
- Stay within your assigned phase tasks / vertical slice in [Development Journey](docs/DEVELOPMENT_JOURNEY.md) to minimize merge conflicts when both developers edit `backend/` and `frontend/` in the same phase.
- Keep PRs small (< 400 lines) and review your partner's full-stack PRs within 24 hours where practical.
- Use MSW mocks when a UI task runs ahead of its corresponding backend endpoint, then verify the real integration at the journey's checkpoints.
- Include a short "AI Engineering Concept Demonstrated" note in each PR for cross-learning.
- Both developers maintain local Python (`uv`, `backend/.venv`) and Node.js 22 / `pnpm` (`frontend/node_modules`) setups starting in Phase 1.
- The [Development Journey](docs/DEVELOPMENT_JOURNEY.md) owns phase sequence, per-phase Track A / Track B task allocation, dependencies, and acceptance criteria; this file owns the team's full-stack ownership principles and collaboration rules.
