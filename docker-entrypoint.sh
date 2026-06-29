#!/bin/sh
set -e

if [ ! -d ".chroma" ]; then
  echo "Vector store not found; running ingest..."
  uv run python -m app.rag.ingest
fi

exec uv run uvicorn app.api:app --host 0.0.0.0 --port 8000
