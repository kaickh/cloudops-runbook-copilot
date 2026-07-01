import { Info } from "lucide-react";

export function AiDisclaimer() {
  return (
    <p className="flex items-start gap-1.5 px-1 text-xs leading-relaxed text-slate-400 dark:text-slate-500">
      <Info className="mt-0.5 h-3.5 w-3.5 shrink-0" aria-hidden />
      <span>
        AI-generated and may be incorrect or incomplete. Verify against trusted
        runbooks and live telemetry before acting; this is decision support, not
        a substitute for on-call human judgment. No actions are executed
        automatically.
      </span>
    </p>
  );
}
