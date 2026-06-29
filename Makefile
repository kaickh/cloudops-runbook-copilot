.PHONY: sync ingest triage

sync:
	uv sync

ingest:
	uv run python -m app.rag.ingest

INCIDENT ?= Checkout API throwing 5xx after deploy

triage:
	uv run python -m app.cli triage --incident "$(INCIDENT)"
