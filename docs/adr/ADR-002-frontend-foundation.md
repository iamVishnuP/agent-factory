# ADR-002: Next.js App Router Frontend Foundation, Design Tokens, and Contract Pipeline

- **Status:** Accepted
- **Date:** 2026-12-31
- **Phase / Task:** Phase 1 — `P1-D2-01`
- **Owner:** Developer 2 (Full-Stack Track B) · **Reviewer:** Developer 1 (Full-Stack Track A)

## Context

Phase 1 establishes the `frontend/` command-centre shell for AI-AGENT-SYSTEM on a 16 GB RAM Windows laptop with Intel integrated graphics. The frontend must scale across 13 screens (including high-frequency SSE streaming, React Flow DAG visualization, and selective 3D in later phases) while remaining fast to develop, WCAG 2.1 AA accessible, and strictly aligned with FastAPI's OpenAPI contract.

## Decision

### 1. Next.js App Router Server vs. Client Component Boundaries
- Use **Next.js App Router + React 19 + strict TypeScript** (`"strict": true`, `"noUncheckedIndexedAccess": true`) managed with `pnpm` inside `frontend/`.
- Keep root layouts, static metadata, and page shells as **Server Components** by default.
- Isolate interactive panels, TanStack Query hooks, theme toggles, dialogs, and future SSE/React Flow/3D widgets inside explicit `'use client'` boundaries so hydration stays minimal and predictable.

### 2. Styling, OKLCH Tokens & Accessible Primitives
- Use **Tailwind CSS v4** CSS-first `@theme` configuration with OKLCH color tokens implementing *Precision Telemetry Dark* as the default theme and *Crisp Technical Light* as a first-class supported theme (per `docs/design/DESIGN_SYSTEM.md`).
- Build reusable UI primitives (`Button`, `Card`, `Dialog`, `Input`, `Table`, `Badge`, `Toast`) in `frontend/src/components/ui/` on top of accessible Radix UI patterns and `lucide-react` icons, targeting WCAG 2.1 AA keyboard navigation and `>= 4.5:1` text contrast.
- Wrap the application in Motion's `<MotionConfig reducedMotion="user">` so all transitions respect OS reduced-motion preferences from Day 1.

### 3. Contract-First API Pipeline & Offline Mocking
- Generate TypeScript API types directly from the repository root `openapi.json` into `frontend/src/lib/api/schema.d.ts` via `openapi-typescript` (`pnpm gen:api`).
- Wrap `openapi-fetch` in `frontend/src/lib/api/client.ts` configured via `NEXT_PUBLIC_API_BASE_URL` (defaulting to `http://localhost:8000`) and consume endpoints through **TanStack Query** (`QueryClientProvider`).
- Provide **MSW (Mock Service Worker)** handlers and fixtures in `frontend/src/mocks/` gated by `NEXT_PUBLIC_USE_MSW=true` so UI development, Vitest unit tests, and Playwright smoke tests work reliably both offline and against the live FastAPI server.

### 4. Low-RAM Developer Ergonomics (16 GB Windows Laptop)
- Keep Node/Next.js dev server memory bounded (no heavy 3D/graph bundles in Phase 1; selective dynamic imports with `ssr: false` reserved for later phases).
- Enforce `pnpm lint`, `pnpm tsc --noEmit`, `pnpm test` (Vitest + React Testing Library), and Playwright smoke checks in `.github/workflows/ci.yml`.

## Consequences

- **Positive:** Eliminates hand-written API types and schema drift; establishes accessible theming and navigation shell early so every subsequent phase plugs into a cohesive command centre.
- **Trade-offs:** Any FastAPI schema change requires re-running `scripts/export_openapi.py` and `pnpm gen:api`, which we enforce in CI to keep contracts honest.
