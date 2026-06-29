# CloudOps Runbook Copilot

A bounded LangGraph agent for CloudOps/SRE incident triage. Submit an incident description and receive a grounded triage summary: severity, likely cause, evidence from runbooks and mocked telemetry, recommended steps, escalation path, and whether human approval is required before risky actions.

## Quickstart

```bash
cp .env.example .env   # add OPENAI_API_KEY (+ optional LangSmith keys)
make install
make ingest
make triage INCIDENT="Payments API timing out after deploy, error rate 12%, connection pool exhaustion"
```

## Model provider

The app is provider-agnostic: chat models and embeddings are constructed through LangChain's `init_chat_model` / `init_embeddings` ([app/models.py](app/models.py), [app/rag/vectorstore.py](app/rag/vectorstore.py)), driven entirely by environment variables. OpenAI is the default and the only provider installed out of the box.

To use a different provider, install its extra, set the provider + model names, and supply that provider's API key:

```bash
# Anthropic
uv sync --extra anthropic
# in .env:
#   LLM_PROVIDER=anthropic
#   CLASSIFIER_MODEL=claude-3-5-haiku-latest
#   RESPONDER_MODEL=claude-3-5-sonnet-latest
#   ANTHROPIC_API_KEY=...

# Google Gemini
uv sync --extra google
# in .env:
#   LLM_PROVIDER=google_genai
#   CLASSIFIER_MODEL=gemini-2.0-flash
#   RESPONDER_MODEL=gemini-2.0-flash
#   GOOGLE_API_KEY=...
```

Embeddings can be pointed at a different provider independently via `EMBEDDING_PROVIDER` / `EMBEDDING_MODEL`. Note that changing the embedding model requires re-running `make ingest` to rebuild the vector store. `LLM_PROVIDER` ids are LangChain provider names (`openai`, `anthropic`, `google_genai`, etc.); any provider supporting structured output and streaming works.

## API

Start the server:

```bash
make api
```

### Health check

```bash
curl -s http://localhost:8000/health
```

### Structured triage (JSON)

```bash
curl -s -X POST http://localhost:8000/triage \
  -H 'content-type: application/json' \
  -d '{"incident_text":"Checkout API 5xx after deploy","environment":"prod","service_hint":"checkout-api"}'
```

Returns structured fields: `incident_type`, `severity`, `risk_level`, `human_approval_required`, `final_response`, `sources`, etc.

### Streaming triage (SSE over POST)

```bash
curl -N -X POST http://localhost:8000/triage/stream \
  -H 'content-type: application/json' \
  -d '{"incident_text":"Payments API timing out after deploy","environment":"prod","service_hint":"payments-api"}'
```

Events: `token` (markdown chunks) then `done` (full structured result). Use `fetch` + `ReadableStream` from a browser (not `EventSource`, which is GET-only):

```javascript
const res = await fetch("http://localhost:8000/triage/stream", {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({
    incident_text: "Checkout API 5xx after deploy",
    environment: "prod",
  }),
});
const reader = res.body.getReader();
const decoder = new TextDecoder();
// parse SSE blocks from decoder.decode(chunk)
```

Set `ALLOWED_ORIGINS` (comma-separated) to restrict CORS in non-dev deployments. Default is `*`.

## Frontend

Web UI in `frontend/` (Vite + React + TypeScript + Tailwind):

```bash
make api        # terminal 1 — backend on :8000
make frontend   # terminal 2 — UI on :5173
```

Features: incident form, example presets, live streaming markdown, severity/risk badges, approval banner, session history, light/dark theme.

See [frontend/README.md](frontend/README.md) for details.

## Docker

```bash
docker build -t cloudops-copilot .
docker run --rm -p 8000:8000 --env-file .env cloudops-copilot
```

On first start, the container runs `ingest` if `.chroma/` is missing (requires `OPENAI_API_KEY`), then serves the API on port 8000.

## Example CLI output

```bash
make triage INCIDENT="Checkout API 5xx after deploy" ENVIRONMENT=prod
```

Streams a markdown triage report with sections: Summary, Severity, Likely Cause, Evidence, Recommended Steps, Human Approval Required (when high risk), Escalation, Sources.

## Architecture

```mermaid
flowchart TD
    A[Incident Input] --> B[Redact Sensitive Data]
    B --> C[Classify Incident]
    C --> D[Retrieve Runbooks]
    D --> E[Select Tools]
    E --> F[Execute Tools]
    F --> G[Assess Risk]
    G --> H{Approval Required?}
    H -->|Yes| I[Escalation-Safe Response]
    H -->|No| J[Standard Response]
    I --> K[Final Answer]
    J --> K[Final Answer]
```

## Design notes

- **Bounded workflow, not a chatbot** — fixed graph nodes with explicit state; each step adds known fields.
- **Deterministic tool selection and risk policy** — tools are chosen by incident type rules; approval gates are rule-based (SEV-1, prod + high-risk types, low confidence).
- **Human approval for risky actions** — rollback, failover, and production config changes require incident commander sign-off; the agent never claims it executed a change.
- **Mocked tools** — telemetry comes from fixture JSON keyed by service/environment; demonstrates the pattern without live Datadog/PagerDuty credentials.
- **RAG grounding** — runbook markdown is chunked, embedded, and retrieved before the response LLM runs.
- **Redaction** — regex-based masking of emails, tokens, keys, and URLs before any LLM call (best-effort, not full DLP).
- **LangSmith** — set `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_API_KEY` for traced runs with consistent metadata/tags; `make evals` scores five canned incidents.

## Limitations

- Redaction is regex-based best-effort, not enterprise DLP.
- Tool telemetry is mocked from fixtures; service resolution maps names to fixture slugs.
- Eval classification can vary slightly on edge cases; keyword coverage is reported as a fraction.

## Development

```bash
make test    # offline unit tests
make evals   # end-to-end eval run (requires OPENAI_API_KEY)
```

## What I'd improve with more time

- Real Datadog/Dynatrace/PagerDuty integrations
- Human approval workflow (Slack bot, ticket creation)
- LangSmith dataset-based evals with CI gates
- Multi-tenant service registry instead of fixture-derived catalog
- Retrieval reranking and role-based tool permissions

See [docs/demo.md](docs/demo.md) for a review-call walkthrough.
