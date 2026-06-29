# CloudOps Runbook Copilot

Two complementary LangGraphs over a **trust-tiered** knowledge base for CloudOps/SRE incident response:

1. **Triage Copilot** — a bounded DAG. Submit an incident and get a grounded triage summary: severity, likely cause, evidence from runbooks + mocked telemetry, recommended steps, escalation path, and whether human approval is required before risky actions. Retrieval is production-grade: **hybrid (BM25 + dense) search with cross-encoder reranking** over the **trusted** runbook corpus, plus a **coverage gate** that flags thin coverage.
2. **Deep Research Agent** — a cyclic, Tavily-powered reflection loop that researches novel incidents the runbooks don't cover and produces a **cited** briefing.

The two are connected by a **governed knowledge flywheel**: research output is saved as a **provenance-tagged DRAFT research note** in a *separate* collection (clearly "AI-generated / unverified"). It never auto-enters the trusted corpus — a **human reviews, edits, and promotes** it into a trusted runbook. This extends the app's human-approval ethos from risky *actions* to *knowledge curation*, so the copilot never confidently grounds a SEV-1 on unvetted web text.

## Quickstart

```bash
cp .env.example .env   # add OPENAI_API_KEY (+ TAVILY_API_KEY for research, optional LangSmith)
make install
make ingest
make triage INCIDENT="Payments API timing out after deploy, error rate 12%, connection pool exhaustion"
make research QUESTION="What causes AWS ALB 504 errors and how do you mitigate them?"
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

Set `ALLOWED_ORIGINS` (comma-separated) to restrict CORS in non-dev deployments. Default is `*`. Triage validates `incident_text` length and the `environment` enum, and emits an `error` SSE event (instead of a broken stream) on failure.

### Deep research

```bash
# Blocking JSON
curl -s -X POST http://localhost:8000/research \
  -H 'content-type: application/json' \
  -d '{"question":"What causes AWS ALB 504 errors and how do you mitigate them?"}'

# Streaming SSE: trace events (planned queries, sources read, reflection verdict) + report tokens + done
curl -N -X POST http://localhost:8000/research/stream \
  -H 'content-type: application/json' \
  -d '{"question":"Redis replica failover storm remediation"}'
```

Requires `TAVILY_API_KEY`. Bounded by `MAX_RESEARCH_ITERATIONS` (default 3) plus a graph `recursion_limit`.

### Knowledge base governance

| Method & path | Purpose |
| --- | --- |
| `GET /runbooks` | List trusted runbooks (seed / uploaded / promoted) |
| `POST /runbooks` | Add a human-authored trusted runbook (paste) |
| `POST /runbooks/upload` | Upload a `.md`/`.txt` trusted runbook (multipart) |
| `DELETE /runbooks/{slug}` | Delete an uploaded/promoted runbook (seed is read-only) |
| `GET /research/notes` | List unverified AI-generated research notes |
| `POST /research/notes` | Save a research report as a DRAFT note (provenance front-matter) |
| `GET /research/notes/{slug}` | Fetch a note for review/editing |
| `DELETE /research/notes/{slug}` | Discard a draft note |
| `POST /runbooks/promote` | **Human-gated**: promote a reviewed/edited note into the trusted tier |

`POST /runbooks/promote` is the *only* path by which AI-generated content becomes trusted, and it always carries a human-edited title/content. Validation errors map to `400`/`404`/`413` via a typed error hierarchy.

## Frontend

Web UI in `frontend/` (Vite + React + TypeScript + Tailwind):

```bash
make api        # terminal 1 — backend on :8000
make frontend   # terminal 2 — UI on :5173
```

Three tabs:

- **Triage** — incident form, example presets, live streaming markdown, severity/risk badges, approval banner, session history. On weak runbook coverage it shows a coverage badge and a **"Run deep research on this"** handoff that pre-seeds the Research tab.
- **Research** — question input, streaming cited report, a live **research-trace** panel (sub-queries, sources with links, reflection verdicts), and **"Save as research note"**.
- **Knowledge base** — two clearly separated zones: **Trusted Runbooks** (seed/uploaded/promoted, with delete + upload/paste) and **Research Notes** (each with an "AI-generated / unverified" badge + provenance). "Review & promote" opens a markdown editor with an explicit "you are promoting AI-generated content" confirmation.

See [frontend/README.md](frontend/README.md) for details.

## Docker

```bash
docker compose up --build   # API on :8000, with persistent volumes
# or plain docker:
docker build -t cloudops-copilot .
docker run --rm -p 8000:8000 --env-file .env cloudops-copilot
```

Compose persists the Chroma store (`chroma` volume) and the writable KB tiers (`kb/promoted`, `kb/research_notes`) so uploads, notes, and promotions survive restarts. On first start the container seeds the vector store **only if empty** (`seed_if_empty`, non-destructive), and the image pre-pulls the FlashRank model.

## Example CLI output

```bash
make triage INCIDENT="Checkout API 5xx after deploy" ENVIRONMENT=prod
```

Streams a markdown triage report with sections: Summary, Severity, Likely Cause, Evidence, Recommended Steps, Human Approval Required (when high risk), Escalation, Sources.

## Architecture

### Triage Copilot (bounded DAG)

```mermaid
flowchart TD
    A[Incident Input] --> B[Redact Sensitive Data]
    B --> C[Classify Incident]
    C --> D["Retrieve: hybrid + rerank (TRUSTED) + coverage gate"]
    D --> E[Select Tools]
    E --> F[Execute Tools]
    F --> G[Assess Risk]
    G --> H{Approval Required?}
    H -->|Yes| I[Escalation-Safe Response]
    H -->|No| J[Standard Response]
    I --> K[Final Answer]
    J --> K[Final Answer]
