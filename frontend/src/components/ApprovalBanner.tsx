import { AlertTriangle } from "lucide-react";

export function ApprovalBanner() {
  return (
    <div
      role="alert"
      className="flex gap-3 rounded-lg border border-amber-300 bg-amber-50 px-4 py-3 text-amber-950 dark:border-amber-800 dark:bg-amber-950/40 dark:text-amber-100"
    >
      <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600 dark:text-amber-400" />
      <div>
        <p className="font-semibold">Human Approval Required</p>
        <p className="mt-1 text-sm text-amber-900/90 dark:text-amber-100/80">
          Risky actions such as rollback, failover, schema changes, or production
          config changes require incident commander approval before execution.
        </p>
      </div>
    </div>
  );
}
