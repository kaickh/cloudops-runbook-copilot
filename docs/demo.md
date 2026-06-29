# Demo Walkthrough

Ordered script for a review call or live demo.

## 1. Problem

CloudOps teams need fast, grounded incident triage: severity, likely cause, evidence, and safe next steps — without an autonomous agent executing production changes.

## 2. Architecture

Open `app/graph.py` and walk through the LangGraph state machine:

redact → classify → retrieve runbooks → select/execute tools → assess risk → standard or escalation-safe response.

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

## 6. LangSmith

Open project `cloudops-runbook-copilot`. Show traced runs with tags `take-home`, `langgraph`, `incident-triage` and metadata (`environment`, `service_hint`, `assignment`).

## 7. Evals

```bash
make evals
```

Five canned incidents; per-case PASS/FAIL on type, severity, approval, tools; keyword coverage as a fraction.

## 8. Tradeoffs

- Bounded graph vs open-ended agent — predictable, reviewable, demo-safe.
- Mocked tools — fast, deterministic, no vendor credentials.
- Regex redaction — production-aware without claiming full DLP.
- Service name resolution — slugifies LLM guesses against fixture catalog; flags generic telemetry when unresolved.

## 9. Docker (optional)

```bash
docker build -t cloudops-copilot .
docker run --rm -p 8000:8000 --env-file .env cloudops-copilot
```

First boot ingests runbooks, then serves the API.
