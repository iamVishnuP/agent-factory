# Phase 0.1 Stabilization Report — AI-AGENT-SYSTEM

**Date:** 2026-12-29  
**Branch:** `phase/phase-0.1-stabilization-and-journey`  
**Verification Baseline Commit:** `95fae60` (code & tests) · `70e5e7c` (Wave 3 documentation alignment)  
**Status:** **Completed & Verified — Ready for Phase 1 Approval**

---

## 1. Executive Summary & Phase 0.1 Acceptance Sign-Off

Phase 0.1 stabilized the provider-independent LLM Gateway (`backend/src/ai_factory/llm/`), logging redaction (`backend/src/ai_factory/logging_config.py`), and configuration (`backend/src/ai_factory/config.py`) while consolidating project execution into the unified two-developer plan ([Development Journey](DEVELOPMENT_JOURNEY.md)).

All six Phase 0 defects (`2.1` through `2.6`) identified during the Phase 0.1 backend audit have been resolved, reviewed by an independent code and security review, remediated, formatted, and verified:

- **Static Quality & Formatting:** `uv run ruff check src tests` (`0` errors) and `uv run ruff format --check src tests` (`15 files already formatted`) both exit `0`.
- **Deterministic Offline Unit Suite:** `uv run pytest -v` passes **55/55 tests** (`0` failed, `0` skipped in `12.89s`) across 6 unit test files, preserving all 9 original Phase 0 tests in `test_llm_gateway.py`.
- **Live Provider Verification:** `ai_factory.llm.cli status` confirms local Ollama `ONLINE` (`qwen2.5-coder:3b`) and OpenRouter configured (`YES`); structured Pydantic smoke tests passed end-to-end against both **Ollama** (`ollama/qwen2.5-coder:3b`) and **OpenRouter** (`particle-ai/particle-1:free`).
- **Skipped Cloud Checks (Expected):** Live **Gemini** and **Groq** smoke tests were skipped because `GEMINI_API_KEY` and `GROQ_API_KEY` are not configured in `.env` or the shell environment; their routing, token-guard, retry, and cooldown paths are verified deterministically via unit mocks.

**Acceptance Verdict:** **SIGN-OFF APPROVED FOR PHASE 0.1.** Ready to merge `phase/phase-0.1-stabilization-and-journey` into `main` and proceed to Phase 1.

---

## 2. Phase 0.1 Issues Identified & Code Changes Implemented (`2.1`–`2.6`)

### 2.1 Ollama Concurrency Control (`LLM_LOCAL_MAX_CONCURRENCY=1`)
- **Defect Identified:** In Phase 0, `LLMGateway._invoke_router()` only acquired `self._local_semaphore` when the primary model for the requested alias started with `ollama/`. When `LLM_MODE=CLOUD_FREE` requests failed over from Gemini, Groq, or OpenRouter to `local` inside `litellm.Router`, Ollama executed outside `self._local_semaphore`, permitting unbounded concurrent local inferences on 16 GB CPU-only hardware.
- **Changes Implemented:**
  - `backend/src/ai_factory/llm/gateway.py`:
    - Configured `litellm.Router` via `_build_router()` as a single-target execution adapter (`fallbacks=[]`, `num_retries=0`, `cooldown_time=0`, `allowed_fails=999`) and moved candidate traversal into `LLMGateway._dispatch_with_fallback()`.
    - Added `DeploymentTarget(target_name, provider, model, is_local)` and `is_local_model(model)` (matching `ollama/` and `ollama_chat/`).
    - Updated `_invoke_target()` to acquire `async with self._local_semaphore:` around `asyncio.wait_for(self._router.acompletion(...), timeout=self.settings.request_timeout_seconds)` on **every** dispatch whose `target.is_local` is `True` (covering direct `local` calls, `LOCAL_ONLY` mode, and `CLOUD_FREE` cloud-to-local fallbacks).
    - Ensured `self._local_semaphore` releases immediately on exception or timeout *before* retry backoff `await self._sleep(delay)`, and never blocks concurrent cloud (`target.is_local == False`) requests.

