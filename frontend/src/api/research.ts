import type {
  ResearchResult,
  ResearchTraceEvent,
  RunbookMeta,
} from "../types";

const BASE = import.meta.env.VITE_API_BASE_URL ?? "";

export interface ResearchRequest {
  question: string;
  incident_context?: string | null;
}

export interface StreamResearchOptions {
  onTrace: (event: ResearchTraceEvent) => void;
  onToken: (token: string) => void;
  onDone: (result: ResearchResult) => void;
  onError: (error: Error) => void;
  signal?: AbortSignal;
}

function parseSseBlock(block: string): { event: string; data: string } | null {
  const lines = block.split("\n").filter(Boolean);
  let event = "message";
  let data = "";
  for (const line of lines) {
    if (line.startsWith("event:")) {
      event = line.slice(6).trim();
    } else if (line.startsWith("data:")) {
      data += line.slice(5).trim();
    }
  }
  if (!data) return null;
  return { event, data };
}

export async function streamResearch(
  request: ResearchRequest,
  options: StreamResearchOptions,
): Promise<void> {
  const { onTrace, onToken, onDone, onError, signal } = options;

  let res: Response;
  try {
    res = await fetch(`${BASE}/research/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
      signal,
    });
  } catch (err) {
    if (signal?.aborted) return;
    onError(err instanceof Error ? err : new Error("Network error"));
    return;
  }

  if (!res.ok || !res.body) {
    onError(new Error(`Research failed (${res.status})`));
    return;
  }

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const blocks = buffer.split("\n\n");
      buffer = blocks.pop() ?? "";

      for (const block of blocks) {
        const parsed = parseSseBlock(block);
        if (!parsed) continue;

        if (parsed.event === "trace") {
          onTrace(JSON.parse(parsed.data) as ResearchTraceEvent);
        } else if (parsed.event === "token") {
          onToken(JSON.parse(parsed.data) as string);
        } else if (parsed.event === "done") {
          onDone(JSON.parse(parsed.data) as ResearchResult);
        } else if (parsed.event === "error") {
          onError(new Error(JSON.parse(parsed.data) as string));
        }
      }
    }
  } catch (err) {
    if (signal?.aborted) return;
    onError(err instanceof Error ? err : new Error("Stream read error"));
  }
}

export interface SaveNotePayload {
  title: string;
  content: string;
  origin_urls?: string[];
  generated_by?: string | null;
  question?: string | null;
}

export async function saveResearchNote(
  payload: SaveNotePayload,
): Promise<RunbookMeta> {
  const res = await fetch(`${BASE}/research/notes`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    throw new Error(`Failed to save note (${res.status})`);
  }
  return res.json() as Promise<RunbookMeta>;
}
