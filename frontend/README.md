# AI-AGENT-SYSTEM Frontend (`frontend/`)

Next.js App Router + React 19 + strict TypeScript + Tailwind CSS v4 command-centre UI managed via `pnpm`.

## Prerequisites

- Node.js 22+ and `pnpm`
- Copy `.env.local.example` to `.env.local` if overriding `NEXT_PUBLIC_API_BASE_URL` or enabling MSW (`NEXT_PUBLIC_USE_MSW=true`).

## Quick Start (PowerShell)

```powershell
cd frontend
pnpm install

# Start the development server (connects to FastAPI at http://localhost:8000 by default)
pnpm dev
```

To run completely offline against MSW mock handlers:

```powershell
$env:NEXT_PUBLIC_USE_MSW = "true"
pnpm dev
```

## OpenAPI Type Generation

TypeScript API types in `src/lib/api/schema.d.ts` are generated directly from the repository root `openapi.json`:

```powershell
cd frontend
pnpm gen:api
```

## Verification Commands

```powershell
cd frontend
pnpm lint
pnpm typecheck
pnpm test
pnpm build
```

## Playwright Smoke Tests

Install Chromium once, then run the E2E smoke suite against either an MSW-backed server or the live FastAPI + Next.js stack:

```powershell
cd frontend
pnpm exec playwright install chromium
pnpm test:e2e
```
