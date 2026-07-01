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
  source_type?: string;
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
  kb_coverage: number;
  kb_coverage_weak: boolean;
  used_research_notes: boolean;
  note_sources: Source[];
  suggested_research_question: string;
  input_rejected?: boolean;
}

export interface ResearchSource {
  title: string;
  url: string;
}

export interface ResearchResult {
  question: string;
  report: string;
  sources: ResearchSource[];
  iterations: number;
  sub_queries: string[];
  input_rejected?: boolean;
}

export type ResearchStage =
  | "plan"
  | "search"
  | "read"
  | "reflect"
  | "synthesize";

export interface ResearchTraceEvent {
  stage: ResearchStage;
  iteration?: number;
  queries?: string[];
  results_count?: number;
  sources?: ResearchSource[];
  is_sufficient?: boolean;
  gaps?: string[];
}

export interface RunbookMeta {
  slug: string;
  title: string;
  origin: string;
  source_type: string;
  bytes: number;
  modified_at: string;
  generated_by?: string | null;
  created_at?: string | null;
  origin_urls?: string | null;
  question?: string | null;
  status?: string | null;
}

export interface ResearchNoteDetail extends RunbookMeta {
  content: string;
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
