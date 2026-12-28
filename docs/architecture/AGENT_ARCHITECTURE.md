# Multi-Agent Architecture — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)
> Diagram: [AGENT_WORKFLOW.md](../diagrams/AGENT_WORKFLOW.md)

## 1. Orchestrator + 5 Logical Roles

We deliberately separate **logical roles** (stages in the LangGraph state machine) from **executing instances** (workers spawned sequentially or in parallel via LangGraph `Send()`).

### Orchestrator (LangGraph `StateGraph`)
- **Type**: Deterministic Python state machine backed by `AsyncPostgresSaver`.
- **Owns**: State transitions, retry limits (`max_qa_retries=3`, `max_review_retries=2`), token budget enforcement, HITL `interrupt()` gates, and parallel task fan-out/fan-in.

### Role 1 — Specification & Architecture Agent
- **Input**: User prompt + optional Hybrid RAG results (team coding standards, ADRs).
- **Output (`ProjectSpec`)**: User stories, acceptance criteria, API endpoint contracts, database table definitions, target file tree, and key ADRs.
- **Tools**: `search_knowledge_base` (read-only). Cannot edit files or run shell commands.

### Role 2 — Task Planning Agent
- **Input**: Approved `ProjectSpec`.
- **Output (`TaskPlan`)**: Directed Acyclic Graph (DAG) of tasks, each specifying `task_id`, `title`, `skill_profile` (`backend-fastapi`, `frontend-nextjs`, `database-sql`), `dependencies`, and exclusive `owned_files`.
- **Deterministic Validation**: Python code checks for cycles and overlapping `owned_files` across parallel tasks before accepting the plan.

### Role 3 — Software Engineer Agent (Skill-Parameterized)
- **Input**: Assigned `Task`, `ProjectSpec`, loaded `SKILL.md`, and Tree-sitter Repo Map (≤ 2,000 tokens).
- **Skill Profiles (`skills/<name>/SKILL.md`)**:
  - `backend-fastapi`: FastAPI routers, Pydantic v2 schemas, SQLAlchemy 2.0 async patterns, pytest fixtures.
  - `database-sql`: Alembic migrations, PostgreSQL indexing, query safety.
  - `frontend-nextjs` *(Phase 4B)*: Next.js App Router, TypeScript strict mode, Tailwind/shadcn conventions.
- **Tools**: `get_repo_map`, `read_file`, `apply_search_replace`, `create_file`, `git_commit_task`.
- **Key Pattern**: Uses `SEARCH/REPLACE` blocks (adapted from Aider) instead of rewriting whole files to minimize token cost and accidental deletions.

### Role 4 — Verification & QA Agent (Execution-Grounded)
- **Input**: Workspace / Git worktree state + task acceptance criteria.
- **Tools**: `run_sandbox_command` (allowlisted: `ruff check`, `mypy`, `pytest`), `read_file`.
- **Output (`VerificationReport`)**: Real sandbox `exit_code`, parsed failing test names, concise `stderr` trace, and structured fix hints.
- **Golden Rule**: An LLM *cannot* mark a task passed. Only `exit_code == 0` from the Docker sandbox transitions the state to `passed`.

### Role 5 — Code Review & Documentation Agent
- **Input**: Full `git diff` against base branch + `ProjectSpec` + `VerificationReport`.
- **Tools**: `git_diff`, `read_file`, `write_documentation`.
- **Output (`ReviewCard`)**: Security checklist results, spec-compliance audit, risk rating (`low`/`medium`/`high`), verdict (`approve`/`request_changes`), plus generated `README.md` and `AGENTS.md`.

---

## 2. Shared State & Error Recovery

```python
# Conceptual LangGraph FactoryState (Phase 2)
class FactoryState(TypedDict):
    run_id: str
    project_id: str
    user_requirement: str
    spec: ProjectSpec | None
    task_plan: TaskPlan | None
    active_task_id: str | None
    verification_report: VerificationReport | None
    review_card: ReviewCard | None
    qa_retry_count: int
    review_retry_count: int
    total_tokens_used: int
    human_feedback: str | None
```

- **No Raw Chat Passing**: Agents read structured artifacts from `FactoryState`, preventing quadratic token growth and context rot.
- **Escalation**: If `qa_retry_count >= 3`, the orchestrator pauses at a HITL escalation gate with the exact failing test log rather than burning quota indefinitely.