```

### Deep Research Agent (cyclic reflection loop)

```mermaid
flowchart TD
    start([Question + optional incident context]) --> plan[plan_queries]
    plan --> web[search_web - Tavily]
    web --> read[read_sources - extract]
    read --> reflect{reflect: sufficient?}
    reflect -->|"no, iters < max"| plan
    reflect -->|"yes or max"| synth[synthesize cited report]
    synth --> done([Cited briefing])
```

### Governed knowledge flywheel (trust tiers)

```mermaid
flowchart TD
    triage["Triage (weak coverage)"] -. user action .-> research[Deep Research Agent]
    research --> note["Save as DRAFT research note (provenance)"]
    note --> notesStore[(Research Notes collection - unverified)]
    notesStore -. labeled, down-weighted .-> triage
    notesStore --> review["Human review + edit"]
    review -->|promote| trusted[(Trusted Runbooks collection)]
    trusted --> triage
```

### RAG retrieval pipeline

```mermaid
flowchart LR
    q[Query + incident_type/service] --> bm25[BM25 sparse]
    q --> dense[Chroma dense]
    bm25 --> rrf[EnsembleRetriever - RRF]
    dense --> rrf
    rrf --> rerank["FlashRank cross-encoder (top_n)"]
    rerank --> gate["coverage gate -> kb_coverage"]
```

Trust is enforced by **physical separation** into two Chroma collections: `runbooks` (trusted: seed + uploads + promoted) and `research_notes` (AI-generated drafts). Every chunk carries provenance metadata (`source_type`, `status`, `origin_urls`, `generated_by`, `created_at`, `section`, `title`, `source`). Triage grounds on the trusted tier; research notes appear only as clearly-labeled, down-weighted supplementary context, and the responder is instructed to caveat any reliance on them.

## Design notes

- **Bounded workflow, not a chatbot** — fixed graph nodes with explicit state; each step adds known fields.
- **Deterministic tool selection and risk policy** — tools are chosen by incident type rules; approval gates are rule-based (SEV-1, prod + high-risk types, low confidence).
- **Human approval for risky actions** — rollback, failover, and production config changes require incident commander sign-off; the agent never claims it executed a change.
- **Mocked tools** — telemetry comes from fixture JSON keyed by service/environment; demonstrates the pattern without live Datadog/PagerDuty credentials.
- **Production-grade RAG** — section-aware markdown chunking (`MarkdownHeaderTextSplitter`, so citations read "Payments API Timeouts > Connection pool timeouts after deploy"), hybrid BM25 + dense retrieval fused with RRF, then a FlashRank cross-encoder rerank (local/CPU, graceful fallback to dense). A coverage gate exposes `kb_coverage`/`kb_coverage_weak`.
- **Trust tiers + provenance** — two physically separate Chroma collections; every chunk is provenance-tagged. Triage grounds on the trusted tier; unverified notes are down-weighted and explicitly labeled.
- **Human-gated knowledge curation** — research notes are drafts; only an explicit human promote turns one into a trusted runbook. Ingest is **non-destructive** and idempotent (delete-by-source then re-add with deterministic ids), so uploads/promotions don't wipe the store.
- **Two graph shapes, on purpose** — triage is a deterministic DAG (predictable, reviewable); research is a cyclic reflection loop bounded by `max_research_iterations` + `recursion_limit`.
- **Redaction** — regex-based masking of emails, tokens, keys, and URLs before any LLM call (best-effort, not full DLP).
- **LangSmith** — set `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_API_KEY` for traced runs with consistent metadata/tags; `make evals` scores canned incidents incl. retrieval hit-rate/MRR.

## Limitations

- Redaction is regex-based best-effort, not enterprise DLP.
- Tool telemetry is mocked from fixtures; service resolution maps names to fixture slugs.
- Eval classification can vary slightly on edge cases; keyword coverage is reported as a fraction.
- Research quality depends on Tavily results; the reranker downloads a model on first use (graceful fallback if unavailable).
- **No auth/RBAC on promotion** — anyone with API access can promote a note. RBAC on *who* can promote is the obvious next step for a real deployment.

## Development

```bash
make test            # offline unit tests (71, fully mocked)
make evals           # triage eval run incl. retrieval hit-rate/MRR (requires OPENAI_API_KEY)
make research-evals  # deep-research evals (requires OPENAI_API_KEY + TAVILY_API_KEY)
```

## Out of scope (deliberately deferred)

Supervisor/parallel research sub-agents, contextual-retrieval embeddings, multi-tenant KB, auth/RBAC on promotion, and LangSmith dataset/CI eval gates — kept out to keep the demo sharp.

## What I'd improve with more time

- Real Datadog/Dynatrace/PagerDuty integrations
- RBAC + audit log on promotion (who promoted what, when)
- LangSmith dataset-based evals with CI gates
- Parallel research sub-agents (supervisor pattern) and contextual-retrieval embeddings
- Multi-tenant service registry instead of fixture-derived catalog

See [docs/demo.md](docs/demo.md) for a review-call walkthrough.
