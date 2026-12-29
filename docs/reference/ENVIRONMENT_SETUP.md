# Environment Setup & Configuration Reference (Windows)

> **Canonical Reference** · Execution Plan: [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md) · Stack Overview: [TECHNOLOGY_STACK.md](TECHNOLOGY_STACK.md) · Git Workflow: [GIT_WORKFLOW.md](GIT_WORKFLOW.md)
> **Target Machine**: Windows 11/10 · Intel Core i5 12th Gen · 16 GB RAM · Intel Integrated Graphics (CPU-first)

This guide gets a fresh Windows laptop from zero to passing Phase 0.1 checks in under 15 minutes with zero global package pollution.

---

## 1. Strict Isolation Policy

1. **Python (`uv`)**: Managed exclusively inside `backend/.venv` (Python 3.12) via `uv`. Never run global `pip install`.
2. **Node.js / Frontend *(Phase 1+)***: Managed exclusively inside `frontend/node_modules` via `pnpm` with committed lockfiles (`pnpm-lock.yaml`).
3. **Secrets**: Stored strictly in project-local gitignored `.env`; only [.env.example](../../.env.example) is committed.
4. **Infrastructure *(Phased Docker Rollout)***: PostgreSQL (`pgvector`, Phase 2), the hardened code sandbox (Phase 3), Redis (Phase 7), and Arize Phoenix (Phase 12) run in isolated Docker Compose containers—skip Docker during Phase 0, Phase 0.1, and Phase 1.
5. **Local Models**: Ollama weights live in Ollama's native system directory, completely separate from `backend/.venv`.

---

## 2. Prerequisites by Phase

| Tool | Version Target | Required Phase | Install / Source | Verify Command |
| :--- | :--- | :--- | :--- | :--- |
| **Git** | `>= 2.40` | Phase 0 | https://git-scm.com/download/win | `git --version` |
| **`uv`** | `>= 0.5` | Phase 0 | `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 \| iex"` | `uv --version` |
| **Ollama** | Latest | Phase 0 | https://ollama.com/download/windows | `ollama --version` & `ollama list` |
| **GitHub CLI (`gh`)** | Latest | Recommended (Phase 0.1+) | https://cli.github.com/ (`winget install GitHub.cli`) | `gh --version` & `gh auth status` |
| **Docker Desktop** | Latest | Phase 2+ only *(skip for Phase 0.1 and Phase 1)* | https://www.docker.com/products/docker-desktop/ | `docker --version` |
| **Node.js 22 LTS + `pnpm`** | Node `22` LTS + `pnpm` | Phase 1+ only *(skip for Phase 0.1)* | https://nodejs.org/ & https://pnpm.io/ | `node --version` & `pnpm --version` |

---

## 3. Step-by-Step Reproducible Setup (Windows PowerShell)

```powershell
# 1. Clone the repository and enter the project directory
git clone https://github.com/iamVishnuP/agent-factory.git AI-AGENT-SYSTEM
cd AI-AGENT-SYSTEM

# 2. Check out the active phase branch (replace with current active branch if needed)
git checkout phase/phase-0.1-stabilization-and-journey

# 3. Create your local .env from the template
Copy-Item .env.example .env
# Edit .env to add your free GEMINI_API_KEY, GROQ_API_KEY, and optional OPENROUTER_API_KEY
# (Or set LLM_MODE=LOCAL_ONLY for 100% offline local development with zero API keys)

# 4. Sync the isolated Python 3.12 virtual environment via uv
# Note: Only run this to create or update the venv; skip if backend/.venv already passes tests
cd backend
uv sync --python 3.12

# 5. Pull the CPU-friendly local Ollama model (~1.9 GB)
ollama pull qwen2.5-coder:3b

# 6. Verify lint, formatting, unit tests, and gateway status
uv run ruff check src tests
uv run ruff format --check src tests
uv run pytest -v
uv run python -m ai_factory.llm.cli status
```

---

## 4. Environment Variables Reference (`.env.example` / `config.py`)

### Execution Mode & Free API Keys

