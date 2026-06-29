import { Clock, Plus } from "lucide-react";
import type { HistoryEntry } from "../types";
import { SeverityBadge } from "./SeverityBadge";

interface HistoryPanelProps {
  entries: HistoryEntry[];
  activeId: string | null;
  onRestore: (entry: HistoryEntry) => void;
  onNew: () => void;
}

function truncate(text: string, max = 60): string {
  if (text.length <= max) return text;
  return `${text.slice(0, max)}…`;
}

function formatTime(iso: string): string {
  return new Date(iso).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

export function HistoryPanel({
  entries,
  activeId,
  onRestore,
  onNew,
}: HistoryPanelProps) {
  return (
    <aside className="flex h-full flex-col rounded-xl border border-slate-200 bg-white shadow-card dark:border-slate-800 dark:bg-slate-900">
      <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3 dark:border-slate-800">
        <h2 className="text-sm font-semibold text-slate-900 dark:text-slate-100">
          Session history
        </h2>
        <button
          type="button"
          onClick={onNew}
          className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-xs font-medium text-accent hover:bg-accent/10"
        >
          <Plus className="h-3.5 w-3.5" />
          New
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-2">
        {entries.length === 0 ? (
          <p className="px-2 py-4 text-center text-xs text-slate-500 dark:text-slate-400">
            Past triages appear here
          </p>
        ) : (
          <ul className="space-y-1">
            {entries.map((entry) => {
              const isActive = entry.id === activeId;
              return (
                <li key={entry.id}>
                  <button
                    type="button"
                    onClick={() => onRestore(entry)}
                    className={`w-full rounded-lg px-3 py-2.5 text-left transition ${
                      isActive
                        ? "bg-accent/10 ring-1 ring-accent/30"
                        : "hover:bg-slate-50 dark:hover:bg-slate-800/60"
                    }`}
                  >
                    <div className="mb-1 flex items-center justify-between gap-2">
                      <SeverityBadge
                        severity={entry.result.severity}
                        size="sm"
                      />
                      <span className="flex items-center gap-1 text-[10px] text-slate-400">
                        <Clock className="h-3 w-3" />
                        {formatTime(entry.createdAt)}
                      </span>
                    </div>
                    <p className="text-xs leading-snug text-slate-700 dark:text-slate-300">
                      {truncate(entry.request.incident_text)}
                    </p>
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </aside>
  );
}
