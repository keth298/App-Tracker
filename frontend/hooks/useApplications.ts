"use client";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api, Application, ApplicationCreate, QueueItem, Status, Term } from "@/lib/api";

export function useApplications(status?: Status, company?: string, term?: Term) {
  return useQuery<Application[]>({
    queryKey: ["applications", status, company, term],
    queryFn: async () => {
      const params: Record<string, string> = {};
      if (status) params.status = status;
      if (company) params.company = company;
      if (term) params.term = term;
      const { data } = await api.get("/applications", { params });
      return data;
    },
  });
}

export function useCreateApplication() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (app: ApplicationCreate) =>
      api.post("/applications", app).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["applications"] }),
  });
}

export function useUpdateApplication() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: number; data: Partial<Application> }) =>
      api.patch(`/applications/${id}`, data).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["applications"] }),
  });
}

export function useDeleteApplication() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: number) => api.delete(`/applications/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["applications"] }),
  });
}

export function useGenerateCoverLetter() {
  return useMutation({
    mutationFn: (application_id: number) =>
      api.post("/generate/cover-letter", { application_id }).then((r) => r.data.text),
  });
}

export function useGenerateAnswer() {
  return useMutation({
    mutationFn: ({ application_id, question }: { application_id: number; question: string }) =>
      api.post("/generate/answer", { application_id, question }).then((r) => r.data.text),
  });
}

export function useScrapePosting() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (url: string) =>
      api.post("/scrape/posting", { url }).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["applications"] }),
  });
}

export function useScoreApplication() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: number) =>
      api.post(`/scrape/score/${id}`).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["applications"] }),
  });
}

export function useQueue() {
  return useQuery<QueueItem[]>({
    queryKey: ["queue"],
    queryFn: async () => {
      const { data } = await api.get("/applications/queue");
      return data;
    },
  });
}

export function useMarkApplied() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: number) =>
      api.post(`/applications/${id}/mark-applied`).then((r) => r.data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["queue"] });
      qc.invalidateQueries({ queryKey: ["applications"] });
    },
  });
}

export function useSetGradYear() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, grad_year }: { id: number; grad_year: number }) =>
      api.patch(`/applications/${id}`, { grad_year }).then((r) => r.data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["queue"] }),
  });
}
