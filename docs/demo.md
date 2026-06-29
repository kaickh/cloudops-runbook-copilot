# Demo Walkthrough

Ordered script for a review call or live demo.

## 1. Problem

CloudOps teams need fast, grounded incident triage: severity, likely cause, evidence, and safe next steps — without an autonomous agent executing production changes.

## 2. Architecture

Two LangGraphs over a trust-tiered KB:

- **Triage** (`app/graph.py`, bounded DAG): redact → classify → **hybrid-retrieve + rerank (trusted) + coverage gate** → select/execute tools → assess risk → standard or escalation-safe response.
- **Deep Research** (`app/research/graph.py`, cyclic loop): plan_queries → search_web → read_sources → reflect → (loop or) synthesize.

Trust is enforced by two separate Chroma collections; research output is a draft until a human promotes it.

## 3. Run an incident (CLI)

```bash
make triage INCIDENT="Checkout API 5xx after deploy" ENVIRONMENT=prod
```

Point out: live token streaming, markdown sections, runbook citations, mocked telemetry aligned to `checkout-api` fixtures.

## 4. Run an incident (API)

```bash
make api
```

- `GET /health`
- `POST /triage` — structured JSON for a frontend
- `POST /triage/stream` — SSE token stream + final `done` payload

## 5. Guardrails

- Redaction: incident with `john@acme.com` and `sk-live-...` — show masked text never reaches the model raw.
- Risk routing: SEV-1 prod deployment regression → `Human Approval Required` section; minor dev issue → standard path.

## 6. The governed knowledge flywheel (the money beat)

Run this end-to-end in the UI to show knowledge curation, not just retrieval:

1. **Weak-coverage triage** — submit a novel incident the runbooks don't cover (e.g. "AWS ALB returning 504s intermittently under load"). Point out the **coverage badge** (low `kb_coverage`) and that triage honestly flags thin coverage instead of bluffing.
2. **Handoff** — click **"Run deep research on this"**. It pre-seeds the Research tab.
3. **Deep research** — watch the live **research trace**: planned sub-queries → sources read (with links) → reflection verdict ("gaps found, continuing" → looping) → a streamed, **cited** report.
4. **Draft note** — click **"Save as research note"**. In the **Knowledge base** tab it lands in the **Research Notes** zone with an "AI-generated / unverified" badge + provenance (model, date, source URLs). It is *not* a runbook.
5. **Review & promote** — open the note's editor, edit/verify the content, and confirm the explicit "you are promoting AI-generated content into the trusted KB" prompt. It now appears under **Trusted Runbooks**.
6. **Re-triage, now grounded** — resubmit the same incident; coverage is strong and the response cites the freshly-promoted runbook.

The point: research *accelerates drafting*, humans *gate quality*, and the copilot always knows what's verified.

## 7. LangSmith

Open project `cloudops-runbook-copilot`. Show traced runs with tags and metadata (`environment`, `service_hint`, `assignment`).

## 8. Evals

```bash
make evals           # triage incl. retrieval hit-rate + MRR vs expected trusted source
make research-evals  # research: cites >= N unique sources, expected terms (live)
```

Per-case PASS/FAIL on type, severity, approval, tools; keyword coverage + retrieval metrics. A governance-invariant test asserts a research note is never returned as a trusted source until promoted.

## 9. Tradeoffs

- Bounded triage DAG vs cyclic research loop — predictable triage, exploratory research, each shaped to its job.
- Trust isolation + human promotion — no auto-ingesting web text into the SRE KB.
- Hybrid + rerank — BM25 catches exact ops tokens (`504`, `connection pool`) that embeddings miss.
- Mocked tools / regex redaction — production-aware without vendor creds or full DLP claims.

## 10. Docker (optional)

```bash
docker compose up --build
```

Persistent volumes for the vector store and KB tiers; non-destructive `seed_if_empty` on boot.
