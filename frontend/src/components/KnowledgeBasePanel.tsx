import {
  ArrowUpCircle,
  BookOpen,
  FlaskConical,
  RefreshCw,
  Trash2,
  Upload,
} from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import {
  createRunbook,
  deleteResearchNote,
  deleteRunbook,
  listResearchNotes,
  listRunbooks,
  uploadRunbook,
} from "../api/runbooks";
import type { RunbookMeta } from "../types";
import { PromoteModal } from "./PromoteModal";

const ORIGIN_LABEL: Record<string, string> = {
  seed: "seed",
  promoted: "promoted",
  uploaded: "uploaded",
};

export function KnowledgeBasePanel() {
  const [runbooks, setRunbooks] = useState<RunbookMeta[]>([]);
  const [notes, setNotes] = useState<RunbookMeta[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [promoteSlug, setPromoteSlug] = useState<string | null>(null);
  const [pasteTitle, setPasteTitle] = useState("");
  const [pasteBody, setPasteBody] = useState("");
  const [busy, setBusy] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null);

  const refresh = useCallback(async () => {
    try {
      const [rb, nt] = await Promise.all([listRunbooks(), listResearchNotes()]);
      setRunbooks(rb);
      setNotes(nt);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load knowledge base");
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  const handleUpload = async (file: File | undefined) => {
    if (!file) return;
    setBusy(true);
    setError(null);
    try {
      await uploadRunbook(file);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setBusy(false);
      if (fileRef.current) fileRef.current.value = "";
    }
  };

  const handlePaste = async () => {
    if (!pasteTitle.trim() || !pasteBody.trim()) return;
    setBusy(true);
    setError(null);
    try {
      await createRunbook(pasteTitle, pasteBody);
      setPasteTitle("");
      setPasteBody("");
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add runbook");
    } finally {
      setBusy(false);
    }
  };

  const handleDeleteRunbook = async (slug: string) => {
    try {
      await deleteRunbook(slug);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  };

  const handleDeleteNote = async (slug: string) => {
    try {
      await deleteResearchNote(slug);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Delete failed");
    }
  };

  return (
    <div className="space-y-6">
      {error && (
        <div
          role="alert"
          className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800 dark:border-red-900 dark:bg-red-950/40 dark:text-red-200"
        >
          {error}
        </div>
      )}

      {/* Trusted runbooks */}
      <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-card dark:border-slate-800 dark:bg-slate-900 sm:p-6">
        <div className="mb-4 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <BookOpen className="h-5 w-5 text-emerald-600" />
            <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
              Trusted runbooks
            </h2>
            <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-xs font-medium text-emerald-700 dark:bg-emerald-950/40 dark:text-emerald-300">
              {runbooks.length}
            </span>
          </div>
          <button
            type="button"
            onClick={() => void refresh()}
            className="inline-flex items-center gap-1 rounded-md px-2 py-1 text-xs font-medium text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Refresh
          </button>
        </div>

        <ul className="divide-y divide-slate-100 dark:divide-slate-800">
          {runbooks.map((rb) => (
            <li
              key={rb.slug}
              className="flex items-center justify-between gap-3 py-2.5"
            >
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-slate-800 dark:text-slate-200">
                  {rb.title}
                </p>
                <p className="font-mono text-xs text-slate-400">{rb.slug}</p>
              </div>
              <div className="flex items-center gap-2">
                <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-600 dark:bg-slate-800 dark:text-slate-300">
                  {ORIGIN_LABEL[rb.origin] ?? rb.origin}
                </span>
                {rb.origin !== "seed" && (
                  <button
                    type="button"
                    onClick={() => void handleDeleteRunbook(rb.slug)}
                    title="Delete"
                    className="rounded-md p-1 text-slate-400 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/40"
                  >
                    <Trash2 className="h-4 w-4" />
                  </button>
                )}
              </div>
            </li>
          ))}
        </ul>

        {/* Add runbook */}
        <div className="mt-5 space-y-3 border-t border-slate-200 pt-5 dark:border-slate-800">
          <div className="flex flex-wrap items-center gap-2">
            <input
              ref={fileRef}
              type="file"
              accept=".md,.markdown,.txt"
              onChange={(e) => void handleUpload(e.target.files?.[0])}
              className="hidden"
            />
            <button
              type="button"
              disabled={busy}
              onClick={() => fileRef.current?.click()}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
            >
              <Upload className="h-4 w-4" /> Upload .md / .txt
            </button>
            <span className="text-xs text-slate-500">or paste below</span>
          </div>
          <input
            type="text"
            value={pasteTitle}
            onChange={(e) => setPasteTitle(e.target.value)}
            placeholder="Runbook title"
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 dark:border-slate-700 dark:bg-slate-900"
          />
          <textarea
            rows={4}
            value={pasteBody}
            onChange={(e) => setPasteBody(e.target.value)}
            placeholder="Runbook content (markdown)"
            className="w-full resize-y rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 dark:border-slate-700 dark:bg-slate-900"
          />
          <button
            type="button"
            disabled={busy || !pasteTitle.trim() || !pasteBody.trim()}
            onClick={() => void handlePaste()}
            className="inline-flex items-center rounded-lg bg-accent px-4 py-2 text-sm font-medium text-white shadow-sm transition hover:bg-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
          >
            Add trusted runbook
          </button>
        </div>
      </section>

      {/* Research notes */}
      <section className="rounded-xl border border-violet-200 bg-violet-50/40 p-5 shadow-card dark:border-violet-900/60 dark:bg-violet-950/10 sm:p-6">
        <div className="mb-1 flex items-center gap-2">
          <FlaskConical className="h-5 w-5 text-violet-600" />
          <h2 className="text-base font-semibold text-slate-900 dark:text-slate-100">
            Research notes
          </h2>
          <span className="rounded-full bg-violet-100 px-2 py-0.5 text-xs font-medium text-violet-700 dark:bg-violet-950/40 dark:text-violet-300">
            {notes.length}
          </span>
          <span className="ml-1 rounded-full bg-amber-100 px-2 py-0.5 text-xs font-medium text-amber-700 dark:bg-amber-950/40 dark:text-amber-300">
            AI-generated / unverified
          </span>
        </div>
        <p className="mb-4 text-xs text-slate-500 dark:text-slate-400">
          Drafts from the deep research agent. They are kept separate from
          trusted runbooks and only ground triage after a human promotes them.
        </p>

        {notes.length === 0 ? (
          <p className="py-4 text-center text-sm text-slate-500">
            No research notes yet. Run the deep research agent and save a draft.
          </p>
        ) : (
          <ul className="space-y-2">
            {notes.map((note) => (
              <li
                key={note.slug}
                className="rounded-lg border border-violet-200 bg-white p-3 dark:border-violet-900/40 dark:bg-slate-900"
              >
                <div className="flex items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="truncate text-sm font-medium text-slate-800 dark:text-slate-200">
                      {note.title}
                    </p>
                    <p className="mt-0.5 text-xs text-slate-400">
                      {note.generated_by ? `by ${note.generated_by}` : ""}
                      {note.created_at ? ` · ${note.created_at}` : ""}
                    </p>
                  </div>
                  <div className="flex shrink-0 items-center gap-1.5">
                    <button
                      type="button"
                      onClick={() => setPromoteSlug(note.slug)}
                      className="inline-flex items-center gap-1 rounded-md bg-emerald-600 px-2.5 py-1 text-xs font-medium text-white hover:bg-emerald-700"
                    >
                      <ArrowUpCircle className="h-3.5 w-3.5" /> Promote
                    </button>
                    <button
                      type="button"
                      onClick={() => void handleDeleteNote(note.slug)}
                      title="Discard"
                      className="rounded-md p-1 text-slate-400 hover:bg-red-50 hover:text-red-600 dark:hover:bg-red-950/40"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
                {note.origin_urls && (
                  <p className="mt-1 truncate text-xs text-slate-400">
                    sources: {note.origin_urls}
                  </p>
                )}
              </li>
            ))}
          </ul>
        )}
      </section>

      {promoteSlug && (
        <PromoteModal
          slug={promoteSlug}
          onClose={() => setPromoteSlug(null)}
          onPromoted={() => {
            setPromoteSlug(null);
            void refresh();
          }}
        />
      )}
    </div>
  );
}
