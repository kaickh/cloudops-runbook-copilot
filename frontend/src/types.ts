export type Environment = "dev" | "qa" | "stage" | "prod" | "unknown";

export type Severity = "SEV-1" | "SEV-2" | "SEV-3" | "SEV-4" | "unknown";

export type RiskLevel = "low" | "medium" | "high";

export type TriageStatus = "idle" | "streaming" | "done" | "error";

export interface TriageRequest {
  incident_text: string;
  service_hint?: string | null;
  environment: Environment;
}

export interface Source {
  title: string;
  source: string;
}

export interface TriageResult {
  incident_type: string | null;
  severity: Severity | string | null;
  risk_level: RiskLevel | string | null;
  human_approval_required: boolean;
  service_hint: string | null;
  service_resolved: boolean | null;
  resolved_service: string | null;
  selected_tools: string[];
  final_response: string;
  sources: Source[];
}

export interface HistoryEntry {
  id: string;
  request: TriageRequest;
  result: TriageResult;
  createdAt: string;
}

export interface ExamplePreset {
  id: string;
  label: string;
  description: string;
  request: TriageRequest;
}
