# Environment Setup & Developer Guide (Windows)

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)
> Target Machine: **Windows 11/10 · Intel Core i5 12th Gen · 16 GB RAM · Intel Integrated Graphics (CPU-first)**

## 1. Strict Isolation Policy

- **Python**: Managed exclusively via **`uv`** inside `backend/.venv` (Python 3.12). Never run global `pip install`.
- **Node.js / Frontend** *(Phase 3+)*: Managed exclusively inside `frontend/node_modules` with committed lock files.
- **Secrets**: Stored in project-local `.env` (gitignored); only `.env.example` is committed.
- **Infrastructure** *(Phase 1+)*: PostgreSQL (`pgvector`), Redis, and Arize Phoenix run in isolated project Docker Compose containers.
- **Ollama**: Local model weights stay in Ollama's standard model directory, completely separate from `.venv`.

---

## 2. Prerequisites & Tooling

| Tool | Purpose | Required Phase |
| :--- | :--- | :--- |
| **Git** | Version control & Git worktrees | Phase 0 |
| **`uv`** | Fast isolated Python 3.12 + virtual env manager | Phase 0 |
| **Ollama** | CPU-first local LLM inference (`qwen2.5-coder:3b`) | Phase 0 |
| **Docker Desktop** | Hardened code sandbox + Postgres/Redis/Phoenix | Phase 1+ |
| **Node.js 20/22 LTS + npm** | Next.js + TypeScript frontend | Phase 3+ |

---

## 3. Reproducible Setup Commands (Reference for Collaborator)

> Note: On the primary dev machine, ORCA automates these steps during Phase 0 setup. Your collaborator can reproduce the exact environment with these commands:

```powershell
# 1. Clone repository
git clone <repo-url> AI-AGENT-SYSTEM
cd AI-AGENT-SYSTEM

# 2. Configure local environment variables
Copy-Item .env.example .env
# Edit .env to add your free GEMINI_API_KEY, GROQ_API_KEY, and optional OPENROUTER_API_KEY

# 3. Install isolated Python 3.12 environment via uv
cd backend
uv sync --python 3.12

# 4. Pull CPU-friendly local Ollama model
ollama pull qwen2.5-coder:3b

# 5. Verify installation & run Phase 0 tests
uv run pytest
uv run ruff check src tests
uv run python -m ai_factory.llm.cli status
```

---

## 4. Hardware Optimization Notes (16 GB RAM, CPU-First)

- Default local model is **`qwen2.5-coder:3b`** (~2 GB RAM footprint) with a conservative **4,096–8,192 token** context window.
- Optional experimental model: **`qwen2.5-coder:7b`** (~5 GB RAM, noticeably slower on CPU; close heavy browser tabs/Docker containers when testing).
- Never pull 14B or 32B models locally on 16 GB RAM without a dedicated GPU.
- `LLM_LOCAL_MAX_CONCURRENCY=1` is enforced in `config.py` to prevent CPU thrashing.

---

## 5. Troubleshooting

- **`uv` not found**: Install via `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` and restart terminal.
- **Ollama connection refused (`localhost:11434`)**: Ensure the Ollama desktop app or `ollama serve` is running in the background.
- **Groq `429` on large prompts**: Groq free tier caps at 8,000 TPM; ensure `LLM_GROQ_MAX_PROMPT_TOKENS=6000` so larger prompts automatically promote to Gemini Free.
