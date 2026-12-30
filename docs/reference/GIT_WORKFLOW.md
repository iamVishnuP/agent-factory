# Git Workflow & Two-Developer Collaboration Guide

> **Canonical Reference** · Team Ownership: [TEAM_RESPONSIBILITIES.md](../../TEAM_RESPONSIBILITIES.md) · Contributing Rules: [CONTRIBUTING.md](../development/CONTRIBUTING.md) · Execution Plan: [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md)

This guide defines the practical GitHub workflow for our 2-developer full-stack team (**Dev 1 — Track A** and **Dev 2 — Track B** in [TEAM_RESPONSIBILITIES.md](../../TEAM_RESPONSIBILITIES.md), with both developers working equally across `backend/` and `frontend/`). Commands are written for **Windows PowerShell**.

---

## 1. Phase-Branch Integration Model

This repository uses a **Phase-Branch Integration Model** anchored on `main`, rather than maintaining a permanent `develop` branch.

| Branch Pattern | Purpose | Branched From | Merged Into | Lifetime |
| :--- | :--- | :--- | :--- | :--- |
| **`main`** | Always-green, verified milestone releases | — | — (via Phase PR only) | Permanent |
| **`phase/phase-<N>-<slug>`** | Integration branch for the active 1–2 week phase (e.g., `phase/phase-0.1-stabilization-and-journey`, `phase/phase-1-api-frontend-foundation`) | `main` | `main` (via verified Phase PR) | 1–2 weeks (1 phase) |
| **`feature/<area>-<slug>`** | Individual developer feature work (e.g., `feature/llm-usage-tracker`, `feature/ui-workflow-dag`) | Active `phase/...` | Active `phase/...` (via PR) | 1–4 days |
| **`fix/<area>-<slug>`** | Bug fixes & test hardening (e.g., `fix/llm-ollama-semaphore`, `fix/sandbox-timeout`) | Active `phase/...` | Active `phase/...` (via PR) | Hours–2 days |
| **`test/<area>-<slug>`** | Test corpora, E2E/regression suites & acceptance verification (e.g., `test/red-team-corpus`, `test/mvp-e2e-axe`) | Active `phase/...` | Active `phase/...` (via PR) | Hours–3 days |
| **`docs/<slug>`** | Standalone documentation & ADR updates (e.g., `docs/phase-1-api-contracts`) | Active `phase/...` (or `main` for urgent doc typos) | Active `phase/...` (or `main`) | Hours–2 days |
| **`chore/<slug>`** | Tooling, CI, dependency bumps (e.g., `chore/github-actions-ci`) | Active `phase/...` | Active `phase/...` | Hours–1 day |

### Why Phase Branches Beat a Permanent `develop` Branch for 2 Developers

1. **Zero branch rot**: With 2 developers building sequential 1–1.5 week phases, a permanent `develop` branch accumulates half-finished cross-phase work and makes `main` stale.
2. **Clean milestone isolation**: Every phase starts cleanly from verified `main`. Both developers integrate daily into the active `phase/...` branch without destabilizing `main`.
3. **Auditable phase releases**: Each `phase/...` -> `main` PR captures all tests, docs, and [CHANGELOG.md](../../CHANGELOG.md) updates for that milestone.

---

## 2. Main Branch Protection (GitHub Settings)

Configure protection on `main` under **GitHub Repository -> Settings -> Rules -> Rulesets** (or classic **Branches -> Branch protection rules**):

- **Target branch**: `main`
- **Require a pull request before merging**: **ON** (Required approvals: `1`, Dismiss stale approvals on new pushes: **ON**, Require conversation resolution: **ON**)
- **Require status checks to pass before merging**: **ON** once GitHub Actions CI is enabled (Require branches up to date: **ON**; checks: `backend-lint`, `backend-test`, plus `frontend-check` starting Phase 1)
- **Block force pushes**: **ON**
- **Restrict deletions**: **ON**
- **Do not allow bypassing**: **ON** once both developers are active

> [!NOTE]
> **GitHub Free on Private Repositories**: GitHub Free enforces server-side rulesets automatically on **public** repositories, whereas **private** repositories on the Free plan do not enforce rulesets unless upgraded to Pro/Team. If the repo stays private on GitHub Free, treat these rules as a strict team agreement: never push directly to `main`, always open a PR, and wait for your partner's approval before merging.

---

## 3. Pull Request Workflow & Template

### PR Size & Merge Rules

- **Size target**: Keep PRs **under 400 changed lines** (excluding `uv.lock`, `pnpm-lock.yaml`, or generated OpenAPI files). Split larger changes into **Contract PR -> Implementation PR -> Tests/Docs PR**.
- **Draft PRs**: Open a Draft PR early when proposing shared contract changes (`config.py`, Pydantic schemas, API payloads) or tracking a multi-commit phase branch.
- **Merge strategy**:
  - `feature/`, `fix/`, `test/`, `docs/`, `chore/` -> active `phase/...`: **Squash and merge** (delete merged branch).
  - `phase/...` -> `main`: **Create a merge commit** (or squash with a full milestone summary) once all phase exit criteria pass.

