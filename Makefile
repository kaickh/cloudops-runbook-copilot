.PHONY: install sync ingest triage test evals api frontend

install: sync

sync:
	uv sync

ingest:
	uv run python -m app.rag.ingest

INCIDENT ?= Checkout API throwing 5xx after deploy
ENVIRONMENT ?= unknown

triage:
	uv run python -m app.cli triage --incident "$(INCIDENT)" --environment "$(ENVIRONMENT)"

test:
	uv run pytest -q

evals:
	uv run python -m app.evals.run_evals

api:
	uv run uvicorn app.api:app --reload --port 8000

frontend:
	cd frontend && npm run dev
