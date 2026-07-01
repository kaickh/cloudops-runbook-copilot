import { Database, FileText, Search, ShieldAlert, Wrench } from "lucide-react";
import type { TriageResult } from "../types";
import { AiDisclaimer } from "./AiDisclaimer";
import { ApprovalBanner } from "./ApprovalBanner";
import { RiskBadge } from "./RiskBadge";
import { SeverityBadge } from "./SeverityBadge";
import { StreamingResponse } from "./StreamingResponse";

interface ResultPanelProps {
  result: TriageResult | null;
  responseText: string;
  isStreaming: boolean;
  onResearch?: (question: string) => void;
}

function basename(path: string): string {
  const parts = path.split("/");
  return parts[parts.length - 1] || path;
}

function formatIncidentType(type: string | null): string {
  if (!type) return "unknown";
  return type.replace(/_/g, " ");
}

export function ResultPanel({
  result,
  responseText,
  isStreaming,
  onResearch,
}: ResultPanelProps) {
  const showStructured = result && !isStreaming;

  return (
    <div className="space-y-4">
      {showStructured && result.input_rejected && (
        <div
          role="alert"
          className="flex gap-3 rounded-lg border border-red-300 bg-red-50 px-4 py-3 text-red-900 dark:border-red-800 dark:bg-red-950/40 dark:text-red-100"
        >
          <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-red-600 dark:text-red-400" />
          <div>
            <p className="font-semibold">Blocked by input safety check</p>
            <p className="mt-1 text-sm text-red-900/90 dark:text-red-100/80">
              This input was flagged as a possible prompt-injection or misuse
              attempt and was not triaged. Re-submit a plain incident
              description (symptoms, services, environment, timeline).
            </p>
          </div>
        </div>
      )}

      {showStructured && result.human_approval_required && <ApprovalBanner />}

      {showStructured && result.kb_coverage_weak && (
        <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 dark:border-amber-900 dark:bg-amber-950/30">
          <div className="flex items-start gap-2">
            <Search className="mt-0.5 h-4 w-4 shrink-0 text-amber-600 dark:text-amber-400" />
            <div className="flex-1">
              <p className="text-sm font-medium text-amber-900 dark:text-amber-200">
                Thin runbook coverage for this incident
                <span className="ml-2 font-mono text-xs font-normal opacity-70">
                  match {(result.kb_coverage * 100).toFixed(0)}%
                </span>
              </p>
              <p className="mt-1 text-xs text-amber-800 dark:text-amber-300/80">
                Our trusted runbooks may not cover this well. Run the deep
                research agent to gather external evidence.
              </p>
              {onResearch && (
                <button
                  type="button"
                  onClick={() => onResearch(result.suggested_research_question)}
                  className="mt-2 inline-flex items-center gap-1.5 rounded-md bg-amber-600 px-3 py-1.5 text-xs font-medium text-white shadow-sm transition hover:bg-amber-700"
                >
                  <Search className="h-3.5 w-3.5" />
                  Run deep research on this
                </button>
              )}
            </div>
          </div>
        </div>
      )}

      {showStructured && result.used_research_notes && (
        <div className="rounded-lg border border-violet-200 bg-violet-50 px-4 py-2.5 text-xs text-violet-900 dark:border-violet-900 dark:bg-violet-950/30 dark:text-violet-200">
          This triage referenced <strong>unverified AI research notes</strong>{" "}
          as supplementary context. Treat note-derived points as unconfirmed.
        </div>
      )}

      {showStructured && !result.input_rejected && (
        <div className="rounded-lg border border-slate-200 bg-white p-4 shadow-card dark:border-slate-800 dark:bg-slate-900">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-slate-100 px-2.5 py-1 text-sm font-medium capitalize text-slate-700 ring-1 ring-inset ring-slate-200 dark:bg-slate-800 dark:text-slate-200 dark:ring-slate-700">
              {formatIncidentType(result.incident_type)}
            </span>
            <SeverityBadge severity={result.severity} />
            <RiskBadge risk={result.risk_level} />
          </div>

          {result.service_resolved === false && (
            <p className="mt-3 rounded-md bg-amber-50 px-3 py-2 text-sm text-amber-900 dark:bg-amber-950/30 dark:text-amber-200">
              Service could not be resolved — telemetry may be generic. Rely on
              runbooks and the incident description.
            </p>
          )}

          {result.resolved_service && (
            <p className="mt-3 text-sm text-slate-600 dark:text-slate-400">
              Resolved service:{" "}
              <span className="font-mono font-medium text-slate-800 dark:text-slate-200">
                {result.resolved_service}
              </span>
            </p>
          )}

          {result.selected_tools.length > 0 && (
            <div className="mt-4">
              <div className="mb-2 flex items-center gap-1.5 text-xs font-medium uppercase tracking-wide text-slate-500">
                <Wrench className="h-3.5 w-3.5" />
                Tools used
              </div>
              <div className="flex flex-wrap gap-1.5">
                {result.selected_tools.map((tool) => (
                  <span
                    key={tool}
                    className="rounded-md bg-slate-100 px-2 py-1 font-mono text-xs text-slate-700 dark:bg-slate-800 dark:text-slate-300"
                  >
                    {tool}
                  </span>
                ))}
              </div>
            </div>
          )}

          {result.sources.length > 0 && (
            <div className="mt-4">
              <div className="mb-2 flex items-center gap-1.5 text-xs font-medium uppercase tracking-wide text-slate-500">
                <FileText className="h-3.5 w-3.5" />
                Sources
              </div>
              <ul className="space-y-1">
                {result.sources.map((source) => (
                  <li
                    key={`${source.title}-${source.source}`}
                    className="text-sm text-slate-700 dark:text-slate-300"
                  >
                    <span className="font-medium">{source.title}</span>
                    <span className="ml-2 font-mono text-xs text-slate-500">
                      {basename(source.source)}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.note_sources && result.note_sources.length > 0 && (
            <div className="mt-4">
              <div className="mb-2 flex items-center gap-1.5 text-xs font-medium uppercase tracking-wide text-violet-500">
                <Database className="h-3.5 w-3.5" />
                Research notes (unverified)
              </div>
              <ul className="space-y-1">
                {result.note_sources.map((source) => (
                  <li
                    key={`${source.title}-${source.source}`}
                    className="text-sm text-violet-700 dark:text-violet-300"
                  >
                    <span className="font-medium">{source.title}</span>
                    <span className="ml-2 font-mono text-xs text-violet-500">
                      {basename(source.source)}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {isStreaming && !responseText && (
        <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-4 py-3 text-sm text-slate-600 shadow-card dark:border-slate-800 dark:bg-slate-900 dark:text-slate-400">
          <span className="h-2 w-2 animate-pulse rounded-full bg-accent" />
          Running triage pipeline — classifying, retrieving runbooks, gathering
          telemetry...
        </div>
      )}

      {(responseText || isStreaming) && (
        <StreamingResponse content={responseText} isStreaming={isStreaming} />
      )}

      {!isStreaming && responseText && !result?.input_rejected && <AiDisclaimer />}
    </div>
  );
}
