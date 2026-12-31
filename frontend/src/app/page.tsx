import Link from "next/link";
import { ArrowRight, Cpu, FolderPlus, ShieldCheck } from "lucide-react";
import { DashboardOverview } from "@/components/dashboard/dashboard-overview";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export default function HomePage() {
  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-[28px] font-semibold leading-tight tracking-tight">
            AI Software Factory
          </h1>
          <p className="mt-1 text-sm text-secondary-foreground">
            Phase 1 Control Plane — path-jailed project workspaces and live $0 LLM Gateway telemetry.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button asChild>
            <Link href="/projects">
              <FolderPlus className="h-4 w-4" aria-hidden="true" />
              Manage Projects
            </Link>
          </Button>
          <Button asChild variant="outline">
            <Link href="/providers">
              <Cpu className="h-4 w-4" aria-hidden="true" />
              Provider Status
            </Link>
          </Button>
        </div>
      </div>

      <DashboardOverview />

      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <ShieldCheck className="h-4 w-4 text-accent" aria-hidden="true" />
              Contract-First Architecture
            </CardTitle>
            <CardDescription>
              OpenAPI types are generated directly from FastAPI via{" "}
              <code className="font-mono text-xs text-foreground">openapi-typescript</code>.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button asChild variant="ghost" size="sm" className="px-0 text-accent">
              <Link href="/projects">
                Open Projects Workspace <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Link>
            </Button>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Cpu className="h-4 w-4 text-status-running" aria-hidden="true" />
              $0 Multi-Provider Gateway
            </CardTitle>
            <CardDescription>
              Inspect live availability, cooldown countdowns, and token usage across Gemini, Groq,
              OpenRouter, and local Ollama.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button asChild variant="ghost" size="sm" className="px-0 text-accent">
              <Link href="/providers">
                Inspect Providers <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Link>
            </Button>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
