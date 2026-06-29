import type { Environment, TriageRequest } from "../types";

const ENVIRONMENTS: Environment[] = ["dev", "qa", "stage", "prod", "unknown"];

interface IncidentFormProps {
  value: TriageRequest;
  onChange: (value: TriageRequest) => void;
  onSubmit: () => void;
  onCancel: () => void;
  isStreaming: boolean;
}

export function IncidentForm({
  value,
  onChange,
  onSubmit,
  onCancel,
  isStreaming,
}: IncidentFormProps) {
  const disabled = isStreaming;

  return (
    <form
      className="space-y-4"
      onSubmit={(e) => {
        e.preventDefault();
        if (!value.incident_text.trim() || disabled) return;
        onSubmit();
      }}
    >
      <div>
        <label
          htmlFor="incident"
          className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
        >
          Incident description
        </label>
        <textarea
          id="incident"
          rows={5}
          required
          disabled={disabled}
          value={value.incident_text}
          onChange={(e) =>
            onChange({ ...value, incident_text: e.target.value })
          }
          placeholder="Describe the incident: symptoms, timing, affected services..."
          className="w-full resize-y rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm placeholder:text-slate-400 focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-900 dark:placeholder:text-slate-500"
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label
            htmlFor="service"
            className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Service hint <span className="font-normal text-slate-400">(optional)</span>
          </label>
          <input
            id="service"
            type="text"
            disabled={disabled}
            value={value.service_hint ?? ""}
            onChange={(e) =>
              onChange({
                ...value,
                service_hint: e.target.value || undefined,
              })
            }
            placeholder="e.g. checkout-api"
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm placeholder:text-slate-400 focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-900"
          />
        </div>

        <div>
          <label
            htmlFor="environment"
            className="mb-1.5 block text-sm font-medium text-slate-700 dark:text-slate-300"
          >
            Environment
          </label>
          <select
            id="environment"
            disabled={disabled}
            value={value.environment}
            onChange={(e) =>
              onChange({
                ...value,
                environment: e.target.value as Environment,
              })
            }
            className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm shadow-sm focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/20 disabled:opacity-60 dark:border-slate-700 dark:bg-slate-900"
          >
            {ENVIRONMENTS.map((env) => (
              <option key={env} value={env}>
                {env}
              </option>
            ))}
          </select>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        <button
          type="submit"
          disabled={disabled || !value.incident_text.trim()}
          className="inline-flex items-center rounded-lg bg-accent px-4 py-2 text-sm font-medium text-white shadow-sm transition hover:bg-accent-hover focus:outline-none focus:ring-2 focus:ring-accent/40 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isStreaming ? "Analyzing..." : "Run triage"}
        </button>
        {isStreaming && (
          <button
            type="button"
            onClick={onCancel}
            className="inline-flex items-center rounded-lg border border-slate-300 bg-white px-4 py-2 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 focus:outline-none focus:ring-2 focus:ring-slate-300/50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800"
          >
            Cancel
          </button>
        )}
      </div>
    </form>
  );
}
