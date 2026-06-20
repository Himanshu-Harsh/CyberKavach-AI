import type { Case, Evidence, ForensicJob, IOC, Officer } from "../types";

const API_BASE = import.meta.env.VITE_API_BASE || "";

type LoginResponse = {
  access_token: string;
  officer: Officer;
};

let token = localStorage.getItem("ck_token") || "";

export function setToken(next: string) {
  token = next;
  localStorage.setItem("ck_token", next);
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData)) headers.set("Content-Type", "application/json");
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!response.ok) throw new Error((await response.text()) || response.statusText);
  return response.json() as Promise<T>;
}

export const api = {
  login: (badge_number: string, password: string) =>
    request<LoginResponse>("/api/auth/login", { method: "POST", body: JSON.stringify({ badge_number, password }) }),
  me: () => request<Officer>("/api/auth/me"),
  cases: () => request<Case[]>("/api/cases"),
  createCase: (payload: unknown) => request<Case>("/api/cases", { method: "POST", body: JSON.stringify(payload) }),
  case: (caseId: string) => request<Case>(`/api/cases/${caseId}`),
  evidence: (caseId: string) => request<Evidence[]>(`/api/evidence/${caseId}`),
  uploadEvidence: (form: FormData) => request<Evidence>("/api/evidence/upload", { method: "POST", body: form }),
  jobs: () => request<ForensicJob[]>("/api/forensics/jobs"),
  submitJob: (payload: unknown) => request<ForensicJob>("/api/forensics/jobs", { method: "POST", body: JSON.stringify(payload) }),
  reportMeta: (jobId: string) => request<{ report_id: string; report_sha256: string; evidence_id: string }>(`/api/forensics/jobs/${jobId}/report/meta`),
  reportBlob: async (jobId: string) => {
    const headers = new Headers();
    if (token) headers.set("Authorization", `Bearer ${token}`);
    const response = await fetch(`${API_BASE}/api/forensics/jobs/${jobId}/report`, { headers });
    if (!response.ok) throw new Error((await response.text()) || response.statusText);
    return response.blob();
  },
  iocs: (caseId: string) => request<IOC[]>(`/api/forensics/iocs/${caseId}`),
  graph: (caseId: string) => request<{ nodes: Array<Record<string, unknown>>; edges: Array<Record<string, unknown>> }>(`/api/graph/${caseId}`),
  heatmap: () => request<Array<{ tehsil: string; case_count: number }>>("/api/heatmap"),
  alerts: () => request<Array<Record<string, unknown>>>("/api/alerts"),
  fir: (payload: unknown) => request<{ draft_id: string; sha256_hash: string; storage_path: string }>("/api/fir/generate", { method: "POST", body: JSON.stringify(payload) })
};