### 2.2 Deterministic Provider Failure, Retry, Cooldown & Fallback Handling
- **Defect Identified:** Retries, cooldowns, and fallback traversal occurred opaquely inside `litellm.Router`, blocking deterministic testing with fake clocks/routers and producing false `fallback_used` flags on prefix-stripped model names (e.g., `gemini-2.5-flash` vs. `gemini/gemini-2.5-flash`) or misattributed providers on OpenRouter routed slugs (e.g., `meta-llama/...`).
- **Changes Implemented:**
  - `backend/src/ai_factory/llm/gateway.py`:
    - Added `ErrorClassification`, `ErrorCategory`, `_extract_status_code()`, `_extract_retry_after()`, and `classify_error()` covering HTTP `429` (`rate_limit`: 0 retries, immediate cooldown honoring numeric `Retry-After`, immediate failover), `401`/`403` (`auth_error`: 0 retries, immediate cooldown + failover), `400`/`422` (`bad_request`: 0 retries, no cooldown, fail fast), `ContextWindowExceededError` (`context_window`: failover without cooldown), `500`/`502`/`503`/`504`/timeouts/connection errors (bounded `settings.num_retries` with exponential backoff before cooldown + failover).
    - Added model-keyed cooldown tracking (`self._cooldowns` keyed by canonical `target.model`), plus `candidate_chain()`, `is_in_cooldown()`, `get_cooldown_remaining()`, `cooldown_snapshot()`, `clear_cooldowns()`, and fast failure (`AllTargetsInCooldown`) when every candidate is cooling down.
    - Added injectable `clock` (`time.monotonic`), `sleep` (`asyncio.sleep`), and `retry_backoff_seconds` parameters to `LLMGateway.__init__()`.
    - Added fallback-time Groq token guard inside `_dispatch_with_fallback()` to skip `"fast"` (without cooling down Groq) when an oversized prompt fails over from `"coder"`.
    - Added `_KNOWN_PROVIDERS`, `_infer_provider()`, and `_models_match()` to eliminate false-positive `fallback_used` flags and preserve accurate provider attribution.
  - `backend/tests/unit/test_gateway_resilience.py` (new, 19 tests) & `backend/tests/unit/test_llm_gateway.py` (preserved all 9 original Phase 0 tests).

