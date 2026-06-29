import type { Severity } from "../types";

const SEVERITY_STYLES: Record<string, string> = {
  "SEV-1": "bg-red-100 text-red-800 ring-red-200 dark:bg-red-950/50 dark:text-red-300 dark:ring-red-900",
  "SEV-2":
    "bg-orange-100 text-orange-800 ring-orange-200 dark:bg-orange-950/50 dark:text-orange-300 dark:ring-orange-900",
  "SEV-3":
    "bg-amber-100 text-amber-900 ring-amber-200 dark:bg-amber-950/50 dark:text-amber-300 dark:ring-amber-900",
  "SEV-4":
    "bg-slate-100 text-slate-700 ring-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:ring-slate-700",
  unknown:
    "bg-slate-100 text-slate-600 ring-slate-200 dark:bg-slate-800 dark:text-slate-400 dark:ring-slate-700",
};

interface SeverityBadgeProps {
  severity: string | null;
  size?: "sm" | "md";
}

export function SeverityBadge({ severity, size = "md" }: SeverityBadgeProps) {
  const label = severity ?? "unknown";
  const style = SEVERITY_STYLES[label] ?? SEVERITY_STYLES.unknown;
  const sizeClass = size === "sm" ? "px-2 py-0.5 text-xs" : "px-2.5 py-1 text-sm";

  return (
    <span
      className={`inline-flex items-center rounded-full font-medium ring-1 ring-inset ${style} ${sizeClass}`}
    >
      {label}
    </span>
  );
}

export function severityRank(severity: Severity | string | null): number {
  const ranks: Record<string, number> = {
    "SEV-1": 1,
    "SEV-2": 2,
    "SEV-3": 3,
    "SEV-4": 4,
    unknown: 5,
  };
  return ranks[severity ?? "unknown"] ?? 5;
}
