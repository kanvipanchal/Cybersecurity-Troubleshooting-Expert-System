import { API_URL } from "./config";
import type { Diagnosis, Goal, IncidentSummary, LogEvent } from "./types";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), 8000);
  try {
    const res = await fetch(`${API_URL}${path}`, {
      ...init, signal: ctrl.signal, headers: { "Content-Type": "application/json" },
    });
    if (!res.ok) throw new Error(`Server returned ${res.status}`);
    return (await res.json()) as T;
  } catch (e) {
    if ((e as Error).name === "AbortError") throw new Error(`No response from ${API_URL}. Is the backend running?`);
    throw e;
  } finally {
    clearTimeout(timer);
  }
}

export const api = {
  incidents: () => request<IncidentSummary[]>("/api/incidents"),
  goals: () => request<Goal[]>("/api/goals"),
  logs: (id: string) => request<LogEvent[]>(`/api/incidents/${id}/logs`),
  diagnose: (incident_id: string, goal: string) =>
    request<Diagnosis>("/api/diagnose", { method: "POST", body: JSON.stringify({ incident_id, goal }) }),
};
