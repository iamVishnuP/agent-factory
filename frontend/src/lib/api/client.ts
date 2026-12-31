import createClient from "openapi-fetch";
import type { components, paths } from "./schema";

export type ProblemDetail = components["schemas"]["ProblemDetail"];
export type HealthResponse = components["schemas"]["HealthResponse"];
export type ReadyResponse = components["schemas"]["ReadyResponse"];
export type ProvidersResponse = components["schemas"]["ProvidersResponse"];
export type ProviderHealthItem = components["schemas"]["ProviderHealthItem"];
export type ProjectResponse = components["schemas"]["ProjectResponse"];
export type ProjectListResponse = components["schemas"]["ProjectListResponse"];
export type ProjectCreate = components["schemas"]["ProjectCreate"];
export type ProjectUpdate = components["schemas"]["ProjectUpdate"];

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/+$/, "") || "http://localhost:8000";

export const apiClient = createClient<paths>({
  baseUrl: API_BASE_URL,
  fetch: (input: Request) => globalThis.fetch(input),
});

export class ApiProblemError extends Error {
  readonly status: number;
  readonly title: string;
  readonly type: string;
  readonly instance: string;
  readonly requestId?: string | null;
  readonly errors?: Array<Record<string, unknown>> | null;

  constructor(problem: Partial<ProblemDetail>, fallbackStatus = 500) {
    super(problem.detail || problem.title || "API request failed");
    this.name = "ApiProblemError";
    this.status = problem.status ?? fallbackStatus;
    this.title = problem.title ?? "API Error";
    this.type = problem.type ?? "about:blank";
    this.instance = problem.instance ?? "";
    this.requestId = problem.request_id;
    this.errors = problem.errors;
  }
}

export function toApiProblemError(error: unknown, status = 500): ApiProblemError {
  if (error instanceof ApiProblemError) {
    return error;
  }
  if (error && typeof error === "object" && ("detail" in error || "title" in error)) {
    return new ApiProblemError(error as Partial<ProblemDetail>, status);
  }
  return new ApiProblemError(
    {
      title: "Request Failed",
      detail: error instanceof Error ? error.message : "An unexpected network error occurred.",
      status,
    },
    status
  );
}
