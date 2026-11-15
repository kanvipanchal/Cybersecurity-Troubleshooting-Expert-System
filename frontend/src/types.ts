export type IncidentSummary = {
  id: string; title: string; host: string; description: string;
  suggested_hypothesis: string; event_count: number;
};
export type LogEvent = { id: string; ts: string; type: string; host: string; [key: string]: unknown };
export type Goal = { id: string; label: string; severity: string; description: string; mitre: string[] };
export type TraceKind = "GOAL" | "RULE" | "CHECK" | "CONCLUDE" | "FAIL" | "MEMO";
export type TraceStep = {
  step: number; depth: number; kind: TraceKind; title: string; detail: string;
  status: "proven" | "failed" | "info"; evidence_ids: string[];
};
export type Remediation = { priority: number; action: string; detail: string };
export type Diagnosis = {
  incident_id: string; goal: string; goal_label: string; severity: string; mitre: string[];
  proven: boolean; confidence: number; rule_applied: string | null; summary: string;
  evidence_event_ids: string[]; unmet_symptoms: string[]; trace: TraceStep[]; remediation: Remediation[];
};
