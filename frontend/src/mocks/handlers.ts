import { http, HttpResponse } from "msw";
import { API_BASE_URL, type ProjectCreate, type ProjectResponse } from "@/lib/api/client";
import { initialMockProjects, mockHealth, mockProviders, mockReady } from "./fixtures";

let projectsStore: ProjectResponse[] = [...initialMockProjects];

export function resetMockStore() {
  projectsStore = [...initialMockProjects];
}

function slugify(name: string): string {
  return name
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}

export const handlers = [
  http.get(`${API_BASE_URL}/health`, () => HttpResponse.json(mockHealth)),
  http.get(`${API_BASE_URL}/ready`, () => HttpResponse.json(mockReady)),
  http.get(`${API_BASE_URL}/api/v1/providers`, () => HttpResponse.json(mockProviders)),

  http.get(`${API_BASE_URL}/api/v1/projects`, ({ request }) => {
    const url = new URL(request.url);
    const includeArchived = url.searchParams.get("include_archived") === "true";
    const items = includeArchived
      ? projectsStore
      : projectsStore.filter((item) => item.status !== "archived");
    return HttpResponse.json({ items, total: items.length });
  }),

  http.post(`${API_BASE_URL}/api/v1/projects`, async ({ request }) => {
    const body = (await request.json()) as ProjectCreate;
    if (!body.name || /(\.\.|\/|\\)/.test(body.name)) {
      return HttpResponse.json(
        {
          type: "https://ai-factory.local/problems/invalid-workspace-path",
          title: "Invalid Workspace Path",
          status: 422,
          detail: "Project name must not contain path traversal characters.",
          instance: "/api/v1/projects",
        },
        { status: 422, headers: { "Content-Type": "application/problem+json" } }
      );
    }

    const slug = (body.slug?.trim().toLowerCase() || slugify(body.name)) || "project";
    if (projectsStore.some((item) => item.slug === slug)) {
      return HttpResponse.json(
        {
          type: "https://ai-factory.local/problems/conflict",
          title: "Resource Conflict",
          status: 409,
          detail: `A project with workspace slug '${slug}' already exists.`,
          instance: "/api/v1/projects",
        },
        { status: 409, headers: { "Content-Type": "application/problem+json" } }
      );
    }

    const now = new Date().toISOString();
    const created: ProjectResponse = {
      id: crypto.randomUUID(),
      name: body.name.trim(),
      slug,
      description: body.description?.trim() ?? "",
      target_stack: body.target_stack ?? "fastapi",
      llm_mode: body.llm_mode ?? "CLOUD_FREE",
      status: "active",
      workspace_path: slug,
      created_at: now,
      updated_at: now,
      archived_at: null,
    };
    projectsStore = [created, ...projectsStore];
    return HttpResponse.json(created, { status: 201 });
  }),

  http.delete(`${API_BASE_URL}/api/v1/projects/:projectId`, ({ params }) => {
    const projectId = String(params.projectId);
    const idx = projectsStore.findIndex((item) => item.id === projectId);
    if (idx === -1) {
      return HttpResponse.json(
        {
          type: "https://ai-factory.local/problems/not-found",
          title: "Resource Not Found",
          status: 404,
          detail: `Project '${projectId}' was not found.`,
          instance: `/api/v1/projects/${projectId}`,
        },
        { status: 404, headers: { "Content-Type": "application/problem+json" } }
      );
    }
    const existing = projectsStore[idx]!;
    const now = new Date().toISOString();
    const archived: ProjectResponse = {
      ...existing,
      status: "archived",
      updated_at: now,
      archived_at: now,
    };
    projectsStore[idx] = archived;
    return HttpResponse.json(archived);
  }),
];