### Standard PR Description Template

Save or paste this template when opening PRs (can also be added as `.github/PULL_REQUEST_TEMPLATE.md`):

```markdown
## Summary
- **Phase / Task**: Phase X.Y — <short task name>
- **What changed**: <1–3 concise bullet points>

## AI Engineering Concept Demonstrated (Mandatory Cross-Learning Note)
> Write 2 sentences explaining the AI engineering, systems, or architecture concept demonstrated in this PR so both developers can explain the entire system in technical interviews.

## Shared Contracts Touched
- [ ] None
- [ ] `config.py` / `.env.example`
- [ ] Pydantic schemas / `FactoryState` / DB migrations / OpenAPI contracts (coordinated with partner)

## Local Verification
- [ ] `uv run ruff check src tests` (0 errors)
- [ ] `uv run ruff format --check src tests` (formatted)
- [ ] `uv run pytest -v` (all tests pass; paste count)
- [ ] Frontend checks (Phase 1+: `pnpm lint`, `pnpm tsc --noEmit`, `pnpm test`, `pnpm build`)
- [ ] Checked `git diff --cached --name-only` — zero secrets, `.env`, `.venv`, or `logs/` committed
```

### Cross-Developer Review Checklist

When reviewing your partner's PR, verify:

1. **Scope & readability**: Diff is focused (< 400 LOC) and easy to follow.
2. **Type safety & contracts**: Cross-module payloads use Pydantic v2 `BaseModel` (no untyped `dict[str, Any]` across boundaries); Python 3.12 type annotations are complete.
3. **Architecture boundaries**: LLM provider SDKs (`google`, `groq`, `ollama`, `litellm`) stay strictly inside `backend/src/ai_factory/llm/`.
4. **Deterministic tests**: New features and bug fixes include fast, mocked `pytest` unit tests ($0 API quota, zero live network required).
5. **Security & secrets**: Zero hardcoded keys, zero unredacted secret logging, zero unsafe host shell/path operations.
6. **Docs & learning**: The 2-sentence *"AI Engineering Concept Demonstrated"* note is clear, and affected docs or [CHANGELOG.md](../../CHANGELOG.md) are updated.

---

## 4. Rotating Phase Integrator & Shared Contract Protocol

### Rotating Phase Integrator

Assign one developer as **Phase Integrator** per phase (alternating: e.g., Developer 1 for odd phases, Developer 2 for even phases):

- **Phase kickoff**: Cuts `phase/phase-<N>-<slug>` from up-to-date `main` and pushes it so both developers branch from the same commit.
- **Mid-phase**: Reviews shared contract PRs promptly and keeps the phase branch green.
- **Phase close**: Runs the full end-to-end phase verification suite, updates `PROJECT_STATUS.md` and [CHANGELOG.md](../../CHANGELOG.md), and opens the `phase/phase-<N>-<slug>` -> `main` PR. **The other developer reviews and approves the merge into `main`.**

### 3-Step Contract-First Rule for Shared Files

Shared contract files are `backend/src/ai_factory/config.py`, [.env.example](../../.env.example), `backend/src/ai_factory/llm/schemas.py`, `FactoryState`, SQLAlchemy models / Alembic migrations, FastAPI OpenAPI schemas / SSE event types, and `backend/pyproject.toml`.

1. **Agree & PR first**: Open a small contract PR (< 100 LOC) changing only the schema/interface and docs before coding dependent features.
2. **Partner sign-off**: The other developer reviews and approves within 24 hours.
3. **Merge & sync**: Merge into `phase/phase-<N>-...`, notify your partner, and both developers merge the updated phase branch into their feature branches before building on top.

---

## 5. Conventional Commits Specification

```text
<type>(<scope>): <concise imperative lowercase summary>

[optional body explaining WHY, not just WHAT]
```

- **Allowed Types**:
  - `feat` — New user-facing or internal capability
  - `fix` — Bug fix or resilience/edge-case repair
  - `docs` — Documentation, ADRs, README, changelog updates
  - `test` — Adding or strengthening unit/integration tests without changing production behavior
  - `refactor` — Code restructuring with no behavior change
  - `chore` — Build config, `.gitignore`, dependencies, repo housekeeping
  - `perf` — Latency, memory, or token-efficiency improvement
  - `ci` — GitHub Actions workflows or automated quality checks
- **Allowed Scopes**:
  `llm`, `orchestrator`, `agents`, `sandbox`, `tools`, `rag`, `evals`, `api`, `db`, `ui`, `docs`, `env`, `ci`
- **Examples**:
  - `feat(llm): enforce local ollama semaphore across cloud-to-local fallbacks`
  - `feat(llm): add code-aware token estimator and provider vs estimated usage tracking`
  - `fix(llm): redact api keys recursively in nested exceptions and query strings`
  - `test(llm): add deterministic 429, 500, 503, timeout, and cooldown fallback tests`
  - `docs(env): document explicit openrouter fallback model settings in .env.example`

---

## 6. Conflict Prevention & Step-by-Step Resolution (Windows PowerShell)

### Daily Conflict Prevention

