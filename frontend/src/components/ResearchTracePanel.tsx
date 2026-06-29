import {
  Brain,
  CheckCircle2,
  FileSearch,
  Globe,
  ListChecks,
  XCircle,
} from "lucide-react";
import type { ResearchStage, ResearchTraceEvent } from "../types";

const STAGE_META: Record<
  ResearchStage,
  { label: string; icon: typeof Globe }
> = {
  plan: { label: "Planned queries", icon: ListChecks },
  search: { label: "Searched web", icon: Globe },
  read: { label: "Read sources", icon: FileSearch },
  reflect: { label: "Reflected on gaps", icon: Brain },
  synthesize: { label: "Synthesizing report", icon: CheckCircle2 },
};

interface ResearchTracePanelProps {
  trace: ResearchTraceEvent[];
  isStreaming: boolean;
}

export function ResearchTracePanel({
  trace,
  isStreaming,
}: ResearchTracePanelProps) {
  if (trace.length === 0 && !isStreaming) return null;

  return (
    <div className="rounded-lg border border-slate-200 bg-white p-4 shadow-card dark:border-slate-800 dark:bg-slate-900">
      <h3 className="mb-3 text-xs font-semibold uppercase tracking-wide text-slate-500">
        Research trace
      </h3>
      <ol className="space-y-3">
        {trace.map((event, index) => {
          const meta = STAGE_META[event.stage];
          const Icon = meta.icon;
          return (
            <li key={index} className="flex gap-2.5 text-sm">
              <Icon className="mt-0.5 h-4 w-4 shrink-0 text-accent" />
              <div className="min-w-0">
                <p className="font-medium text-slate-800 dark:text-slate-200">
                  {meta.label}
                  {event.iteration ? (
                    <span className="ml-1.5 text-xs font-normal text-slate-400">
                      round {event.iteration}
                    </span>
                  ) : null}
                </p>

                {event.queries && event.queries.length > 0 && (
                  <ul className="mt-1 space-y-0.5">
                    {event.queries.map((q) => (
                      <li
                        key={q}
                        className="truncate font-mono text-xs text-slate-500 dark:text-slate-400"
                      >
                        {q}
                      </li>
                    ))}
                  </ul>
                )}

                {typeof event.results_count === "number" && (
                  <p className="mt-0.5 text-xs text-slate-500">
                    {event.results_count} results
                  </p>
                )}

                {event.sources && event.sources.length > 0 && (
                  <ul className="mt-1 space-y-0.5">
                    {event.sources.map((s) => (
                      <li key={s.url} className="truncate text-xs">
                        <a
                          href={s.url}
                          target="_blank"
                          rel="noreferrer"
                          className="text-accent hover:underline"
                        >
                          {s.title || s.url}
                        </a>
                      </li>
                    ))}
                  </ul>
                )}

                {event.stage === "reflect" && (
                  <p className="mt-0.5 flex items-center gap-1 text-xs">
                    {event.is_sufficient ? (
                      <>
                        <CheckCircle2 className="h-3.5 w-3.5 text-emerald-500" />
                        <span className="text-emerald-600 dark:text-emerald-400">
                          Evidence sufficient
                        </span>
                      </>
                    ) : (
                      <>
                        <XCircle className="h-3.5 w-3.5 text-amber-500" />
                        <span className="text-amber-600 dark:text-amber-400">
                          {event.gaps?.length ?? 0} gap(s) — continuing
                        </span>
                      </>
                    )}
                  </p>
                )}
              </div>
            </li>
          );
        })}
        {isStreaming && (
          <li className="flex items-center gap-2 text-xs text-slate-500">
            <span className="h-2 w-2 animate-pulse rounded-full bg-accent" />
            Working...
          </li>
        )}
      </ol>
    </div>
  );
}
