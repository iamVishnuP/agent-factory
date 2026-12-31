"use client";

import { RefreshCw } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useProviders } from "@/lib/api/hooks";

export function ProvidersView() {
  const { data, isLoading, isError, error, refetch } = useProviders();

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-[28px] font-semibold leading-tight tracking-tight">
            Model Providers
          </h1>
          <p className="mt-1 text-sm text-secondary-foreground">
            Live $0 LLM Gateway configuration, active cooldowns, and session token usage.
          </p>
        </div>

        <div className="flex items-center gap-2">
          {data ? (
            <Badge variant="accent" className="font-mono">
              Mode: {data.llm_mode}
            </Badge>
          ) : null}
          <Button type="button" variant="outline" size="sm" onClick={() => void refetch()}>
            <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
            Refresh
          </Button>
        </div>
      </div>

      {isLoading ? (
        <Card>
          <CardContent className="py-10 text-center text-sm text-secondary-foreground">
            Loading LLM Gateway provider telemetry…
          </CardContent>
        </Card>
      ) : isError ? (
        <Card>
          <CardContent className="py-6">
            <div
              role="alert"
              className="rounded-md border border-status-failed/50 bg-status-failed/10 p-4 text-sm text-status-failed"
            >
              Failed to load provider status:{" "}
              {error instanceof Error ? error.message : "Unknown error"}
            </div>
          </CardContent>
        </Card>
      ) : data ? (
        <>
          <div className="grid gap-4 md:grid-cols-2">
            {data.providers.map((provider) => {
              const cooldown = provider.cooldown_remaining_seconds ?? 0;
              const aliases = provider.aliases ?? [];
              const models = provider.models ?? [];
              const statusBadge =
                cooldown > 0 ? (
                  <Badge variant="hitl">
                    Cooldown {Math.ceil(cooldown)}s
                  </Badge>
                ) : provider.available ? (
                  <Badge variant="passed">Available</Badge>
                ) : provider.configured && provider.reachable === false ? (
                  <Badge variant="failed">Unreachable</Badge>
                ) : (
                  <Badge variant="muted">Not Configured</Badge>
                );

              return (
                <Card key={provider.provider}>
                  <CardHeader className="flex flex-row items-start justify-between gap-2">
                    <div>
                      <CardTitle className="capitalize">{provider.provider}</CardTitle>
                      <CardDescription className="mt-1">{provider.notes}</CardDescription>
                    </div>
                    {statusBadge}
                  </CardHeader>
                  <CardContent className="space-y-3 text-xs">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="text-muted-foreground">Aliases:</span>
                      {aliases.length > 0 ? (
                        aliases.map((alias) => (
                          <Badge key={alias} variant="default" className="font-mono text-[11px]">
                            {alias}
                          </Badge>
                        ))
                      ) : (
                        <span className="text-muted-foreground">none active</span>
                      )}
                    </div>

                    <div>
                      <span className="text-muted-foreground">Models:</span>
                      <div className="mt-1 flex flex-wrap gap-1.5">
                        {models.map((model) => (
                          <code
                            key={model}
                            className="rounded border border-border-subtle bg-canvas px-2 py-0.5 font-mono text-[11px] text-foreground"
                          >
                            {model}
                          </code>
                        ))}
                      </div>
                    </div>

                    <div className="grid grid-cols-3 gap-2 rounded-md border border-border-subtle bg-canvas p-2.5 tabular-nums">
                      <div>
                        <div className="text-[11px] text-muted-foreground">Requests</div>
                        <div className="font-mono text-sm font-semibold">
                          {provider.usage.request_count ?? 0}
                        </div>
                      </div>
                      <div>
                        <div className="text-[11px] text-muted-foreground">Tokens (Est/Act)</div>
                        <div className="font-mono text-sm font-semibold">
                          {provider.usage.actual_total_tokens ||
                            provider.usage.estimated_total_tokens ||
                            0}
                        </div>
                      </div>
                      <div>
                        <div className="text-[11px] text-muted-foreground">Avg Latency</div>
                        <div className="font-mono text-sm font-semibold">
                          {Math.round(provider.usage.avg_latency_ms ?? 0)} ms
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>

          <Card>
            <CardHeader>
              <CardTitle>Capability Routing Chains</CardTitle>
              <CardDescription>
                Ordered primary and fallback deployments resolved by LLMGateway.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead>Logical Alias</TableHead>
                    <TableHead>Deployment Chain (Primary → Fallback)</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {Object.entries(data.routing_aliases).map(([alias, chain]) => (
                    <TableRow key={alias}>
                      <TableCell className="font-mono text-xs font-semibold">{alias}</TableCell>
                      <TableCell className="font-mono text-xs text-secondary-foreground">
                        {chain.join(" → ")}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </CardContent>
          </Card>
        </>
      ) : null}
    </div>
  );
}
