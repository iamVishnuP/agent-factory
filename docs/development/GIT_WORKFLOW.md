# Git Workflow & Branching Strategy

## 1. Branch Model

| Branch | Purpose | Protection Rule |
| :--- | :--- | :--- |
| **`main`** | Stable, verified milestone releases | Always passing tests; merges only from `develop` via PR. |
| **`develop`** | Active integration branch for both developers | Requires 1 peer review + green CI (`ruff` + `pytest`). |
| **`feat/<area>-<slug>`** | New features (e.g., `feat/llm-groq-fallback`, `feat/ui-workflow-dag`) | Created from `develop`; squash-merged back via PR. |
| **`fix/<area>-<slug>`** | Bug fixes (e.g., `fix/sandbox-timeout-cleanup`) | Created from `develop`; squash-merged back via PR. |
| **`docs/<slug>`** | Documentation & ADR updates | Created from `develop`. |

---

## 2. Conventional Commit Format

```text
<type>(<scope>): <concise imperative summary>
```

- **Types**: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`, `perf`
- **Scopes**: `llm`, `orchestrator`, `agents`, `sandbox`, `rag`, `evals`, `api`, `db`, `ui`, `docs`, `env`
- **Examples**:
  - `feat(llm): add pre-flight token guard for groq 8k tpm limit`
  - `test(llm): add mocked 429 cooldown and fallback unit tests`
  - `docs(arch): document hybrid pgvector rrf retrieval pipeline`

---

## 3. Conflict-Avoidance Rules for 2 Developers

1. Pull and rebase on `develop` daily (`git pull --rebase origin develop`).
2. Respect module ownership in [TEAM_RESPONSIBILITIES.md](../../TEAM_RESPONSIBILITIES.md).
3. Coordinate before touching shared contract files (`config.py`, `FactoryState`, Alembic migrations, OpenAPI schemas).
