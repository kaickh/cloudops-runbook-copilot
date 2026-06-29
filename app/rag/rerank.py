"""Cross-encoder reranking via FlashRank.

FlashRank runs a quantized cross-encoder locally on CPU (no extra API key), so
it is a good default for a self-contained demo. Building it can fail if the
model cannot be downloaded; callers treat ``None`` as "rerank unavailable" and
fall back to plain dense retrieval.
"""

from functools import lru_cache

from app.config import settings


@lru_cache(maxsize=1)
def get_reranker():
    if not settings.rerank_enabled:
        return None
    try:
        from langchain_community.document_compressors.flashrank_rerank import (
            FlashrankRerank,
        )

        return FlashrankRerank(
            model=settings.reranker_model,
            top_n=settings.retrieval_k,
        )
    except Exception:  # pragma: no cover - environment/network dependent
        return None
