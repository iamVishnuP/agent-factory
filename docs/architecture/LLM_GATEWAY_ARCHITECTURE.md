# LLM Gateway Architecture — AI-AGENT-SYSTEM

> Parent Document: [DEVELOPMENT_JOURNEY.md](../DEVELOPMENT_JOURNEY.md)
> Diagram: [LLM_GATEWAY_FLOW.md](../diagrams/LLM_GATEWAY_FLOW.md) · Provider Quotas: [FREE_LLM_PROVIDER_RESEARCH.md](../research/FREE_LLM_PROVIDER_RESEARCH.md) · Config Reference: [ENVIRONMENT_SETUP.md](../reference/ENVIRONMENT_SETUP.md)

## 1. Design Goal

Agents must **never** be coupled to a single LLM vendor SDK. Because this project operates on a **$0 budget**, no single free hosted provider can sustain an entire multi-agent build alone. The **LLM Gateway** (`backend/src/ai_factory/llm/`) provides:

1. **Provider Abstraction** via `litellm.Router` as a single-target execution adapter.
2. **Logical Model Aliases** (`reasoning`, `coder`, `fast`, `local`) so agents request *capabilities*, not vendor strings.
3. **Gateway-Owned Deterministic Dispatch, Cooldowns & Fallbacks** on `429`, `5xx`, timeouts, and auth failures.
4. **Dual Execution Modes**: `CLOUD_FREE` (cloud primary + Ollama fallback) and `LOCAL_ONLY` (100% offline Ollama).
5. **Per-Target Local Concurrency Semaphore**: Enforces `LLM_LOCAL_MAX_CONCURRENCY=1` across **both** direct `local` calls and cloud-to-local fallbacks so CPU-first inference on 16 GB RAM never thrashes.
6. **Code- & Unicode-Aware Token Budgeting + Actual vs. Estimated Telemetry**: Protects Groq's 8,000 TPM cap and records accurate usage without fabricating missing provider counts.
7. **Typed Structured Outputs**: First-class Pydantic v2 schema validation with bounded corrective retries on malformed JSON.

---

## 2. Logical Alias Routing Table

| Alias | Intended Tasks | Primary (`CLOUD_FREE`) | Secondary Fallback | Tertiary / Offline Fallback | Max Prompt Budget |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`reasoning`** | Spec & Architecture, Code Review, Complex Debugging | Google Gemini Flash / Pro Free | `openrouter_free` -> `openrouter_free_N` | Ollama `qwen2.5-coder:3b` (or `7b`) | 32,000 tokens (cloud) / 6,000 (local) |
| **`coder`** | File edits, `SEARCH/REPLACE` diffs, Test writing | Google Gemini Flash Free | Groq (`fast`) -> `openrouter_free` -> `openrouter_free_N` | Ollama `qwen2.5-coder:3b` | 16,000 tokens (cloud) / 4,096 (local) |
| **`fast`** | Triage, JSON formatting, log summarization | Groq Free (1,000 RPD) | Gemini Flash-Lite (`gemini_fast`) -> `openrouter_free` -> `openrouter_free_N` | Ollama `qwen2.5-coder:3b` | **<= 6,000 tokens** (protects Groq 8K TPM!) |
| **`local`** | Offline dev, CI unit tests, private code | Ollama `qwen2.5-coder:3b` | Ollama `qwen2.5-coder:7b` (if configured) | None (fail fast) | 4,096–8,192 tokens |

---

## 3. Phase 0.1 Gateway-Owned Candidate Dispatch & Resilience

Rather than delegating retries, cooldowns, and fallback traversal to opaque `litellm.Router` internals, **`LLMGateway` owns the candidate traversal loop** (`DeploymentTarget` chain per alias) while configuring `litellm.Router` for single-target execution (`fallbacks=[]`, `num_retries=0`, `cooldown_time=0`, `allowed_fails=999`):

