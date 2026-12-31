"use client";

import Link from "next/link";
import { Cpu, FolderGit2, Server } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useProjects, useProviders, useReady } from "@/lib/api/hooks";

export function DashboardOverview() {
  const { data: projectsData, isLoading: projectsLoading } = useProjects(false);
  const { data: providersData, isLoading: providersLoading } = useProviders();
  const { data: readyData } = useReady();

  const availableProviders =
    providersData?.providers.filter((item) => item.available).length ?? 0;
  const totalProviders = providersData?.providers.length ?? 4;

  return (
    <div className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-3">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Active Projects
            </CardTitle>
            <FolderGit2 className="h-4 w-4 text-accent" aria-hidden="true" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-semibold tabular-nums">
              {projectsLoading ? "—" : (projectsData?.total ?? 0)}
            </p>
            <p className="mt-1 text-xs text-secondary-foreground">
              Path-jailed workspaces under WORKSPACES_DIR
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Available Providers
            </CardTitle>
            <Cpu className="h-4 w-4 text-status-passed" aria-hidden="true" />
          </CardHeader>
          <CardContent>
            <p className="text-2xl font-semibold tabular-nums">
              {providersLoading ? "—" : `${availableProviders} / ${totalProviders}`}
            </p>
            <p className="mt-1 text-xs text-secondary-foreground">
              Mode: <span className="font-mono">{providersData?.llm_mode ?? "CLOUD_FREE"}</span>
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Control Plane Readiness
            </CardTitle>
            <Server className="h-4 w-4 text-status-running" aria-hidden="true" />
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2">
              <Badge variant={readyData?.ready ? "passed" : "hitl"}>
                {readyData?.status ?? "checking"}
              </Badge>
              <span className="text-xs text-secondary-foreground">
                Ollama {readyData?.checks.ollama_reachable ? "reachable" : "offline"}
              </span>
            </div>
            <p className="mt-2 text-xs text-secondary-foreground">
              Gateway requests:{" "}
              <span className="font-mono tabular-nums">
                {providersData?.usage_summary.total_requests ?? 0}
              </span>
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Provider Health Strip */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Provider Health Strip</CardTitle>
          <Link href="/providers" className="text-xs text-accent hover:underline">
            View details
          </Link>
        </CardHeader>
        <CardContent>
          <div className="flex flex-wrap gap-2">
            {(providersData?.providers ?? []).map((provider) => {
              const cooldown = provider.cooldown_remaining_seconds ?? 0;
              const variant =
                cooldown > 0
                  ? "hitl"
                  : provider.available
                    ? "passed"
                    : "muted";
              return (
                <Badge key={provider.provider} variant={variant} className="px-3 py-1">
                  <span className="capitalize">{provider.provider}</span>
                  {cooldown > 0 ? (
                    <span className="font-mono">
                      ({Math.ceil(cooldown)}s cooldown)
                    </span>
                  ) : provider.available ? (
                    <span>ready</span>
                  ) : (
                    <span>unconfigured</span>
                  )}
                </Badge>
              );
            })}
            {!providersData && !providersLoading ? (
              <p className="text-xs text-secondary-foreground">
                Unable to load provider telemetry from API.
              </p>
            ) : null}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
