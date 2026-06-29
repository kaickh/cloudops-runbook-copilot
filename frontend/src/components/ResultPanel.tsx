import { FileText, Wrench } from "lucide-react";
import type { TriageResult } from "../types";
import { ApprovalBanner } from "./ApprovalBanner";
import { RiskBadge } from "./RiskBadge";
import { SeverityBadge } from "./SeverityBadge";
import { StreamingResponse } from "./StreamingResponse";

interface ResultPanelProps {
  result: TriageResult | null;
  responseText: string;
  isStreaming: boolean;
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
}: ResultPanelProps) {
  const showStructured = result && !isStreaming;

  return (
    <div className="space-y-4">
      {showStructured && result.human_approval_required && <ApprovalBanner />}

      {showStructured && (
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
    </div>
  );
}
