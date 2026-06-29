import { BookOpen, Globe, Shield } from "lucide-react";
import { useState } from "react";
import type { TriageRequest } from "./types";
import { ExamplePresets } from "./components/ExamplePresets";
import { Header } from "./components/Header";
import { HistoryPanel } from "./components/HistoryPanel";
import { IncidentForm } from "./components/IncidentForm";
import { KnowledgeBasePanel } from "./components/KnowledgeBasePanel";
import { ResearchView } from "./components/ResearchView";
import { ResultPanel } from "./components/ResultPanel";
import { useTriage } from "./hooks/useTriage";

type View = "triage" | "research" | "kb";

const DEFAULT_REQUEST: TriageRequest = {
  incident_text: "",
  environment: "prod",
};

const TABS: { id: View; label: string; icon: typeof Shield }[] = [
  { id: "triage", label: "Triage", icon: Shield },
  { id: "research", label: "Research", icon: Globe },
  { id: "kb", label: "Knowledge base", icon: BookOpen },
];

export default function App() {
  const [view, setView] = useState<View>("triage");
  const [form, setForm] = useState<TriageRequest>(DEFAULT_REQUEST);
  const [researchSeed, setResearchSeed] = useState<string | undefined>();
  const triage = useTriage();

  const handleSubmit = () => {
    triage.run(form);
  };

  const handlePresetRun = (request: TriageRequest) => {
    setForm(request);
    triage.run(request);
  };

  const handleResearchHandoff = (question: string) => {
    setResearchSeed(question);
    setView("research");
  };

  const showEmpty =
    triage.status === "idle" && !triage.responseText && !triage.error;

  return (
    <div className="min-h-screen">
      <Header />

      <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6">
        <nav className="mb-6 flex gap-1 rounded-lg border border-slate-200 bg-white p-1 shadow-card dark:border-slate-800 dark:bg-slate-900 sm:w-fit">
          {TABS.map((tab) => {
            const Icon = tab.icon;
            const active = view === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setView(tab.id)}
                className={`inline-flex flex-1 items-center justify-center gap-1.5 rounded-md px-4 py-2 text-sm font-medium transition sm:flex-none ${
                  active
                    ? "bg-accent text-white shadow-sm"
                    : "text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800"
                }`}
              >
                <Icon className="h-4 w-4" />
                {tab.label}
              </button>
            );
          })}
        </nav>

        {view === "triage" && (
          <div className="grid gap-6 lg:grid-cols-[280px_1fr]">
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
                    Describe an incident and the agent will redact sensitive
                    data, classify severity, retrieve runbooks, gather mocked
                    telemetry, assess risk, and stream a grounded triage summary.
                    Weak runbook coverage offers a handoff to deep research.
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
                    onResearch={handleResearchHandoff}
                  />
                </section>
              )}
            </main>
          </div>
        )}

        {view === "research" && (
          <ResearchView
            seedQuestion={researchSeed}
            onSeedConsumed={() => setResearchSeed(undefined)}
          />
        )}

        {view === "kb" && <KnowledgeBasePanel />}
      </div>
    </div>
  );
}
