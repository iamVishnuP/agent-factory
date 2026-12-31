"use client";

import * as React from "react";
import { Archive, FolderPlus, RefreshCw } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Input, Textarea } from "@/components/ui/input";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { useToast } from "@/components/ui/toast";
import { ApiProblemError } from "@/lib/api/client";
import { useArchiveProject, useCreateProject, useProjects } from "@/lib/api/hooks";

const TRAVERSAL_PATTERN = /(\.\.|\/|\\)/;

export function ProjectsView() {
  const [includeArchived, setIncludeArchived] = React.useState(false);
  const [dialogOpen, setDialogOpen] = React.useState(false);
  const [name, setName] = React.useState("");
  const [slug, setSlug] = React.useState("");
  const [description, setDescription] = React.useState("");
  const [targetStack, setTargetStack] = React.useState<"fastapi" | "fullstack">("fastapi");
  const [llmMode, setLlmMode] = React.useState<"CLOUD_FREE" | "LOCAL_ONLY">("CLOUD_FREE");
  const [formError, setFormError] = React.useState<string | null>(null);

  const { toast } = useToast();
  const { data, isLoading, isError, error, refetch } = useProjects(includeArchived);
  const createMutation = useCreateProject();
  const archiveMutation = useArchiveProject();

  function resetForm() {
    setName("");
    setSlug("");
    setDescription("");
    setTargetStack("fastapi");
    setLlmMode("CLOUD_FREE");
    setFormError(null);
  }

  async function handleCreateSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmedName = name.trim();
    const trimmedSlug = slug.trim();

    if (!trimmedName) {
      setFormError("Project name is required.");
      return;
    }
    if (TRAVERSAL_PATTERN.test(trimmedName) || (trimmedSlug && TRAVERSAL_PATTERN.test(trimmedSlug))) {
      setFormError("Project name and slug must not contain path traversal characters (.. / \\).");
      return;
    }

    setFormError(null);
    try {
      const created = await createMutation.mutateAsync({
        name: trimmedName,
        slug: trimmedSlug || null,
        description: description.trim(),
        target_stack: targetStack,
        llm_mode: llmMode,
      });
      toast({
        title: "Project workspace created",
        description: `Created ${created.name} (${created.slug})`,
        variant: "success",
      });
      resetForm();
      setDialogOpen(false);
    } catch (err) {
      const message =
        err instanceof ApiProblemError
          ? err.message
          : err instanceof Error
            ? err.message
            : "Could not create project.";
      setFormError(message);
      toast({
        title: "Failed to create project",
        description: message,
        variant: "error",
      });
    }
  }

  async function handleArchive(projectId: string, projectName: string) {
    try {
      await archiveMutation.mutateAsync(projectId);
      toast({
        title: "Project archived",
        description: `${projectName} has been marked archived.`,
        variant: "default",
      });
    } catch (err) {
      toast({
        title: "Archive failed",
        description: err instanceof Error ? err.message : "Unable to archive project.",
        variant: "error",
      });
    }
  }

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
        <div>
          <h1 className="text-[28px] font-semibold leading-tight tracking-tight">Projects</h1>
          <p className="mt-1 text-sm text-secondary-foreground">
            Manage path-jailed workspaces backed by FastAPI{" "}
            <code className="font-mono text-xs text-foreground">/api/v1/projects</code>.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button
            type="button"
            variant="outline"
            size="sm"
            onClick={() => setIncludeArchived((prev) => !prev)}
          >
            {includeArchived ? "Hide Archived" : "Show Archived"}
          </Button>
          <Button type="button" variant="outline" size="sm" onClick={() => void refetch()}>
            <RefreshCw className="h-3.5 w-3.5" aria-hidden="true" />
            Refresh
          </Button>

          <Dialog
            open={dialogOpen}
            onOpenChange={(open) => {
              setDialogOpen(open);
              if (!open) {
                setFormError(null);
              }
            }}
          >
            <DialogTrigger asChild>
              <Button type="button">
                <FolderPlus className="h-4 w-4" aria-hidden="true" />
                New Project
              </Button>
            </DialogTrigger>
            <DialogContent>
              <DialogHeader>
                <DialogTitle>Create Project Workspace</DialogTitle>
                <DialogDescription>
                  Allocates a validated workspace directory inside WORKSPACES_DIR with atomic{" "}
                  <code className="font-mono text-xs">project.json</code> metadata.
                </DialogDescription>
              </DialogHeader>

              <form onSubmit={handleCreateSubmit} className="space-y-4">
                <div className="space-y-1.5">
                  <label htmlFor="project-name" className="text-xs font-medium text-foreground">
                    Project Name
                  </label>
                  <Input
                    id="project-name"
                    name="name"
                    placeholder="e.g. Billing Microservice"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                  />
                </div>

                <div className="space-y-1.5">
                  <label htmlFor="project-slug" className="text-xs font-medium text-foreground">
                    Workspace Slug <span className="text-muted-foreground">(optional)</span>
                  </label>
                  <Input
                    id="project-slug"
                    name="slug"
                    placeholder="auto-derived from name"
                    value={slug}
                    onChange={(e) => setSlug(e.target.value)}
                    className="font-mono text-xs"
                  />
                </div>

                <div className="space-y-1.5">
                  <label
                    htmlFor="project-description"
                    className="text-xs font-medium text-foreground"
                  >
                    Description
                  </label>
                  <Textarea
                    id="project-description"
                    name="description"
                    placeholder="Brief requirements or goal for this software factory project"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                  />
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1.5">
                    <label htmlFor="project-stack" className="text-xs font-medium text-foreground">
                      Target Stack
                    </label>
                    <select
                      id="project-stack"
                      value={targetStack}
                      onChange={(e) => setTargetStack(e.target.value as "fastapi" | "fullstack")}
                      className="flex h-9 w-full rounded-md border border-border-strong bg-canvas px-3 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent"
                    >
                      <option value="fastapi">FastAPI (Python)</option>
                      <option value="fullstack">Full-Stack (Phase 10)</option>
                    </select>
                  </div>

                  <div className="space-y-1.5">
                    <label htmlFor="project-mode" className="text-xs font-medium text-foreground">
                      LLM Mode
                    </label>
                    <select
                      id="project-mode"
                      value={llmMode}
                      onChange={(e) =>
                        setLlmMode(e.target.value as "CLOUD_FREE" | "LOCAL_ONLY")
                      }
                      className="flex h-9 w-full rounded-md border border-border-strong bg-canvas px-3 text-sm text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent"
                    >
                      <option value="CLOUD_FREE">CLOUD_FREE</option>
                      <option value="LOCAL_ONLY">LOCAL_ONLY</option>
                    </select>
                  </div>
                </div>

                {formError ? (
                  <p role="alert" className="rounded-md border border-status-failed/50 bg-status-failed/10 px-3 py-2 text-xs text-status-failed">
                    {formError}
                  </p>
                ) : null}

                <DialogFooter>
                  <Button
                    type="button"
                    variant="outline"
                    onClick={() => setDialogOpen(false)}
                  >
                    Cancel
                  </Button>
                  <Button type="submit" disabled={createMutation.isPending}>
                    {createMutation.isPending ? "Creating…" : "Create Project"}
                  </Button>
                </DialogFooter>
              </form>
            </DialogContent>
          </Dialog>
        </div>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Workspaces ({data?.total ?? 0})</CardTitle>
          <CardDescription>
            Active projects are stored in memory in Phase 1 and backed by atomic{" "}
            <code className="font-mono text-xs">project.json</code> files on disk.
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <p className="py-8 text-center text-sm text-secondary-foreground">
              Loading project workspaces…
            </p>
          ) : isError ? (
            <div
              role="alert"
              className="rounded-md border border-status-failed/50 bg-status-failed/10 p-4 text-sm text-status-failed"
            >
              Failed to load projects: {error instanceof Error ? error.message : "Unknown error"}
            </div>
          ) : !data || data.items.length === 0 ? (
            <div className="py-10 text-center">
              <p className="text-sm font-medium text-foreground">No projects yet</p>
              <p className="mt-1 text-xs text-secondary-foreground">
                Create your first project workspace to initialize a jailed folder under{" "}
                <code className="font-mono">WORKSPACES_DIR</code>.
              </p>
            </div>
          ) : (
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Project</TableHead>
                  <TableHead>Workspace Slug</TableHead>
                  <TableHead>Stack</TableHead>
                  <TableHead>LLM Mode</TableHead>
                  <TableHead>Status</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {data.items.map((project) => (
                  <TableRow key={project.id}>
                    <TableCell>
                      <div className="font-medium text-foreground">{project.name}</div>
                      {project.description ? (
                        <div className="text-xs text-secondary-foreground">
                          {project.description}
                        </div>
                      ) : null}
                    </TableCell>
                    <TableCell className="font-mono text-xs text-secondary-foreground">
                      {project.slug}
                    </TableCell>
                    <TableCell>
                      <Badge variant="default">{project.target_stack}</Badge>
                    </TableCell>
                    <TableCell>
                      <Badge variant="accent" className="font-mono">
                        {project.llm_mode}
                      </Badge>
                    </TableCell>
                    <TableCell>
                      <Badge variant={project.status === "active" ? "passed" : "muted"}>
                        {project.status}
                      </Badge>
                    </TableCell>
                    <TableCell className="text-right">
                      {project.status === "active" ? (
                        <Button
                          type="button"
                          variant="ghost"
                          size="sm"
                          disabled={archiveMutation.isPending}
                          onClick={() => void handleArchive(project.id, project.name)}
                        >
                          <Archive className="h-3.5 w-3.5" aria-hidden="true" />
                          Archive
                        </Button>
                      ) : (
                        <span className="text-xs text-muted-foreground">Archived</span>
                      )}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
