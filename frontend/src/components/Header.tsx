import { Activity } from "lucide-react";
import { useEffect, useState } from "react";
import { checkHealth } from "../api/triage";
import { ThemeToggle } from "./ThemeToggle";

export function Header() {
  const [healthy, setHealthy] = useState<boolean | null>(null);

  useEffect(() => {
    let mounted = true;

    const poll = async () => {
      const ok = await checkHealth();
      if (mounted) setHealthy(ok);
    };

    void poll();
    const id = window.setInterval(poll, 15000);
    return () => {
      mounted = false;
      window.clearInterval(id);
    };
  }, []);

  return (
    <header className="border-b border-slate-200 bg-white/80 backdrop-blur dark:border-slate-800 dark:bg-slate-950/80">
      <div className="mx-auto flex max-w-7xl items-center justify-between gap-4 px-4 py-4 sm:px-6">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-accent text-white shadow-sm">
            <Activity className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-lg font-semibold tracking-tight text-slate-900 dark:text-slate-100">
              CloudOps Runbook Copilot
            </h1>
            <p className="text-sm text-slate-500 dark:text-slate-400">
              Grounded incident triage for SRE teams
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs dark:border-slate-700 dark:bg-slate-900">
            <span
              className={`h-2 w-2 rounded-full ${
                healthy === null
                  ? "bg-slate-300"
                  : healthy
                    ? "bg-emerald-500"
                    : "bg-red-500"
              }`}
            />
            <span className="text-slate-600 dark:text-slate-400">
              {healthy === null
                ? "Checking..."
                : healthy
                  ? "API online"
                  : "API offline"}
            </span>
          </div>
          <ThemeToggle />
        </div>
      </div>
    </header>
  );
}
