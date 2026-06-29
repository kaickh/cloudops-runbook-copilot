import { Shield } from "lucide-react";
import { useState } from "react";
import type { TriageRequest } from "./types";
import { ExamplePresets } from "./components/ExamplePresets";
import { Header } from "./components/Header";
import { HistoryPanel } from "./components/HistoryPanel";
import { IncidentForm } from "./components/IncidentForm";
import { ResultPanel } from "./components/ResultPanel";
import { useTriage } from "./hooks/useTriage";

const DEFAULT_REQUEST: TriageRequest = {
  incident_text: "",
  environment: "prod",
};

export default function App() {
  const [form, setForm] = useState<TriageRequest>(DEFAULT_REQUEST);
  const triage = useTriage();

  const handleSubmit = () => {
    triage.run(form);
  };

  const handlePresetRun = (request: TriageRequest) => {
    setForm(request);
    triage.run(request);
  };

  const showEmpty =
    triage.status === "idle" && !triage.responseText && !triage.error;

  return (
    <div className="min-h-screen">
      <Header />

      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 lg:grid-cols-[280px_1fr] sm:px-6">
        <div className="lg:sticky lg:top-6 lg:self-start">
          <HistoryPanel
            entries={triage.history}
            activeId={triage.activeHistoryId}
            onRestore={(entry) => {
              setForm(entry.request);
              triage.restore(entry);
            }}
            onNew={() => {
              setForm(DEFAULT_REQUEST);
              triage.reset();
            }}
          />
        </div>

        <main className="space-y-6">
          <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-card dark:border-slate-800 dark:bg-slate-900 sm:p-6">
            <h2 className="mb-4 text-base font-semibold text-slate-900 dark:text-slate-100">
              New incident
            </h2>
            <IncidentForm
              value={form}
              onChange={setForm}
              onSubmit={handleSubmit}
              onCancel={triage.cancel}
              isStreaming={triage.isStreaming}
            />
            <div className="mt-6 border-t border-slate-200 pt-6 dark:border-slate-800">
              <ExamplePresets
                onSelect={setForm}
                onRun={handlePresetRun}
                disabled={triage.isStreaming}
              />
            </div>
          </section>

          {triage.error && (
            <div
              role="alert"
              className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200"
            >
              {triage.error}. Make sure the API is running (
              <code className="font-mono">make api</code>).
            </div>
          )}

          {showEmpty && (
            <section className="rounded-xl border border-dashed border-slate-300 bg-white/50 p-8 text-center dark:border-slate-700 dark:bg-slate-900/30">
              <div className="mx-auto mb-3 flex h-12 w-12 items-center justify-center rounded-full bg-accent/10 text-accent">
                <Shield className="h-6 w-6" />
              </div>
              <h3 className="text-base font-semibold text-slate-900 dark:text-slate-100">
                How it works
              </h3>
              <p className="mx-auto mt-2 max-w-lg text-sm text-slate-600 dark:text-slate-400">
                Describe an incident and the agent will redact sensitive data,
                classify severity, retrieve runbooks, gather mocked telemetry,
                assess risk, and stream a grounded triage summary. High-risk
                incidents flag actions that need human approval.
              </p>
              <p className="mt-4 text-xs text-slate-500">
                Try an example above or paste your own incident description.
              </p>
            </section>
          )}

          {(triage.isStreaming || triage.result || triage.responseText) && (
            <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-card dark:border-slate-800 dark:bg-slate-900 sm:p-6">
              <h2 className="mb-4 text-base font-semibold text-slate-900 dark:text-slate-100">
                Triage result
              </h2>
              <ResultPanel
                result={triage.result}
                responseText={triage.responseText}
                isStreaming={triage.isStreaming}
              />
            </section>
          )}
        </main>
      </div>
    </div>
  );
}
