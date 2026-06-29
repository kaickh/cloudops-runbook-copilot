import { Zap } from "lucide-react";
import { EXAMPLE_PRESETS } from "../data/presets";
import type { TriageRequest } from "../types";

interface ExamplePresetsProps {
  onSelect: (request: TriageRequest) => void;
  onRun: (request: TriageRequest) => void;
  disabled?: boolean;
}

export function ExamplePresets({
  onSelect,
  onRun,
  disabled,
}: ExamplePresetsProps) {
  return (
    <div>
      <div className="mb-2 flex items-center gap-2 text-sm font-medium text-slate-700 dark:text-slate-300">
        <Zap className="h-4 w-4 text-accent" />
        Example incidents
      </div>
      <div className="mt-2 grid gap-2 sm:grid-cols-2">
        {EXAMPLE_PRESETS.map((preset) => (
          <div
            key={preset.id}
            className="flex flex-col rounded-lg border border-slate-200 bg-slate-50 p-3 dark:border-slate-800 dark:bg-slate-900/50"
          >
            <div className="mb-2">
              <p className="text-sm font-medium text-slate-900 dark:text-slate-100">
                {preset.label}
              </p>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                {preset.description}
              </p>
            </div>
            <div className="mt-auto flex gap-2">
              <button
                type="button"
                disabled={disabled}
                onClick={() => onSelect(preset.request)}
                className="rounded-md border border-slate-300 bg-white px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-50 disabled:opacity-50 dark:border-slate-700 dark:bg-slate-800 dark:text-slate-200"
              >
                Fill
              </button>
              <button
                type="button"
                disabled={disabled}
                onClick={() => onRun(preset.request)}
                className="rounded-md bg-accent px-2.5 py-1 text-xs font-medium text-white hover:bg-accent-hover disabled:opacity-50"
              >
                Run
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
