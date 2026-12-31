# Changelog

All notable changes to **AI-AGENT-SYSTEM** are documented here. This follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Conventional Commits](https://www.conventionalcommits.org/).

## [Unreleased]

### Added
- **Phase 1 — Backend API Foundation, Project Workspaces & Frontend Foundation (Both Tracks Complete):**
  - Architecture Decision Records: `docs/adr/ADR-001-api-layering.md` and `docs/adr/ADR-002-frontend-foundation.md`.
  - FastAPI control plane (`backend/src/ai_factory/api/`): app factory with lifespan wiring, strict CORS, `X-Request-ID` correlation + secret-redacting access logging middleware, RFC 7807 `application/problem+json` exception handlers, `/health`, `/ready`, `/api/v1/providers`, path-jailed `WorkspaceManager` with atomic `project.json` metadata, `ProjectRepository` protocol + in-memory implementation, and `/api/v1/projects` CRUD routes.
  - Deterministic OpenAPI exporter (`scripts/export_openapi.py`) and committed `openapi.json` snapshot.
  - Next.js App Router command-centre frontend (`frontend/`): React 19, strict TypeScript, Tailwind CSS v4 `@theme` OKLCH design tokens (dark default + light theme), shadcn/ui Radix primitives, 13-screen collapsible navigation shell wrapped in `<MotionConfig reducedMotion="user">`, `openapi-typescript` + `openapi-fetch` + TanStack Query pipeline, Projects & Provider Status screens, MSW mock handlers, Vitest + RTL tests, Playwright E2E smoke suite, and `backend/README.md` / `frontend/README.md`.
  - GitHub Actions CI workflow (`.github/workflows/ci.yml`) running parallel backend (`ruff`, `pytest`, OpenAPI drift check) and frontend (`pnpm gen:api` drift check, `eslint`, `tsc --noEmit`, `vitest`, `next build`) jobs, plus a Playwright live-stack E2E job (`e2e`) covering the command-centre smoke test against live FastAPI + Next.js.
  - Phase 1 follow-up hardening: rejected whitespace-only project names in `WorkspaceManager.validate_and_normalize_slug` (with regression tests in `test_workspace_manager.py` and `test_api.py`), ignored generated `frontend/next-env.d.ts` in `frontend/eslint.config.mjs`, and merged latest `origin/main` Discord notification workflows.
- Created `docs/PHASE_0_1_STABILIZATION_REPORT.md` documenting all six Phase 0.1 gateway hardening changes (`2.1`–`2.6`), independent review defect remediations, full verification results (`55 passed` tests, `ruff check` and `ruff format --check` clean, live Ollama and OpenRouter structured smoke verification), and known limitations.
- Unified `docs/DEVELOPMENT_JOURNEY.md` as the primary phased execution guide for both developers, covering completed foundations and planned Phases 1–15.
- Consolidated canonical stack, environment, and Git guidance under `docs/reference/`.
- Organized superseded master documentation, roadmap, and Phase 0 implementation plan under `docs/archive/` with historical archive notices.

### Changed
- Rebalanced `docs/DEVELOPMENT_JOURNEY.md` (Phases 1–15), `TEAM_RESPONSIBILITIES.md`, `README.md`, and `docs/reference/GIT_WORKFLOW.md` from a single-layer split (Dev 1 backend / Dev 2 frontend) to **equal full-stack ownership** where both developers work ~50% on backend/AI and ~50% on frontend/UI in every phase (`269 h` BE / `257 h` FE for Dev 1; `257 h` BE / `270 h` FE for Dev 2; `0.16%` total-hours variance).
- Marked Phase 0.1 **Complete & Verified** in `PROJECT_STATUS.md` (with `55/55` passing unit tests, clean lint/formatting, live Ollama/OpenRouter smoke verification, and Gemini/Groq live smoke tests noted as skipped pending API keys), updated `README.md` and `TEAM_RESPONSIBILITIES.md`, and confirmed readiness for Phase 1 approval.
- Remediated Phase 0.1 independent review defects (`logging_config.py` quoted JSON/dict redaction and `%`-format/traceback fixes, `test_gateway_resilience.py` async local concurrency test, `tokens.py` $O(N)$ matching) and applied `ruff format` cleanly across all 15 backend source and test files.
- Repaired active documentation links and standardized feature branch naming to `feature/`.

## [2026-12-28] — Phase 0 and v1.0 Blueprint History

### Added
- **Documentation Package (v1.0 Blueprint):** Created the 25-section master documentation and supporting architecture, development, design, research, and Mermaid diagram documents, along with the root project files.
- **Phase 0 (Completed):** Established isolated Python 3.12 environment and Ollama `qwen2.5-coder:3b`; implemented the provider-independent LiteLLM gateway for Gemini, Groq, OpenRouter, and local Ollama, including token guard, cooldown/fallback, local concurrency, secret-redacting logging, CLI, and the recorded nine passing unit tests and smoke checks.
