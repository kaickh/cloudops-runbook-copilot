#!/bin/sh
set -e

# Ensure the writable knowledge-base tiers exist (mounted as volumes in compose).
mkdir -p kb/promoted kb/research_notes

# Non-destructive: only ingest from disk if the trusted collection is empty.
echo "Seeding vector store if empty..."
uv run python -c "from app.rag.ingest import seed_if_empty; print('ingested', seed_if_empty(), 'chunks')"

exec uv run uvicorn app.api:app --host 0.0.0.0 --port 8000
