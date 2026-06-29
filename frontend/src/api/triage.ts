import type { TriageRequest, TriageResult } from "../types";

const BASE = import.meta.env.VITE_API_BASE_URL ?? "";

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${BASE}/health`);
    if (!res.ok) return false;
    const data = (await res.json()) as { status?: string };
    return data.status === "ok";
  } catch {
    return false;
  }
}

export async function triage(request: TriageRequest): Promise<TriageResult> {
  const res = await fetch(`${BASE}/triage`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  });
  if (!res.ok) {
    throw new Error(`Triage failed (${res.status})`);
  }
  return res.json() as Promise<TriageResult>;
}

export interface StreamTriageOptions {
  onToken: (token: string) => void;
  onDone: (result: TriageResult) => void;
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

export async function streamTriage(
  request: TriageRequest,
  options: StreamTriageOptions,
): Promise<void> {
  const { onToken, onDone, onError, signal } = options;

  let res: Response;
  try {
    res = await fetch(`${BASE}/triage/stream`, {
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
    onError(new Error(`Stream failed (${res.status})`));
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

        if (parsed.event === "token") {
          const token = JSON.parse(parsed.data) as string;
          onToken(token);
        } else if (parsed.event === "done") {
          const result = JSON.parse(parsed.data) as TriageResult;
          onDone(result);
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

export function formatSse(event: string, data: string): string {
  return `event: ${event}\ndata: ${data}\n\n`;
}
