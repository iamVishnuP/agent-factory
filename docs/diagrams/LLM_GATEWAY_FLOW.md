# Diagram — Provider-Independent LLM Gateway Flow

```mermaid
flowchart LR
    Caller["Agent Node (Spec / Planner / Engineer / QA / Reviewer)"] --> Guard["Pre-Flight Token Guard (Estimate Tokens)"]
    Guard --> Mode{"LLM_MODE"}

    Mode -->|"LOCAL_ONLY"| LocalSem["Local Concurrency Semaphore (max=1 for 16GB CPU)"]
    LocalSem --> Ollama["Ollama Local (qwen2.5-coder:3b / 7b)"]

    Mode -->|"CLOUD_FREE"| Router["LiteLLM Router (Cooldowns + Fallbacks)"]
    Router -->|"alias: reasoning / coder"| Gemini["Primary: Google Gemini Free Tier"]
    Router -->|"alias: fast (<=6K tok)"| Groq["Primary: Groq Free Tier (8K TPM cap)"]

    Gemini -->|"429 / 5xx -> 60s Cooldown"| OpenRouter["Fallback: OpenRouter :free"]
    Groq -->|"429 / 5xx -> 60s Cooldown"| Gemini
    OpenRouter -->|"429 / Unavailable"| LocalSem

    Gemini --> Validate["Pydantic v2 Schema Validator (Retry <=2x on error)"]
    Groq --> Validate
    OpenRouter --> Validate
    Ollama --> Validate

    Validate --> Response["Typed LLMResponse + Telemetry Log (Tokens, Latency, Provider)"]
```
