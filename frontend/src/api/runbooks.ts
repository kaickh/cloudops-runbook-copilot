import type { ResearchNoteDetail, RunbookMeta } from "../types";

const BASE = import.meta.env.VITE_API_BASE_URL ?? "";

async function asJson<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = (await res.json()) as { detail?: string };
      if (body.detail) detail = body.detail;
    } catch {
      // ignore
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export async function listRunbooks(): Promise<RunbookMeta[]> {
  return asJson<RunbookMeta[]>(await fetch(`${BASE}/runbooks`));
}

export async function createRunbook(
  title: string,
  content: string,
): Promise<RunbookMeta> {
  return asJson<RunbookMeta>(
    await fetch(`${BASE}/runbooks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, content }),
    }),
  );
}

export async function uploadRunbook(
  file: File,
  title?: string,
): Promise<RunbookMeta> {
  const form = new FormData();
  form.append("file", file);
  if (title) form.append("title", title);
  return asJson<RunbookMeta>(
    await fetch(`${BASE}/runbooks/upload`, { method: "POST", body: form }),
  );
}

export async function deleteRunbook(slug: string): Promise<void> {
  await asJson(await fetch(`${BASE}/runbooks/${slug}`, { method: "DELETE" }));
}

export async function listResearchNotes(): Promise<RunbookMeta[]> {
  return asJson<RunbookMeta[]>(await fetch(`${BASE}/research/notes`));
}

export async function getResearchNote(
  slug: string,
): Promise<ResearchNoteDetail> {
  return asJson<ResearchNoteDetail>(
    await fetch(`${BASE}/research/notes/${slug}`),
  );
}

export async function deleteResearchNote(slug: string): Promise<void> {
  await asJson(
    await fetch(`${BASE}/research/notes/${slug}`, { method: "DELETE" }),
  );
}

export async function promoteNote(
  slug: string,
  title: string,
  content: string,
): Promise<RunbookMeta> {
  return asJson<RunbookMeta>(
    await fetch(`${BASE}/runbooks/promote`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ slug, title, content }),
    }),
  );
}
