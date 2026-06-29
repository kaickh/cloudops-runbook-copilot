# AGENTS.md — CloudOps Runbook Copilot

Orientation for AI agents and contributors working in this repo.

## What this is
A bounded agentic app that triages production incidents for CloudOps/SRE engineers. Given
an incident description, it classifies type/severity, redacts sensitive text, retrieves
runbook context (RAG), calls mocked operational tools, decides if human approval is needed,
and returns a grounded, structured triage summary. Built with LangGraph (state/control
flow), LangChain (models/tools/RAG), and LangSmith (tracing/evals).

## Repo map
```
app/
  cli.py          # CLI entry point (triage command)
  api.py          # optional FastAPI endpoint
  config.py       # env + settings
  graph.py        # LangGraph wiring (nodes + edges + conditional routing)
  state.py        # IncidentState TypedDict (single source of truth)
  models.py       # chat model + embeddings construction (provider abstraction)
  prompts.py      # classification + response prompts
  nodes/          # one node per file: redact, classify, retrieve, tools, risk, respond
  rag/            # ingest, vectorstore, retriever
  tools/          # cloudops.py — mocked @tool wrappers
  evals/          # run_evals.py, scoring.py
kb/runbooks/      # markdown knowledge base (RAG source)
fixtures/         # deterministic JSON for mocked tools
evals/            # incidents.jsonl eval dataset
tests/            # unit tests for pure logic
docs/plans/       # staged build plans (00 overview, 01-07 stages)
```

## Toolchain
- `uv` for dependencies and running. Python 3.11+.
- Common targets (defined in `Makefile`): `make install`, `make ingest`, `make triage`,
  `make evals`, `make test`.

## Conventions
- See `.cursor/rules/` for detailed standards (project context, LangGraph/LangChain,
  Python style). Read those before making changes.
- State flows only through `IncidentState`. Nodes are small, single-purpose functions.
- Tool selection and risk policy are deterministic and inspectable.

## Do NOT
- Do NOT make real cloud/Datadog/Dynatrace/PagerDuty calls — tools are mocked fixtures.
- Do NOT let secrets/PII reach the LLM or appear in responses — redact first.
- Do NOT claim the agent executed real production changes (no "I rolled back prod").
  Recommend actions; gate risky ones behind human approval.
- Do NOT request hidden chain-of-thought from models — only short reason summaries.
