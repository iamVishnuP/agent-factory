# AI-AGENT-SYSTEM — AI Software Factory

AI-AGENT-SYSTEM is a two-developer project to build a stateful, tool-using platform that turns software requirements into tested, reviewed projects. Its design targets provider-independent AI, deterministic verification, isolated execution, and a $0 API budget; third-party free-tier terms can change.

## Start here

**[Development Journey](docs/DEVELOPMENT_JOURNEY.md)** is the primary daily source of truth for the phased plan, current boundaries, task split, dependencies, deliverables, and acceptance criteria.

- [Phase 0.1 Stabilization Report](docs/PHASE_0_1_STABILIZATION_REPORT.md) — final evidence and Phase 1 readiness (report is being completed in the verification wave).
- [Project status](PROJECT_STATUS.md) · [Team responsibilities](TEAM_RESPONSIBILITIES.md) · [Changelog](CHANGELOG.md)

### How Both Developers Use This Repo

Start with the active phase in the Development Journey, agree on shared contracts before implementation, and work on `feature/` branches from the current phase branch. Both developers work equally on **both backend/AI and frontend/product** (`~50%` each per phase) via balanced full-stack vertical slices (Track A and Track B). Review each other’s full-stack PRs and use the phase integration checkpoints to connect the pieces. See the [Git workflow](docs/reference/GIT_WORKFLOW.md) and [contributing guide](docs/development/CONTRIBUTING.md).

## Documentation

- **Reference:** [Technology stack](docs/reference/TECHNOLOGY_STACK.md) · [Environment setup](docs/reference/ENVIRONMENT_SETUP.md) · [Git workflow](docs/reference/GIT_WORKFLOW.md)
- **Architecture:** [System](docs/architecture/SYSTEM_ARCHITECTURE.md) · [Agents](docs/architecture/AGENT_ARCHITECTURE.md) · [Database](docs/architecture/DATABASE_ARCHITECTURE.md) · [Frontend](docs/architecture/FRONTEND_ARCHITECTURE.md) · [LLM gateway](docs/architecture/LLM_GATEWAY_ARCHITECTURE.md) · [RAG](docs/architecture/RAG_ARCHITECTURE.md) · [Security](docs/architecture/SECURITY_ARCHITECTURE.md)
- **Design:** [UI/UX guidelines](docs/design/UI_UX_GUIDELINES.md) · [Design system](docs/design/DESIGN_SYSTEM.md) · [Animation and 3D strategy](docs/design/ANIMATION_AND_3D_STRATEGY.md)
- **Diagrams:** [System overview](docs/diagrams/SYSTEM_OVERVIEW.md) · [Agent workflow](docs/diagrams/AGENT_WORKFLOW.md) · [Database ERD](docs/diagrams/DATABASE_ERD.md) · [LLM gateway flow](docs/diagrams/LLM_GATEWAY_FLOW.md)
- **Research:** [Technology comparison](docs/research/TECHNOLOGY_COMPARISON.md) · [Free LLM provider research](docs/research/FREE_LLM_PROVIDER_RESEARCH.md) · [Repository analysis](docs/research/REPOSITORY_ANALYSIS.md) · [Learning resources](docs/research/LEARNING_RESOURCES.md)
- **Historical:** [Archived v1.0 master blueprint](docs/archive/AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md) · [Archived roadmap](docs/archive/DEVELOPMENT_ROADMAP.md) · [Archived Phase 0 implementation plan](docs/archive/PHASE_0_IMPLEMENTATION.md)

## Implementation status

Phase 0 environment and gateway foundation is complete. Phase 0.1 stabilization is implemented and pending final verification. Phases 1–15 are planned work; their scope in the journey is not a claim that those features are implemented.

## Hardware and isolation

The target is a Windows laptop with an Intel Core i5 12th Gen, 16 GB RAM, Intel integrated graphics, and CPU-first local inference. Python dependencies use a project-local `uv` environment, frontend dependencies stay in the project, and external services run in Docker. Follow [environment setup](docs/reference/ENVIRONMENT_SETUP.md) for current prerequisites and commands.