1. Fetch updates at the start of every session (`git fetch origin`).
2. Stay within your assigned phase tasks / vertical slice in [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md) and [TEAM_RESPONSIBILITIES.md](../../TEAM_RESPONSIBILITIES.md) so both developers avoid editing the same backend or frontend files concurrently.
3. Keep PRs small (< 400 LOC) and merge every 1–3 days.

### Updating Your Feature Branch & Resolving Conflicts

> [!TIP]
> **Merge vs. Rebase for Beginners**: Use **`git merge origin/phase/...`** when updating a feature branch that is already pushed or shared—it never rewrites history and never requires force-pushing. Only use `git rebase` on local, unpushed commits (never force-push `main` or `phase/*`).

```powershell
# Step 1: Save your local edits in a commit first
git status
git add <your-files>
git commit -m "chore(llm): save work in progress before syncing phase branch"

# Step 2: Fetch latest commits from GitHub
git fetch origin

# Step 3: Merge the active phase branch into your feature branch
git merge origin/phase/phase-0.1-stabilization-and-journey
```

If Git reports `CONFLICT (content): Merge conflict in <file>`:

```powershell
# Step 4: List conflicted files
git status
```

5. **Edit each conflicted file in VS Code** (use **Accept Current Change**, **Accept Incoming Change**, or **Accept Both Changes**), keeping the right logic from both sides and **deleting all three marker lines** (`<<<<<<<`, `=======`, `>>>>>>>`).
6. **Verify tests and lint BEFORE completing the merge**:
   ```powershell
   cd backend
   uv run ruff check src tests
   uv run pytest -v
   cd ..
   ```
7. **Mark resolved, commit, and push**:
   ```powershell
   git add <resolved-file-1> <resolved-file-2>
   git commit
   git push
   ```
8. **Emergency escape hatch** (if a conflict looks messy and you want to reset cleanly to Step 1):
   ```powershell
   git merge --abort
   ```

---

## 7. Pre-Merge Verification Commands

### Backend Checks (Phase 0+ — Run from `backend/`)

```powershell
cd backend

# 1. Lint (0 errors required)
uv run ruff check src tests

# 2. Formatting check (run `uv run ruff format src tests` to auto-fix)
uv run ruff format --check src tests

# 3. Unit tests (fast, mocked HTTP, $0 API cost)
uv run pytest -v

# 4. Optional live gateway diagnostic (when changing config/gateway/CLI)
uv run python -m ai_factory.llm.cli status
uv run python -m ai_factory.llm.cli smoke --alias local --structured
```

### Frontend Checks (Phase 1+ — Run from `frontend/`)

```powershell
cd frontend
pnpm lint
pnpm tsc --noEmit
pnpm test
pnpm build
```

*(When FastAPI endpoints change in Phase 1+, regenerate API types from `/openapi.json` via `openapi-typescript` and commit the updated types.)*

---

## 8. Secret Safety Checklist

Never commit any of the following (verify they stay ignored in `.gitignore`):

| Category | Forbidden Files / Patterns | Safe Alternative |
| :--- | :--- | :--- |
| **Environment secrets** | `.env`, `.env.local`, `.env.*.local` | Commit only [.env.example](../../.env.example) with blank placeholders |
| **API keys & tokens** | `AIza...` (Gemini), `gsk_...` (Groq), `sk-or-v1-...` (OpenRouter), `ghp_`/`gho_`/`github_pat_` (GitHub) | Store only in local `.env` or OS keyring; load via `pydantic.SecretStr` |
| **Virtual environments** | `.venv/`, `backend/.venv/`, `frontend/node_modules/` | Reproducible via `uv sync` and `pnpm install --frozen-lockfile` + lockfiles |
| **Runtime artifacts & logs** | `logs/`, `*.log`, `logs/llm_usage.jsonl`, `workspaces/`, `*.db`, `*.sqlite3` | Local-only; never tracked in Git |
| **Local scratch & model weights** | Ollama GGUF blobs, `.swarm/`, `.vscode/`, `.idea/` | Keep Ollama in system store; never commit `.swarm/` |

### Pre-Commit Secret Scan (Windows PowerShell)

```powershell
# Check staged file names for forbidden paths (.env, .venv, logs, .swarm)
git diff --cached --name-only

# Scan staged diff for common API key prefixes (must return NO matches)
git diff --cached | Select-String -Pattern "AIza[0-9A-Za-z\-_]{15,}|gsk_[0-9A-Za-z]{15,}|sk-or-v1-[0-9A-Za-z]{15,}|gh[pousr]_[0-9A-Za-z]{15,}"
```

### If a Secret Is Accidentally Committed

1. **Before `git push`**: Remove the secret, `git add` the cleaned file, run `git commit --amend`, and verify with `git show`.
2. **After `git push` (Treat as Compromised Immediately)**:
   - **Immediately revoke and regenerate** the key in Google AI Studio / Groq Console / OpenRouter / GitHub (rewriting history does not undo automated scraping).
   - Remove the secret from the branch and coordinate a history scrub (`git filter-repo`) before merging to `main`.
   - Confirm `SecretRedactingFilter` and `.gitignore` prevent recurrence.
