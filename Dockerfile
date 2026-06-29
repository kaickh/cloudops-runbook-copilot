FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends curl \
    && rm -rf /var/lib/apt/lists/* \
    && curl -LsSf https://astral.sh/uv/install.sh | sh

ENV PATH="/root/.local/bin:${PATH}"

COPY pyproject.toml uv.lock README.md ./
COPY app ./app
COPY kb ./kb
COPY fixtures ./fixtures
COPY evals ./evals

RUN uv sync --no-dev

# Pre-pull the FlashRank cross-encoder so the first request doesn't pay the
# model download cost (best-effort; reranking degrades gracefully if absent).
RUN uv run python -c "from app.rag.rerank import get_reranker; get_reranker()" || true

COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

EXPOSE 8000

CMD ["/docker-entrypoint.sh"]