- **Per-Target Ollama Semaphore (`_local_semaphore`)**: `_invoke_target` checks `target.is_local` (`ollama/` or `ollama_chat/`) on every single dispatch attempt. Both direct `local` / `LOCAL_ONLY` calls and cloud-to-local fallbacks acquire `self._local_semaphore` immediately around `asyncio.wait_for(self._router.acompletion(...), timeout=settings.request_timeout_seconds)` and release it cleanly before any retry backoff sleep. Concurrent cloud calls do not contend on `_local_semaphore`.
- **Deterministic Error Classification (`classify_error`)**:
  - `429` (`rate_limit`) and `401`/`403` (`auth_error`): `0` retries on the failing target; immediate cooldown (honoring valid numeric `Retry-After` headers or `LLM_COOLDOWN_SECONDS`) and immediate failover.
  - `500`, `502`/`503`/`504`, `timeout`, `connection_error`, and unexpected transient exceptions: retry up to `LLM_NUM_RETRIES` times on the same target, then enter cooldown and fail over.
  - `ContextWindowExceededError`: skip to the next fallback without placing the target in cooldown.
  - `400`/`422` (`bad_request`): fail fast with `0` retries, no cooldown, and no fallback.
- **Model-Keyed Cooldowns**: Cooldown expirations are keyed by canonical `target.model` (e.g., `gemini/gemini-2.5-flash`) so aliases sharing a deployment respect cooldowns automatically, queried via `is_in_cooldown()` / `get_cooldown_remaining()`, and fail fast (`AllTargetsInCooldown`) if every candidate in the chain is cooling down.
- **Pre-Flight & Fallback-Time Groq Guard**: `resolve_effective_alias` promotes `"fast"` requests exceeding `LLM_GROQ_MAX_PROMPT_TOKENS` (default `6000`) to `"coder"`, and fallback traversal also skips `"fast"` (without triggering cooldown) if a `"coder"` failover reaches Groq with an oversized prompt.
- **Explicit OpenRouter Configuration**: `LLM_OPENROUTER_FREE_MODEL` plus ordered, deduplicated `LLM_OPENROUTER_FALLBACK_MODELS` (`Settings.resolved_openrouter_models()`, normalized with the `openrouter/` prefix) register sequentially as `openrouter_free`, `openrouter_free_1`, `openrouter_free_2`, ... ahead of `local`.
- **Accurate Attribution**: Known gateway provider prefixes (`gemini`, `groq`, `openrouter`, `ollama`, `ollama_chat`) and normalized model comparisons prevent false `fallback_used` flags on prefix-stripped responses or OpenRouter upstream slugs.

---

## 4. Token Estimation, Actual vs. Estimated Usage & Usage Tracking

- **Code- & Unicode-Aware Token Estimator (`ai_factory/llm/tokens.py`)**: Replaces naive `chars / 3.5` with a deterministic, zero-network $O(N)$ estimator that scores camelCase/identifier sub-tokens, multi-char operators, ASCII punctuation, indentation/newlines, numeric runs, CJK/Hangul/Kana (`1.5` tokens/char), and supplementary-plane emojis (`2.5` tokens/char), plus chat framing overhead (`4` tokens/message + `3` conversation tokens). Never invokes `tiktoken.get_encoding()` over the network at runtime.
- **Actual vs. Estimated `TokenUsage` (`ai_factory/llm/schemas.py`)**: Never fabricates `0` when provider usage is absent. `prompt_tokens`, `completion_tokens`, and `total_tokens` are `int | None` (populated only from valid provider-reported counts), paired with always-populated `estimated_prompt_tokens`, `estimated_completion_tokens`, `estimated_total_tokens`, and `usage_source` (`"provider"` | `"estimated"` | `"mixed"`).
- **Structured Output Validation**: When `response_model: type[BaseModel]` is passed, the gateway extracts JSON (including fenced/prose-wrapped payloads via `extract_json_payload`), validates via `response_model.model_validate_json()`, performs up to `LLM_STRUCTURED_OUTPUT_RETRIES` (default `2`) corrective retries on `ValidationError`, and merges multi-attempt `TokenUsage` cleanly via `merge_token_usage`.
- **Lightweight `UsageTracker` (`ai_factory/llm/usage.py`)**: Thread-safe and async-safe bounded in-memory ring buffer (`max_records=10_000`) recording one `UsageRecord` per gateway call (provider, model, aliases, actual vs. estimated tokens, latency, success, `error_type`, `retry_count`, `structured_retries`, `fallback_used`) with optional append-only JSONL persistence via `LLM_USAGE_LOG_PATH` (metadata only—no prompts, responses, or secrets; zero database required).
- **Redacted Failures**: All `LLMGatewayError` exceptions scrub messages through `redact_secrets` and raise `from None` so provider URLs/headers containing API keys never leak in `__cause__` tracebacks.