### 2.3 Code- & Unicode-Aware Token Estimation and Actual vs. Estimated Usage
- **Defect Identified:** Naive `chars / 3.5` underestimated dense source code, JSON, CJK text, and supplementary-plane emojis (risking Groq's 8,000 TPM `429` limit), while `TokenUsage` reported `0` when provider usage metadata was absent.
- **Changes Implemented:**
  - `backend/src/ai_factory/llm/tokens.py` (new): Implemented deterministic, zero-network $O(N)$ estimation via `estimate_text_tokens()` and `estimate_tokens()` (handling camelCase identifier sub-tokens, multi-character operators, ASCII punctuation, numeric runs, indentation/newlines, CJK/Hangul/Kana at `1.5` tokens/char, supplementary-plane emojis/symbols at `2.5` tokens/char, and chat framing overhead of `4` tokens/message + `3` conversation tokens), plus `build_token_usage()` and `merge_token_usage()`.
  - `backend/src/ai_factory/llm/schemas.py`: Added `UsageSource = Literal["provider", "estimated", "mixed"]`; updated `TokenUsage` so `prompt_tokens`, `completion_tokens`, and `total_tokens` are `int | None = None` (never fabricated from missing/zero counts), paired with always-populated `estimated_prompt_tokens`, `estimated_completion_tokens`, `estimated_total_tokens`, and convenience properties (`is_estimated`, `effective_prompt_tokens`, `effective_completion_tokens`, `effective_total_tokens`); added `retry_count` and `failed_targets` to `LLMResponse`.
  - `backend/src/ai_factory/llm/cli.py`: Updated `smoke` command output to display `usage_source`, `actual_tokens` (or `n/a`), `estimated_tokens`, `fallback_used`, `retry_count`, and `structured_retries`.
  - `backend/tests/unit/test_tokens.py` (new, 7 tests).

### 2.4 Explicit, Reproducible OpenRouter Configuration
- **Defect Identified:** Only a single `LLM_OPENROUTER_FREE_MODEL=openrouter/openrouter/free` setting existed, offering no secondary fallback list and lacking `.env.example` guidance on LiteLLM's double `openrouter/` prefix.
- **Changes Implemented:**
  - `backend/src/ai_factory/config.py`: Added `openrouter_fallback_models: Annotated[list[str], NoDecode]` (`LLM_OPENROUTER_FALLBACK_MODELS`) with `_parse_openrouter_fallback_models()` supporting comma-separated strings, JSON arrays, empty strings, and Python lists; added `Settings.resolved_openrouter_models()` to return ordered, deduplicated models normalized with the `openrouter/` prefix; updated `safe_summary()` with `openrouter_models` and `usage_log_enabled`; lowered `request_timeout_seconds` minimum bound (`ge=0.1`) for fast timeout unit tests.
  - `backend/src/ai_factory/llm/gateway.py`: Registered ordered OpenRouter models as `openrouter_free`, `openrouter_free_1`, `openrouter_free_2`, … ahead of `local` and exposed `resolved_openrouter_models()` in `provider_statuses()`.
  - `.env.example`: Documented LiteLLM's `openrouter/<upstream-slug>` naming convention, reproducible pinned examples, `LLM_OPENROUTER_FALLBACK_MODELS`, and OpenRouter's 20 RPM / 50 RPD `$0`-account limits.
  - `backend/tests/unit/test_config.py` (new, 7 tests).

### 2.5 Lightweight Database-Less Usage Tracking
- **Defect Identified:** No mechanism tracked per-request gateway telemetry (counts, success/failure rates, error types, retries, fallbacks, latency, or actual vs. estimated tokens).
- **Changes Implemented:**
  - `backend/src/ai_factory/llm/usage.py` (new): Implemented `UsageRecord`, `ProviderUsageSummary`, `UsageSummary`, and `UsageTracker` using a `threading.Lock()`-protected `collections.deque(maxlen=10_000)` with optional append-only JSONL persistence (`LLM_USAGE_LOG_PATH` in `config.py`). Disk `OSError` failures log a redacted warning without failing completions; records store metadata only (zero prompts, responses, or secrets).
  - `backend/src/ai_factory/llm/gateway.py` & `backend/src/ai_factory/llm/__init__.py`: Integrated `UsageTracker` across every success and failure path in `LLMGateway.complete()`, exposed `gateway.usage_tracker` and `gateway.usage_summary()`, and re-exported Phase 0.1 symbols in `ai_factory.llm.__init__`.
  - `backend/tests/unit/test_usage.py` (new, 5 tests).

### 2.6 Comprehensive Secret Protection
- **Defect Identified:** `SecretRedactingFilter` ignored non-`str` `record.args`, `extra={...}` fields, and `record.exc_info` tracebacks; regexes missed `Authorization: Bearer ...`, `x-api-key`/`x-goog-api-key`, JSON credential fields, and URL query strings (`?key=`, `&api_key=`); `LLMGatewayError` interpolated raw `{exc}` and chained `from exc`.
- **Changes Implemented:**
  - `backend/src/ai_factory/logging_config.py`: Added `REDACTED_PLACEHOLDER`, `SENSITIVE_KEY_NAMES`, `redact_secrets()`, `redact_object()` (recursive redaction across `str`, `bytes`/`bytearray`, `SecretStr`, `BaseException`, `Mapping`, `list`, `tuple`, `set`/`frozenset` with `_max_depth=12`), `redact_exception()`, and hardened `SecretRedactingFilter` to scrub `record.msg`, `record.args`, custom `extra` attributes, and `record.exc_info` (writing scrubbed tracebacks to `record.exc_text` and clearing `record.exc_info = None`).
  - `backend/src/ai_factory/llm/gateway.py`: Scrubbed all `LLMGatewayError` messages through `self._scrub()` and raised `from None` so raw provider URLs/headers never leak via `__cause__`; ensured `DeploymentTarget` holds no API keys.
  - `backend/tests/unit/test_secret_redaction.py` (new, 8 tests).

---

## 3. Independent Review Defects Caught & Remediated Before Sign-Off

An independent code and security review (`w3-code-review`) and initial verification pass (`w3-verify-tests`) flagged 3 Major code defects, 5 Minor notes, formatting drift in 3 files, and documentation alignment items. All were resolved before sign-off in commits `95fae60` and `70e5e7c`:

| ID | Component | Defect Caught | Remediation Applied |
| :--- | :--- | :--- | :--- |
| **M1** | `logging_config.py` | `redact_secrets()` missed quoted JSON and Python `dict` credential strings (`{"api_key": "..."}`, `{'x-goog-api-key': '...'}`, `{"Authorization": "Bearer ..."}`). | Added optional closing quote `['"]?` before `\s*[:=]` in the header/KV and authorization regexes; added regression assertions in `test_secret_redaction.py`. |
| **M2** | `logging_config.py` | `SecretRedactingFilter.filter()` mutated `%s` placeholders in `record.msg` before interpolation (raising `TypeError`), and `if record.exc_text:` re-scrubbed `exc_text` into `[REDACTED]]]`. | Formatted `record.getMessage()` before `redact_secrets()` when `record.args` is present (with `TypeError` fallback), changed `if record.exc_text:` to `elif record.exc_text:`, and added `(?!\[REDACTED\])` lookaheads for idempotency. |
| **M3** | `test_gateway_resilience.py` | `test_cloud_to_local_fallback_calls_are_serialized` used synchronous `completion(...)` objects for `"local"` and omitted `"openrouter_free"`, making `peak_local == 1` pass even if `_local_semaphore` were disabled. | Replaced `"local"` responses with `async def delayed_local()` yielding via `await asyncio.sleep(0)`, explicitly scripted `"openrouter_free"` `429` responses, removed dead setup, and asserted `router.calls.count("local") == 4` and `router.peak_local == 1`. |
| **Minor** | `logging_config.py`, `gateway.py`, `tokens.py` | Multi-value sensitive header containers skipped redaction; `.strip()` inconsistent on API keys in `gateway.py`; `tokens.py` used $O(N^2)$ `text[index:]` slicing, left `_WORD_RE` unused, and accepted `total_tokens=0` on non-zero sums. | Redacted elements inside sensitive-key sequences; stripped API keys consistently in `gateway.py`; switched `tokens.py` to `_ALPHA_RE.match(text, index)` / `_DIGIT_RE.match(text, index)`, removed `_WORD_RE`, added `provider_total > 0` check, and aligned `redact_exception()` docstring. |
| **Format** | `cli.py`, `gateway.py`, `test_gateway_resilience.py` | Initial `uv run ruff format --check src tests` failed (exit `1`) on 3 unformatted files. | Ran `uv run ruff format src tests` in commit `95fae60`; re-verified `15 files already formatted`. |
| **Docs** | Root & `docs/` Markdown | Wave 3 documentation review aligned status phrasing, reference tables, and archive headers across `DEVELOPMENT_JOURNEY.md`, `PROJECT_STATUS.md`, `reference/`, `CONTRIBUTING.md`, and `archive/`. | Resolved in commit `70e5e7c` and finalized in this report, `PROJECT_STATUS.md`, and `CHANGELOG.md`. |

---

## 4. Complete Post-Fix Verification Matrix

All checks below were executed after commit `95fae60` in `backend/`:

| # | Check | Command | Exit Code | Result & Observed Output |
| :--- | :--- | :--- | :---: | :--- |
| 1 | **Ruff lint** | `uv run ruff check src tests` | `0` | **PASSED** — `All checks passed!` (`0` errors) |
| 2 | **Ruff format check** | `uv run ruff format --check src tests` | `0` | **PASSED** — `15 files already formatted` |
| 3 | **Full Pytest suite** | `uv run pytest -v` | `0` | **PASSED** — **55 passed, 0 failed, 0 skipped** in `12.89s` |
| 4 | **Gateway CLI status** | `uv run python -m ai_factory.llm.cli status` | `0` | **PASSED** — Ollama `ONLINE` (`qwen2.5-coder:3b`), OpenRouter `Configured=YES`, Gemini `NO`, Groq `NO`, `Active LLM_MODE: CLOUD_FREE` |
| 5 | **Ollama live smoke test** | `uv run python -m ai_factory.llm.cli smoke --alias local --structured` | `0` | **PASSED** — `provider=ollama`, `model=ollama/qwen2.5-coder:3b`, `latency=21230ms`, `usage_source=provider`, `actual_tokens=295`, `estimated_tokens=373`, `fallback_used=False`, `retry_count=0`, `structured_retries=0`, `SmokeTestSpec` validated |
| 6 | **OpenRouter live smoke test** | `uv run python -m ai_factory.llm.cli smoke --alias reasoning --structured` | `0` | **PASSED** — `provider=openrouter`, `model=particle-ai/particle-1:free`, `latency=2815ms`, `usage_source=provider`, `actual_tokens=387`, `estimated_tokens=381`, `fallback_used=False`, `retry_count=0`, `structured_retries=0`, `SmokeTestSpec` validated |
| 7 | **Gemini & Groq live smoke tests** | *(skipped — no `GEMINI_API_KEY` or `GROQ_API_KEY` configured)* | `N/A` | **SKIPPED** — No keys in `.env` or environment; behavior verified deterministically via unit mocks |

### Unit Test Breakdown (`55 passed, 0 failed, 0 skipped`)

| Test File | Passed | Coverage Focus |
| :--- | :---: | :--- |
| `tests/unit/test_config.py` | 7 | OpenRouter fallback parsing/normalization/deduplication, timeout bounds, `usage_log_path`, `safe_summary()` |
| `tests/unit/test_gateway_resilience.py` | 19 | Direct & fallback Ollama semaphore serialization, non-blocking cloud concurrency, `429`/`500`/`503`/timeout/bad-request handling, fallback ordering, Groq fallback guard, fake-clock cooldowns, usage recording |
| `tests/unit/test_llm_gateway.py` | 9 | All 9 original Phase 0 gateway tests preserved |
| `tests/unit/test_secret_redaction.py` | 8 | Vendor/Bearer/header/query redaction, quoted JSON/dict credentials, recursive containers & `SecretStr`, `SecretRedactingFilter` `%`-formatting, `extra`, and traceback scrubbing |
| `tests/unit/test_tokens.py` | 7 | Empty/CJK/supplementary-emoji estimation, dense code vs. naive `chars/3.5`, framing overhead, non-fabricated missing/zero provider counts, `merge_token_usage()` |
| `tests/unit/test_usage.py` | 5 | FIFO cap & aggregation summary, JSONL round-trip, graceful `OSError` handling, thread-safe recording, `clear()` |
| **Total** | **55** | **100% pass rate (0 failed, 0 skipped)** |

---

## 5. Remaining Known Limitations

1. **Gemini & Groq Live Smoke Tests Pending Keys:** Live cloud smoke tests for Gemini and Groq were skipped because `GEMINI_API_KEY` and `GROQ_API_KEY` are not configured in `.env`. Both providers' routing, Groq's 6,000-token promotion guard, retries, and cooldown behavior are deterministically unit-tested via mocks; run `uv run python -m ai_factory.llm.cli smoke --alias fast --structured` once keys are added.
2. **Heuristic Offline Token Estimator:** `ai_factory/llm/tokens.py` implements a zero-network, model-agnostic heuristic rather than a model-specific BPE tokenizer (e.g., `tiktoken`), by design so `LOCAL_ONLY` mode and CI never depend on downloading vocabulary files at runtime. Actual token counts are used whenever returned by the provider (`usage_source="provider"`).
3. **In-Memory / JSONL Usage Telemetry Only:** `UsageTracker` (`ai_factory/llm/usage.py`) maintains a bounded in-memory ring buffer (`max_records=10_000`) with optional append-only JSONL logging (`LLM_USAGE_LOG_PATH`). Durable relational persistence (`llm_call_logs`) is deferred to Phase 2 (PostgreSQL).
4. **Local `gh` CLI Account Mismatch Note:** As documented in [Environment Setup](reference/ENVIRONMENT_SETUP.md), running `gh pr create` locally fails with `Could not resolve to a Repository` if the active `gh` CLI account does not match `iamVishnuP`. Run `gh auth status` / `gh auth switch`, or open the PR using the GitHub compare URL printed by `git push`.

---

## 6. Related Documentation

- [Development Journey](DEVELOPMENT_JOURNEY.md) — Canonical two-developer execution plan (Phases 0–15)
- [LLM Gateway Architecture](architecture/LLM_GATEWAY_ARCHITECTURE.md) — Target-level dispatch, resilience, token estimation, and usage tracking spec
- [Security & Sandboxing Architecture](architecture/SECURITY_ARCHITECTURE.md) — Threat model and four-layer Phase 0.1 secret redaction
- [Environment Setup & Configuration Reference](reference/ENVIRONMENT_SETUP.md) — Windows setup, `.env` variables, verification commands, and troubleshooting
- [Git Workflow & Two-Developer Collaboration Guide](reference/GIT_WORKFLOW.md) — Phase-branch integration model, PR checklists, and secret safety
- [Project Status](../PROJECT_STATUS.md) · [Changelog](../CHANGELOG.md)
