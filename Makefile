.PHONY: install sync ingest triage research test evals research-evals api frontend

install: sync

sync:
	uv sync

ingest:
	uv run python -m app.rag.ingest

INCIDENT ?= Checkout API throwing 5xx after deploy
ENVIRONMENT ?= unknown
QUESTION ?= What causes AWS ALB 504 errors and how do you mitigate them?

triage:
	uv run python -m app.cli triage --incident "$(INCIDENT)" --environment "$(ENVIRONMENT)"

research:
	uv run python -m app.cli research --question "$(QUESTION)"

test:
	uv run pytest -q

evals:
	uv run python -m app.evals.run_evals

research-evals:
	uv run python -m app.evals.run_research_evals

api:
	uv run uvicorn app.api:app --reload --port 8000

frontend:
	cd frontend && npm run dev
