const RISK_STYLES: Record<string, string> = {
  high: "bg-red-100 text-red-800 ring-red-200 dark:bg-red-950/50 dark:text-red-300 dark:ring-red-900",
  medium:
    "bg-amber-100 text-amber-900 ring-amber-200 dark:bg-amber-950/50 dark:text-amber-300 dark:ring-amber-900",
  low: "bg-emerald-100 text-emerald-800 ring-emerald-200 dark:bg-emerald-950/50 dark:text-emerald-300 dark:ring-emerald-900",
};

interface RiskBadgeProps {
  risk: string | null;
}

export function RiskBadge({ risk }: RiskBadgeProps) {
  const label = risk ?? "unknown";
  const style = RISK_STYLES[label] ?? RISK_STYLES.low;

  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-1 text-sm font-medium capitalize ring-1 ring-inset ${style}`}
    >
      {label} risk
    </span>
  );
}
