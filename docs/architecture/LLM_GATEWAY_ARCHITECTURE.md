# LLM Gateway Architecture — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)
> Diagram: [LLM_GATEWAY_FLOW.md](../diagrams/LLM_GATEWAY_FLOW.md)

## 1. Design Goal

Agents must **never** be coupled to a single LLM vendor SDK. Because this project operates on a **$0 budget**, no single free hosted provider can sustain an entire multi-agent build alone. The **LLM Gateway** (`backend/src/ai_factory/llm/`) provides:

1. **Provider Abstraction** via `litellm.Router`.
2. **Logical Model Aliases** (`reasoning`, `coder`, `fast`, `local`) so agents request *capabilities*, not vendor strings.
3. **Automatic Rate-Limit Cooldowns & Fallbacks** on `429`, `5xx`, or timeouts.
4. **Dual Execution Modes**: `CLOUD_FREE` (cloud primary + Ollama fallback) and `LOCAL_ONLY` (100% offline Ollama).
5. **Hardware-Safe Local Concurrency**: Enforces a single local Ollama request semaphore (`max_local_concurrency=1`) so CPU-first inference on 16 GB RAM never thrashes.
6. **Typed Structured Outputs**: First-class Pydantic v2 schema validation with bounded retry on malformed JSON.

---

## 2. Logical Alias Routing Table

| Alias | Intended Tasks | Primary (`CLOUD_FREE`) | Secondary Fallback | Tertiary / Offline Fallback | Max Prompt Budget |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`reasoning`** | Spec & Architecture, Code Review, Complex Debugging | Google Gemini Flash / Pro Free | OpenRouter `:free` | Ollama `qwen2.5-coder:3b` (or `7b`) | 32,000 tokens (cloud) / 6,000 (local) |
| **`coder`** | File edits, `SEARCH/REPLACE` diffs, Test writing | Google Gemini Flash Free | Groq (`qwen`/`gpt-oss`) | Ollama `qwen2.5-coder:3b` | 16,000 tokens (cloud) / 4,096 (local) |
| **`fast`** | Triage, JSON formatting, log summarization | Groq Free (1,000 RPD) | Gemini Flash-Lite Free | Ollama `qwen2.5-coder:3b` | **≤ 6,000 tokens** (protects Groq 8K TPM!) |
| **`local`** | Offline dev, CI unit tests, private code | Ollama `qwen2.5-coder:3b` | Ollama `qwen2.5-coder:7b` (if installed) | None (fail fast) | 4,096–8,192 tokens |

---

## 3. Resilience & Rate-Limit Strategy

- **Cooldown Window**: On `RateLimitError (429)` or `ServiceUnavailableError (503)`, `litellm.Router` marks that deployment unhealthy for `cooldown_time=60` seconds and immediately routes to the next fallback alias.
- **Retry-After Respect**: Exponential backoff with jitter for transient network glitches (`num_retries=2` per provider before failover).
- **Pre-Flight Token Guard**: Estimates prompt tokens before dispatch. If a `"fast"` request exceeds 6,000 tokens, the gateway automatically promotes it to `"coder"` (Gemini) instead of triggering a guaranteed `429` on Groq's 8,000 TPM cap.
- **Structured Output Validation**: When `response_model: type[BaseModel]` is passed, the gateway requests JSON output, validates via `response_model.model_validate_json()`, and on `ValidationError` appends the exact Pydantic error message for up to 2 corrective retries.
- **Telemetry Hook**: Every call returns an `LLMResponse` containing `content`, `parsed`, `provider`, `model`, `prompt_tokens`, `completion_tokens`, `latency_ms`, and `fallback_used` for logging and OpenTelemetry spans.
