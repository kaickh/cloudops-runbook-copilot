import { useCallback, useRef, useState } from "react";
import { streamTriage } from "../api/triage";
import type { HistoryEntry, TriageRequest, TriageResult, TriageStatus } from "../types";

function makeId(): string {
  return crypto.randomUUID();
}

export function useTriage() {
  const [status, setStatus] = useState<TriageStatus>("idle");
  const [responseText, setResponseText] = useState("");
  const [result, setResult] = useState<TriageResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [history, setHistory] = useState<HistoryEntry[]>([]);
  const [activeHistoryId, setActiveHistoryId] = useState<string | null>(null);
  const [activeRequest, setActiveRequest] = useState<TriageRequest | null>(null);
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
    setResponseText("");
    setResult(null);
    setError(null);
    setActiveRequest(null);
    setActiveHistoryId(null);
  }, []);

  const restore = useCallback((entry: HistoryEntry) => {
    abortRef.current?.abort();
    abortRef.current = null;
    setStatus("done");
    setActiveRequest(entry.request);
    setResponseText(entry.result.final_response);
    setResult(entry.result);
    setError(null);
    setActiveHistoryId(entry.id);
  }, []);

  const run = useCallback((request: TriageRequest) => {
    abortRef.current?.abort();
    const controller = new AbortController();
    abortRef.current = controller;

    setStatus("streaming");
    setResponseText("");
    setResult(null);
    setError(null);
    setActiveRequest(request);

    void streamTriage(request, {
      signal: controller.signal,
      onToken: (token) => {
        setResponseText((prev) => prev + token);
      },
      onDone: (doneResult) => {
        setResult(doneResult);
        setResponseText(doneResult.final_response);
        setStatus("done");
        abortRef.current = null;

        const entry: HistoryEntry = {
          id: makeId(),
          request,
          result: doneResult,
          createdAt: new Date().toISOString(),
        };
        setHistory((prev) => [entry, ...prev]);
        setActiveHistoryId(entry.id);
      },
      onError: (err) => {
        if (controller.signal.aborted) return;
        setError(err.message);
        setStatus("error");
        abortRef.current = null;
      },
    });
  }, []);

  return {
    status,
    responseText,
    result,
    error,
    history,
    activeHistoryId,
    activeRequest,
    run,
    cancel,
    reset,
    restore,
    isStreaming: status === "streaming",
  };
}
