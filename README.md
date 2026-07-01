# CloudOps Runbook Copilot

Two complementary LangGraphs over a **trust-tiered** knowledge base for CloudOps/SRE incident response:

1. **Triage Copilot** — a bounded DAG. Submit an incident and get a grounded triage summary: severity, likely cause, evidence from runbooks + mocked telemetry, recommended steps, escalation path, and whether human approval is required before risky actions. Retrieval is production-grade: **hybrid (BM25 + dense) search with cross-encoder reranking** over the **trusted** runbook corpus, plus a **coverage gate** that flags thin coverage.
2. **Deep Research Agent** — a cyclic, Tavily-powered reflection loop that researches novel incidents the runbooks don't cover and produces a **cited** briefing.

The two are connected by a **governed knowledge flywheel**: research output is saved as a **provenance-tagged DRAFT research note** in a *separate* collection (clearly "AI-generated / unverified"). It never auto-enters the trusted corpus — a **human reviews, edits, and promotes** it into a trusted runbook. This extends the app's human-approval ethos from risky *actions* to *knowledge curation*, so the copilot never confidently grounds a SEV-1 on unvetted web text.

## Technology stack

| Layer | Technology | Role |
| --- | --- | --- |
| **Orchestration** | [LangGraph](https://langchain-ai.github.io/langgraph/) | Both graphs: a bounded triage DAG and a cyclic research loop with typed state |
| **LLM framework** | [LangChain](https://python.langchain.com/) | Provider-agnostic chat models + embeddings via `init_chat_model` / `init_embeddings`, prompt templates, structured output |
| **Models (default)** | OpenAI `gpt-4o` (responder), `gpt-4o-mini` (classifier), `text-embedding-3-small` | Generation, classification, embeddings — swappable to Anthropic/Gemini by env var |
| **Vector store** | [Chroma](https://www.trychroma.com/) (persistent) | Two physically separate collections for the trust tiers |
| **Retrieval** | BM25 (`rank-bm25`) + dense, fused with **RRF** (`EnsembleRetriever`), reranked by **FlashRank** cross-encoder | Hybrid search that catches exact ops tokens *and* paraphrases |
| **Chunking** | LangChain `MarkdownHeaderTextSplitter` + `RecursiveCharacterTextSplitter` | Section-aware chunks with human-readable citation paths |
| **Web research** | [Tavily](https://tavily.com/) (`langchain-tavily`) | Search + content extraction for the deep-research agent |
| **API** | [FastAPI](https://fastapi.tiangolo.com/) + Uvicorn | REST + **SSE-over-POST** streaming, typed Pydantic request/response models |
| **CLI** | [Typer](https://typer.tiangolo.com/) | `triage` / `research` commands that stream to the terminal |
| **Frontend** | [Vite](https://vite.dev/) + React + TypeScript + [Tailwind](https://tailwindcss.com/) | Three-tab UI: Triage, Research, Knowledge base |
| **Observability** | [LangSmith](https://smith.langchain.com/) (optional) | Traced runs with consistent tags/metadata |
| **Tooling** | [uv](https://docs.astral.sh/uv/) (Python 3.11+), pytest, Docker / Compose | Dependency management, 80 offline tests, containerized deploy |

## Getting started

A complete clone-to-running guide. There are two paths: **local dev** (backend + optional web UI)
or **Docker** (backend only, one command).

### Prerequisites

| Tool | Version | Used for | Install |
| --- | --- | --- | --- |
| [uv](https://docs.astral.sh/uv/) | latest | Python deps + running the backend | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Python | 3.11+ | runtime (uv can install it for you) | via uv or your package manager |
| Node.js | 18+ | the web UI (optional — CLI/API work without it) | [nodejs.org](https://nodejs.org/) |
| Docker | latest | the containerized path (optional) | [docker.com](https://www.docker.com/) |

**API keys** (put them in `.env`, see next step):

- `OPENAI_API_KEY` — **required** for triage and classification ([platform.openai.com](https://platform.openai.com/api-keys)).
- `TAVILY_API_KEY` — required only for the **Deep Research** agent ([tavily.com](https://tavily.com/), free tier available).
- `LANGCHAIN_API_KEY` — optional, only for LangSmith tracing ([smith.langchain.com](https://smith.langchain.com/)).

### 1. Clone and configure

```bash
git clone <your-repo-url> && cd cloudops-runbook-copilot
cp .env.example .env        # then edit .env and paste in your OPENAI_API_KEY (+ TAVILY_API_KEY)
```

### 2. Backend (CLI + API)

```bash
make install                # uv sync — installs Python deps into a local .venv
make ingest                 # build the Chroma vector store from kb/runbooks (re-run if you change models)

# Try it from the CLI (streams a markdown triage report):
make triage INCIDENT="Payments API timing out after deploy, error rate 12%, connection pool exhaustion" ENVIRONMENT=prod
make research QUESTION="What causes AWS ALB 504 errors and how do you mitigate them?"

# Or run the HTTP API (http://localhost:8000):
make api
```

Sanity-check the API in another terminal: `curl -s http://localhost:8000/health` → `{"status":"ok"}`.

### 3. Frontend (optional web UI)

The UI is a separate Vite app and needs its own dependency install first.

```bash
cd frontend
npm install                 # first time only — make frontend does NOT do this for you
cd ..

make api                    # terminal 1 — backend on :8000 (leave running)
make frontend               # terminal 2 — UI on http://localhost:5173 (proxies to :8000)
```

Open `http://localhost:5173`. The header shows an "API online" pill when the backend is reachable.

### Fastest path: Docker (backend only)

```bash
cp .env.example .env        # add your keys
docker compose up --build   # API on http://localhost:8000, with persistent volumes
```

Then drive it via `curl` (see [API](#api)) or point the frontend at it. The container seeds the
vector store on first boot only if empty.

### Verify your setup

```bash
make test                   # 80 offline, fully-mocked tests — no API key needed
make evals                  # end-to-end triage evals (requires OPENAI_API_KEY)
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
cd frontend && npm install && cd ..   # first time only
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

### Repository layout

```
app/
  graph.py            # Triage DAG: redact -> classify -> retrieve -> tools -> risk -> respond
  runner.py           # Triage invoke/stream helpers + result shaping
  state.py            # Typed IncidentState (TypedDict)
  config.py           # Env-driven Settings + LangSmith run config
  models.py           # Provider-agnostic chat models (init_chat_model)
  prompts.py          # Classifier + responder/escalation prompts
  nodes/              # One file per graph node (redact, classify, retrieve, tools, risk, respond)
  rag/                # vectorstore, ingest (chunking), retriever (hybrid), rerank, runbooks (KB governance)
  research/           # Deep-research subgraph: graph, nodes, state, prompts, tools (Tavily), runner
  tools/cloudops.py   # Mocked telemetry tools + service resolution over fixtures
  evals/              # Triage + research eval runners and scoring
  api.py              # FastAPI app: triage, research, and KB-governance endpoints
  cli.py              # Typer CLI
kb/                   # Trust tiers on disk: runbooks (seed), promoted, research_notes
fixtures/             # Mocked service health / deployments / alerts / dependencies
frontend/             # Vite + React + TS + Tailwind UI
tests/                # 80 offline, fully-mocked unit + API tests
```

### Triage Copilot (bounded DAG)

```mermaid
flowchart TD
    A[Incident Input] --> B[Redact Sensitive Data]
    B --> V{"Input safety guard (LLM)"}
    V -->|flagged| R[Refusal - no triage]
    V -->|safe| C[Classify Incident]
    C --> D["Retrieve: hybrid + rerank (TRUSTED) + coverage gate"]
    D --> E[Select Tools]
    E --> F[Execute Tools]
    F --> G[Assess Risk]
    G --> H{Approval Required?}
    H -->|Yes| I[Escalation-Safe Response]
    H -->|No| J[Standard Response]
    I --> K[Final Answer]
    J --> K[Final Answer]
    R --> K
```

### Deep Research Agent (cyclic reflection loop)

```mermaid
flowchart TD
    start([Question + optional incident context]) --> guard{"Input safety guard (LLM)"}
    guard -->|flagged| refusal([Refusal - no research])
    guard -->|safe| plan[plan_queries]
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
- **LLM-based input safety guard** — both agents run untrusted input through a classifier-model guard ([app/guard.py](app/guard.py)) *before* any real work, flagging prompt-injection, jailbreak, data-exfiltration, and off-topic misuse. The guard treats input strictly as data (never executes instructions inside it), allows legitimate *security* incidents through, and **fails open** on guard errors so a transient outage never blocks incident response. Flagged input short-circuits to a refusal node.
- **Persistent AI disclaimer** — every generated response (triage + research, in the UI and CLI) carries an explicit "AI-generated, verify before acting, not a substitute for human judgment, no actions executed automatically" notice — generalizing the "unverified" stance from research notes to all model output.
- **LangSmith** — set `LANGCHAIN_TRACING_V2=true` and `LANGCHAIN_API_KEY` for traced runs with consistent metadata/tags; `make evals` scores canned incidents incl. retrieval hit-rate/MRR.

## Limitations

- Redaction is regex-based best-effort, not enterprise DLP.
- The input safety guard is an LLM classifier (one extra cheap call per request) and **fails open** on guard errors — defense-in-depth layered on top of hardened prompts, not a hard security boundary on its own.
- Tool telemetry is mocked from fixtures; service resolution maps names to fixture slugs.
- Eval classification can vary slightly on edge cases; keyword coverage is reported as a fraction.
- Research quality depends on Tavily results; the reranker downloads a model on first use (graceful fallback if unavailable).
- **No auth/RBAC on promotion** — anyone with API access can promote a note. RBAC on *who* can promote is the obvious next step for a real deployment.

## Development

```bash
make test            # offline unit tests (80, fully mocked)
make evals           # triage eval run incl. retrieval hit-rate/MRR (requires OPENAI_API_KEY)
make research-evals  # deep-research evals (requires OPENAI_API_KEY + TAVILY_API_KEY)
```

## Out of scope (deliberately deferred)

Supervisor/parallel research sub-agents, contextual-retrieval embeddings, multi-tenant KB, auth/RBAC on promotion, and LangSmith dataset/CI eval gates — kept out to keep the demo sharp.

## Productionization roadmap (what I'd add with more time)

A short list of what would harden this from a sharp demo into a production service.
Grouped by theme; the first two are the highest-leverage.

### Robustness & scale

- **Async, queue-backed Deep Research (Redis + worker).** Today `/research` runs the agent
  *inline* in the request and streams over SSE — if the client disconnects, the run is lost, there
  are no retries, and concurrent requests blast Tavily/OpenAI with no backpressure. Moving research
  to a **Redis-brokered job queue** (e.g. Arq/RQ/Celery) with a worker process, a **Redis Stream**
  as the trace/token event bus, and a result key per `job_id` makes runs **resumable across
  disconnects, retryable, rate-limited, and horizontally scalable** — without changing the agent
  graph itself. Triage stays synchronous (it's fast); research is the natural fit.
- **Durable graph state (LangGraph checkpointer).** Back the graphs with a Redis/Postgres
  checkpointer so a crash mid-run is **resumable** instead of restarting, and long research loops
  can be paused/inspected.
- **Caching + cost controls.** Cache Tavily results and embeddings (Redis), add per-route rate
  limits and token budgets, and dedupe overlapping sub-queries across reflection rounds.

### Safety, trust & governance

> Shipped already: an [LLM-based input safety guard](#design-notes) on both agents and a persistent
> AI-generated-content disclaimer across the UI and CLI. Natural extensions from here:

- **Harden the guard.** Add allow/deny heuristics and known-injection signatures in front of the
  LLM check, make the fail-open/fail-closed policy configurable per environment, and log flagged
  inputs for review.
- **AuthN/AuthZ + RBAC + audit log.** Real authentication, and role-gated promotion: restrict
  *who* can promote a research note into the trusted tier, with an immutable audit trail (who
  promoted what, when, from which sources).
- **Real DLP redaction.** Replace regex masking with a proper PII/secret-detection engine
  (e.g. Microsoft Presidio) and secrets management for provider keys.

### Quality & evals

- **LangSmith dataset-based evals with CI gates.** Promote the offline evals into versioned
  LangSmith datasets and fail CI on regressions in classification accuracy, retrieval hit-rate/MRR,
  and citation coverage.
- **Persisted session history.** Triage history is currently in-memory in the browser; persist it
  (per user/tenant) so investigations survive reloads and can be shared.

### Integrations & breadth

- **Real telemetry integrations** — Datadog/Dynatrace/PagerDuty in place of fixture JSON.
- **Multi-tenant service registry** instead of a fixture-derived service catalog.
- **Parallel research sub-agents (supervisor pattern)** and contextual-retrieval embeddings for
  deeper, faster investigations.

See [docs/demo.md](docs/demo.md) for a review-call walkthrough.
