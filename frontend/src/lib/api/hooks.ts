"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  apiClient,
  toApiProblemError,
  type HealthResponse,
  type ProjectCreate,
  type ProjectListResponse,
  type ProjectResponse,
  type ProvidersResponse,
  type ReadyResponse,
} from "./client";

export const queryKeys = {
  health: ["health"] as const,
  ready: ["ready"] as const,
  providers: ["providers"] as const,
  projects: (includeArchived: boolean) => ["projects", { includeArchived }] as const,
};

export function useHealth() {
  return useQuery<HealthResponse>({
    queryKey: queryKeys.health,
    queryFn: async () => {
      const res = await apiClient.GET("/health");
      if (!res.data) {
        throw toApiProblemError(res.error, res.response.status);
      }
      return res.data;
    },
    refetchInterval: 30_000,
  });
}

export function useReady() {
  return useQuery<ReadyResponse>({
    queryKey: queryKeys.ready,
    queryFn: async () => {
      const res = await apiClient.GET("/ready");
      if (!res.data) {
        throw toApiProblemError(res.error, res.response.status);
      }
      return res.data;
    },
    refetchInterval: 30_000,
  });
}

export function useProviders() {
  return useQuery<ProvidersResponse>({
    queryKey: queryKeys.providers,
    queryFn: async () => {
      const res = await apiClient.GET("/api/v1/providers");
      if (!res.data) {
        throw toApiProblemError(res.error, res.response.status);
      }
      return res.data;
    },
    refetchInterval: 10_000,
  });
}

export function useProjects(includeArchived = false) {
  return useQuery<ProjectListResponse>({
    queryKey: queryKeys.projects(includeArchived),
    queryFn: async () => {
      const { data, error, response } = await apiClient.GET("/api/v1/projects", {
        params: { query: { include_archived: includeArchived } },
      });
      if (error || !data) {
        throw toApiProblemError(error, response.status);
      }
      return data;
    },
  });
}

export function useCreateProject() {
  const queryClient = useQueryClient();
  return useMutation<ProjectResponse, Error, ProjectCreate>({
    mutationFn: async (body) => {
      const { data, error, response } = await apiClient.POST("/api/v1/projects", {
        body,
      });
      if (error || !data) {
        throw toApiProblemError(error, response.status);
      }
      return data;
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}

export function useArchiveProject() {
  const queryClient = useQueryClient();
  return useMutation<ProjectResponse, Error, string>({
    mutationFn: async (projectId) => {
      const { data, error, response } = await apiClient.DELETE("/api/v1/projects/{project_id}", {
        params: { path: { project_id: projectId } },
      });
      if (error || !data) {
        throw toApiProblemError(error, response.status);
      }
      return data;
    },
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}
