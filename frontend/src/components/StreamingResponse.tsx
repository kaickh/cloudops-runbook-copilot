import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface StreamingResponseProps {
  content: string;
  isStreaming: boolean;
}

export function StreamingResponse({
  content,
  isStreaming,
}: StreamingResponseProps) {
  if (!content && !isStreaming) return null;

  return (
    <div className="prose-triage rounded-lg border border-slate-200 bg-white p-5 shadow-card dark:border-slate-800 dark:bg-slate-900">
      {content ? (
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{content}</ReactMarkdown>
      ) : (
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Waiting for response...
        </p>
      )}
      {isStreaming && (
        <span
          className="ml-0.5 inline-block h-4 w-0.5 animate-pulse bg-accent align-middle"
          aria-hidden
        />
      )}
    </div>
  );
}
