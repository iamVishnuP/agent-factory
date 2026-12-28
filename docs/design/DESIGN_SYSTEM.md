# Design System — AI-AGENT-SYSTEM

> Parent Document: [AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md](../AI_AGENT_SYSTEM_MASTER_DOCUMENTATION.md)

## 1. Visual Direction & Theme Strategy

- **Aesthetic**: *Precision Telemetry Dark* (default) + *Crisp Technical Light* (first-class supported theme).
- **Styling Engine**: **Tailwind CSS v4** (`@theme` CSS-first tokens in OKLCH color space) + **shadcn/ui** (Radix UI primitives) + **Lucide React** icons.

### Semantic Color Tokens (Dark Mode Primary)

| Token | Role | Hex / OKLCH Direction |
| :--- | :--- | :--- |
| `--bg-canvas` | Main command-centre background | Deep obsidian slate (`#090B10`) |
| `--bg-surface` | Panels, cards, workflow canvas | Elevated charcoal (`#111520`) |
| `--border-subtle` | Hairline 1px grid & panel dividers | Translucent slate (`rgba(148, 163, 184, 0.14)`) |
| `--accent-primary` | Active orchestrator / primary CTA | Electric cyan-indigo (`#38BDF8` / `#6366F1`) |
| `--status-running` | Active executing agent node | Pulsing cyan (`#22D3EE`) |
| `--status-passed` | Verified pytest / approved gate | Emerald (`#10B981`) |
| `--status-hitl` | Human approval required | Warm amber (`#F59E0B`) |
| `--status-failed` | Sandbox test failure / error | Rose red (`#F43F5E`) |

---

## 2. Typography

- **UI & Headings**: `Inter` or `Geist Sans` (clean geometric legibility, tabular numerals `tabular-nums` for token counts & latencies).
- **Code, Logs & Telemetry**: `JetBrains Mono` or `Geist Mono` (13px–14px, 1.5 line-height, ligatures optional).
- **Scale**: Display `28px` → Section `20px` → Card Title `15px` → Body `14px` → Telemetry/Badge `12px`.

---

## 3. Core Component Primitives

1. **Agent Status Pill**: Shows role icon, state (`idle`, `running`, `waiting_hitl`, `passed`, `failed`), active model alias, and elapsed timer.
2. **Proof-Backed HITL Review Card**: Structured card with 3 tabs (*Summary*, *Git Diff*, *Test Proof*), risk severity tag, feedback textarea, and primary **Approve** / secondary **Request Changes** buttons.
3. **Custom React Flow Agent Node**: Compact 240px card displaying role title, active `SKILL.md` badge, live token counter, retry badge (`1/3`), and color-coded status border.
4. **Provider Health Strip**: Displays real-time status dots for `Gemini Free`, `Groq Free`, `OpenRouter`, and `Ollama (Local)` including active cooldown countdowns.
