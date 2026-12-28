# Free LLM Providers & Local Models Research (Verified Late 2026)

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)
> Budget Constraint: **$0 API Spend** · Target Local Machine: **Windows, Intel i5 12th Gen, 16 GB RAM, CPU-first**

## 1. Verified Free Hosted APIs (No Credit Card Required)

| Provider | Official Docs | Free Models | Documented Free Limits | Context | Tool Calling / JSON | Data Privacy & Terms | Role in Our Gateway |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Google Gemini API (AI Studio)** | https://ai.google.dev/gemini-api/docs/rate-limits | Gemini Flash, Flash-Lite, Pro variants *(verify live list in AI Studio)* | Per-project: Flash ~**5–15 RPM**, Pro ~**5 RPM / ~100 RPD**, ~**250K TPM**; resets midnight PT | 128K–1M+ | Excellent native tool calling & JSON Schema | Prompts used for Google training outside EEA/UK/CH; **never send secrets** | **Primary** for `reasoning` & `coder` aliases |
| **Groq** | https://console.groq.com/docs/rate-limits | `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`, Llama variants | Org-wide: **30 RPM**, **1,000 RPD**, **8,000 TPM**, **200,000 TPD** on primary chat models | 32K–128K | Good native tool calling & JSON mode | OpenAI-compatible; **8K TPM** requires compact prompts (≤6K) | **Primary** for `fast` alias; fallback for `coder` |
| **OpenRouter (`:free`)** | https://openrouter.ai/docs/api-reference/limits | Rotating `:free` community models via `openrouter/free` | **20 RPM**, **50 RPD** on $0 accounts *(1,000 RPD only after $10 lifetime credit purchase)*; resets 00:00 UTC | Varies (32K–128K+) | Varies by upstream model | Failed calls count toward 50 RPD cap; upstream models rotate | **Optional Fallback** for `reasoning` |
| **SambaNova Cloud** | https://docs.sambanova.ai/ | Open-weight previews (e.g., GPT-OSS 120B, Gemma 4 31B) | **20 RPM**, **20 RPD**, **200,000 TPD** | Varies | Supported on major models | Tight 20 RPD cap | Emergency fallback only |
| **Cloudflare Workers AI** | https://developers.cloudflare.com/workers-ai/platform/pricing/ | Small open-weight LLMs & embedding models | **10,000 Neurons/day** (resets 00:00 UTC) | 8K–128K | Supported on select models | Hard daily neuron cap | Optional edge fallback (local `fastembed` preferred for embeddings) |

---

## 2. Local Open-Weight Inference (Ollama — CPU-First)

- **Official Site**: https://ollama.com/
- **API**: OpenAI-compatible at `http://localhost:11434/v1` — **unlimited requests, $0 cost, 100% private**.
- **Recommended Models for Intel i5 12th Gen + 16 GB RAM (No Dedicated GPU)**:
  1. **`qwen2.5-coder:3b`** *(Primary Local)*: ~2 GB quantized footprint, responsive on CPU, conservative `num_ctx=4096`–`8192`. Ideal for Phase 0 testing, offline development, and simple code edits.
  2. **`qwen2.5-coder:7b`** *(Optional Experimental)*: ~4.7–5.5 GB quantized footprint, noticeably stronger code/JSON compliance, slower tokens/sec on CPU.
  3. **Excluded**: 14B and 32B models (require 10–24 GB VRAM/RAM and stall CPU-only laptops).

---

## 3. Providers Explicitly Verified as NOT Free-API Viable (Late 2026)

- **GitHub Models**: **Officially retired July 30, 2026.**
- **Mistral API**: Free Mode includes **no direct API usage** (`HTTP 402`); only Le Chat consumer web UI has ~25 messages/day.
- **Hugging Face Inference Providers**: Free users receive **$0.00** monthly credits (requires prepaid credits or $9/mo PRO).
- **Cerebras Cloud**: Free Trial requires a verified payment method for promotional credits.
