import { useCallback, useRef, useState } from "react";
import { streamResearch } from "../api/research";
import type {
  ResearchResult,
  ResearchTraceEvent,
  TriageStatus,
} from "../types";

export function useResearch() {
  const [status, setStatus] = useState<TriageStatus>("idle");
  const [question, setQuestion] = useState("");
  const [reportText, setReportText] = useState("");
  const [trace, setTrace] = useState<ResearchTraceEvent[]>([]);
  const [result, setResult] = useState<ResearchResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  const cancel = useCallback(() => {
    abortRef.current?.abort();
    abortRef.current = null;
    setStatus("idle");
  }, []);

  const reset = useCallback(() => {
    abortRef.current?.abort();
    abortRef.current = null;
    setStatus("idle");
    setReportText("");
    setTrace([]);
    setResult(null);
    setError(null);
  }, []);

  const run = useCallback(
    (q: string, incidentContext?: string | null) => {
      abortRef.current?.abort();
      const controller = new AbortController();
      abortRef.current = controller;

      setQuestion(q);
      setStatus("streaming");
      setReportText("");
      setTrace([]);
      setResult(null);
      setError(null);

      void streamResearch(
        { question: q, incident_context: incidentContext ?? null },
        {
          signal: controller.signal,
          onTrace: (event) => setTrace((prev) => [...prev, event]),
          onToken: (token) => setReportText((prev) => prev + token),
          onDone: (doneResult) => {
            setResult(doneResult);
            setReportText(doneResult.report);
            setStatus("done");
            abortRef.current = null;
          },
          onError: (err) => {
            if (controller.signal.aborted) return;
            setError(err.message);
            setStatus("error");
            abortRef.current = null;
          },
        },
      );
    },
    [],
  );

  return {
    status,
    question,
    reportText,
    trace,
    result,
    error,
    run,
    cancel,
    reset,
    isStreaming: status === "streaming",
  };
}
