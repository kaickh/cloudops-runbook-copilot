.PHONY: sync ingest triage test evals

sync:
	uv sync

ingest:
	uv run python -m app.rag.ingest

INCIDENT ?= Checkout API throwing 5xx after deploy

triage:
	uv run python -m app.cli triage --incident "$(INCIDENT)"

test:
	uv run pytest -q

evals:
	uv run python -m app.evals.run_evals