| Variable | Default | Allowed / Format | Purpose |
| :--- | :--- | :--- | :--- |
| `LLM_MODE` | `CLOUD_FREE` | `CLOUD_FREE` \| `LOCAL_ONLY` | `CLOUD_FREE` routes to free hosted APIs with Ollama fallback; `LOCAL_ONLY` forces all aliases onto local Ollama offline. |
| `GEMINI_API_KEY` | `""` | Google AI Studio key | Primary key for `reasoning` and `coder`, plus `fast` fallback ([aistudio.google.com/apikey](https://aistudio.google.com/apikey)). |
| `GROQ_API_KEY` | `""` | Groq Console key | Primary key for `fast` and secondary `coder` fallback ([console.groq.com/keys](https://console.groq.com/keys)). |
| `OPENROUTER_API_KEY` | `""` | OpenRouter key (optional) | Optional fallback key for `:free` models ([openrouter.ai/keys](https://openrouter.ai/keys)). |

### Cloud Model Selections (Incl. Phase 0.1 OpenRouter Controls)

| Variable | Default | Format | Purpose |
| :--- | :--- | :--- | :--- |
| `LLM_GEMINI_REASONING_MODEL` | `gemini/gemini-2.5-flash` | LiteLLM model string | Model used by the `reasoning` alias. |
| `LLM_GEMINI_CODER_MODEL` | `gemini/gemini-2.5-flash` | LiteLLM model string | Model used by the `coder` alias. |
| `LLM_GEMINI_FAST_MODEL` | `gemini/gemini-2.5-flash-lite` | LiteLLM model string | Secondary Gemini target for `fast` when Groq hits limits or token guard. |
| `LLM_GROQ_FAST_MODEL` | `groq/llama-3.3-70b-versatile` | LiteLLM model string | Primary `fast` model and secondary `coder` fallback. |
| `LLM_OPENROUTER_FREE_MODEL` | `openrouter/openrouter/free` | `openrouter/<model-slug>` | Primary OpenRouter model. LiteLLM requires its `openrouter/` provider prefix before the OpenRouter slug (hence `openrouter/openrouter/free` for the auto-router, or e.g. `openrouter/qwen/qwen3-coder:free` for a pinned model). |
| `LLM_OPENROUTER_FALLBACK_MODELS` | `""` (`[]`) | Comma-separated string or JSON list | Ordered Phase 0.1 secondary OpenRouter fallbacks tried after `LLM_OPENROUTER_FREE_MODEL` before falling back to Ollama (missing `openrouter/` prefixes are normalized automatically). |

### Local CPU-First Ollama Settings

| Variable | Default | Format | Purpose |
| :--- | :--- | :--- | :--- |
| `OLLAMA_API_BASE` | `http://localhost:11434` | HTTP URL | Local Ollama server endpoint. |
| `LLM_LOCAL_PRIMARY_MODEL` | `ollama/qwen2.5-coder:3b` | `ollama/<tag>` | Daily CPU-first local model (~1.9 GB). |
| `LLM_LOCAL_OPTIONAL_MODEL` | `ollama/qwen2.5-coder:7b` | `ollama/<tag>` | Optional heavier local model (~5 GB RAM). |
| `LLM_LOCAL_NUM_CTX` | `4096` | `1024`–`16384` | Context window passed to local Ollama requests. |
| `LLM_LOCAL_MAX_CONCURRENCY` | `1` | `1`–`4` | Strictly enforced by an async semaphore on **both** direct `local` calls and cloud-to-local fallbacks (Phase 0.1). Keep at `1` on 16 GB RAM CPU-only machines. |

### Rate-Limit, Budget & Resilience Controls

| Variable | Default | Range | Purpose |
| :--- | :--- | :--- | :--- |
| `LLM_GROQ_MAX_PROMPT_TOKENS` | `6000` | `512`–`8000` | Pre-flight and fallback token guard that skips Groq (`8,000` TPM cap) and promotes to Gemini when estimated prompt tokens exceed this limit. |
| `LLM_COOLDOWN_SECONDS` | `60` | `5`–`600` | Cooldown window applied after `429`, `401`/`403`, or exhausted `5xx`/timeout retries (honors numeric `Retry-After` if present). |
| `LLM_NUM_RETRIES` | `2` | `0`–`5` | Retries per target on transient `5xx`, timeouts, or connection errors before cooldown and failover (`429` fails over immediately with 0 retries). |
| `LLM_REQUEST_TIMEOUT_SECONDS` | `90.0` | `0.1`–`300.0` (float) | Per-target request timeout enforced via `asyncio.wait_for`. Supports sub-second floats for deterministic unit tests. |
| `LLM_STRUCTURED_OUTPUT_RETRIES` | `2` | `0`–`5` | Corrective retries when `response_model` JSON parsing or Pydantic validation fails. |

### Logging & Phase 0.1 Usage Tracking

| Variable | Default | Format | Purpose |
| :--- | :--- | :--- | :--- |
| `LOG_LEVEL` | `INFO` | `DEBUG` \| `INFO` \| `WARNING` \| `ERROR` | Logging verbosity; all logs pass through `SecretRedactingFilter`. |
| `LLM_USAGE_LOG_PATH` | `None` (unset) | File path or empty | Optional Phase 0.1 append-only JSONL usage log (e.g., `logs/llm_usage.jsonl` in gitignored `logs/`). Stores metadata only (tokens, latency, provider, status)—no prompts, responses, or secrets, and no database required. |

---

## 5. Verification & Diagnostic Commands

Run from `backend/`:

```powershell
# 1. Fast offline quality gate ($0 API cost, zero network)
uv run ruff check src tests
uv run ruff format --check src tests
uv run pytest -v

# 2. Local gateway & Ollama readiness check
uv run python -m ai_factory.llm.cli status
uv run python -m ai_factory.llm.cli smoke --alias local --structured

# 3. Opt-in cloud smoke test (only when keys are configured in .env)
uv run python -m ai_factory.llm.cli smoke --alias fast --structured
```

`SecretRedactingFilter` scrubs API keys from logs, nested objects, URLs, and tracebacks automatically before terminal output.

---

## 6. Hardware Optimization Notes (16 GB RAM, CPU-First)

- Keep **`qwen2.5-coder:3b`** (~1.9–2 GB RAM footprint, `LLM_LOCAL_NUM_CTX=4096`) as the default local model.
- Treat **`qwen2.5-coder:7b`** (~5 GB RAM) as experimental only; close heavy browser tabs or Docker containers before testing it.
- Never pull 14B or 32B models locally without a dedicated GPU.
- Keep `LLM_LOCAL_MAX_CONCURRENCY=1` so concurrent agent tasks or simultaneous cloud-to-local fallbacks queue cleanly instead of thrashing CPU cores.

---

## 7. Windows Troubleshooting Guide

- **`uv` not recognized after install**: Run `powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"` and open a new PowerShell window so `PATH` updates.
- **Ollama connection refused (`localhost:11434`)**: Launch the Ollama desktop app from the Start Menu or run `ollama serve` in a separate terminal, then verify with `ollama list`.
- **Groq `429` on large prompts**: Ensure `LLM_GROQ_MAX_PROMPT_TOKENS=6000` is set in `.env`. Phase 0.1's content-aware estimator accounts for dense code/JSON and Unicode so oversized prompts promote to Gemini before hitting Groq's 8,000 TPM cap.
- **OpenRouter `429` / `503` or rotated `:free` model failure**: Free OpenRouter accounts are capped at 50 RPD (failed calls count toward the cap). Pin reliable `:free` slugs in `LLM_OPENROUTER_FREE_MODEL` and `LLM_OPENROUTER_FALLBACK_MODELS`, or let the gateway fail over automatically to local Ollama.
- **Git long-path or line-ending warnings on Windows**:
  ```powershell
  git config --global core.longpaths true
  git config --global core.autocrlf true
  ```
- **`gh pr create` fails with `Could not resolve to a Repository`**: Run `gh auth status` to verify the active `gh` account has access to the repository, then run `gh auth login` or `gh auth switch` to select the matching GitHub account (or open the compare URL printed after `git push` in your browser).
