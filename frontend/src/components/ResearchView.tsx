import { BookmarkPlus, Check, Globe, Search, ShieldAlert } from "lucide-react";
import { useEffect, useState } from "react";
import { saveResearchNote } from "../api/research";
import { useResearch } from "../hooks/useResearch";
import { AiDisclaimer } from "./AiDisclaimer";
import { ResearchTracePanel } from "./ResearchTracePanel";
import { StreamingResponse } from "./StreamingResponse";

interface ResearchViewProps {
  seedQuestion?: string;
  onSeedConsumed?: () => void;
  onNoteSaved?: () => void;
}

function defaultTitle(question: string): string {
  const trimmed = question.replace(/[?.]+$/, "").trim();
  return trimmed.length > 80 ? `${trimmed.slice(0, 80)}...` : trimmed;
}

export function ResearchView({
  seedQuestion,
  onSeedConsumed,
  onNoteSaved,
}: ResearchViewProps) {
  const research = useResearch();
  const [question, setQuestion] = useState("");
  const [saveState, setSaveState] = useState<"idle" | "saving" | "saved">(
    "idle",
  );
  const [saveError, setSaveError] = useState<string | null>(null);

  useEffect(() => {
    if (seedQuestion) {
      setQuestion(seedQuestion);
      research.run(seedQuestion);
      onSeedConsumed?.();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [seedQuestion]);

  const handleSubmit = () => {
    if (!question.trim()) return;
    setSaveState("idle");
    setSaveError(null);
    research.run(question);
  };

  const handleSaveNote = async () => {
    if (!research.result) return;
    setSaveState("saving");
    setSaveError(null);
    try {
      await saveResearchNote({
        title: defaultTitle(research.result.question),
        content: research.result.report,
        origin_urls: research.result.sources.map((s) => s.url),
        question: research.result.question,
      });
      setSaveState("saved");
      onNoteSaved?.();
    } catch (err) {
      setSaveState("idle");
      setSaveError(err instanceof Error ? err.message : "Failed to save note");
    }
  };

  return (
    <div className="space-y-6">
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-card dark:border-slate-800 dark:bg-slate-900 sm:p-6">
        <div className="mb-1 flex items-center gap-2">
          <Globe className="h-5 w-5 text-accent" />
          <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
            Deep research agent
          </h2>
        </div>
        <p className="mb-4 text-sm text-slate-500 dark:text-slate-400">
          A separate agentic loop: it plans web searches, reads sources,
          reflects on gaps, and synthesizes a cited briefing. Output is an{" "}
          <strong>unverified draft</strong> you can save as a research note and
          later promote into the trusted runbooks.
        </p>
        <form
          className="space-y-3"
          onSubmit={(e) => {
            e.preventDefault();
            handleSubmit();
          }}
        >
          <textarea
            rows={3}
            value={question}
            disabled={research.isStreaming}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="e.g. What causes AWS ALB 504 errors and how do you mitigate them?"
            className="w-full resize-y rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm placeholder:text-slate-400 focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-900 dark:placeholder:text-slate-500"
          />
          <div className="flex flex-wrap gap-2">
            <button
              type="submit"
              disabled={research.isStreaming || !question.trim()}
              className="inline-flex items-center gap-1.5 rounded-lg bg-accent px-4 py-2 text-sm font-medium text-white shadow-sm transition hover:bg-accent-hover focus:outline-none focus:ring-2 focus:ring-accent/40 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Search className="h-4 w-4" />
              {research.isStreaming ? "Researching..." : "Run research"}
            </button>
            {research.isStreaming && (
              <button
                type="button"
                onClick={research.cancel}
                className="inline-flex items-center rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
              >
                Cancel
              </button>
            )}
          </div>
        </form>
      </section>

      {research.error && (
        <div
          role="alert"
          className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200"
        >
          {research.error}. The research agent needs a valid{" "}
          <code className="font-mono">TAVILY_API_KEY</code>.
        </div>
      )}

      {(research.isStreaming || research.trace.length > 0) && (
        <ResearchTracePanel
          trace={research.trace}
          isStreaming={research.isStreaming}
        />
      )}

      {research.result?.input_rejected && (
        <div
          role="alert"
          className="flex gap-3 rounded-lg border border-red-300 bg-red-50 px-4 py-3 text-red-900 dark:border-red-800 dark:bg-red-950/40 dark:text-red-100"
        >
          <ShieldAlert className="mt-0.5 h-5 w-5 shrink-0 text-red-600 dark:text-red-400" />
          <div>
            <p className="font-semibold">Blocked by input safety check</p>
            <p className="mt-1 text-sm text-red-900/90 dark:text-red-100/80">
              This question was flagged as a possible prompt-injection or misuse
              attempt and was not researched. Re-submit a plain operational
              research question.
            </p>
          </div>
        </div>
      )}

      {(research.reportText || research.isStreaming) && (
        <section className="space-y-3">
          <StreamingResponse
            content={research.reportText}
            isStreaming={research.isStreaming}
          />

          {!research.isStreaming &&
            research.reportText &&
            !research.result?.input_rejected && <AiDisclaimer />}

          {research.result && !research.isStreaming && !research.result.input_rejected && (
            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={handleSaveNote}
                disabled={saveState !== "idle"}
                className="inline-flex items-center gap-1.5 rounded-lg border border-violet-300 bg-violet-50 px-4 py-2 text-sm font-medium text-violet-800 shadow-sm transition hover:bg-violet-100 disabled:opacity-60 dark:border-violet-800 dark:bg-violet-950/40 dark:text-violet-200"
              >
                {saveState === "saved" ? (
                  <>
                    <Check className="h-4 w-4" /> Saved as research note
                  </>
                ) : (
                  <>
                    <BookmarkPlus className="h-4 w-4" />
                    {saveState === "saving"
                      ? "Saving..."
                      : "Save as research note"}
                  </>
                )}
              </button>
              <span className="text-xs text-slate-500">
                Draft only — review and promote it from the Knowledge base tab
                to make it trusted.
              </span>
            </div>
          )}
          {saveError && (
            <p className="text-sm text-red-600 dark:text-red-400">{saveError}</p>
          )}
        </section>
      )}
    </div>
  );
}
