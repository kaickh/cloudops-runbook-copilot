"""Tier-aware hybrid retrieval.

Production-grade retrieval for ops text: cast a wide net with hybrid search
(BM25 sparse + dense embeddings fused via Reciprocal Rank Fusion), then rerank
down to the top-k with a cross-encoder. BM25 is what catches exact ops tokens
like ``504``, ``context deadline exceeded`` or ``connection pool`` that pure
embeddings often miss.

Trust tiers are physically separated into two Chroma collections; triage grounds
on the trusted tier, while AI-generated research notes are retrieved separately
and clearly labeled as unverified.
"""

from langchain_classic.retrievers import (
    ContextualCompressionRetriever,
    EnsembleRetriever,
)
from langchain_community.retrievers import BM25Retriever
from langchain_core.documents import Document

from app.config import settings
from app.rag.rerank import get_reranker
from app.rag.vectorstore import get_vectorstore, kb_version

# Cache built retrievers keyed by (collection, kb_version) so the in-memory BM25
# index is reused across requests but rebuilt after any KB mutation.
_retriever_cache: dict[str, tuple[int, object, bool]] = {}


def _load_documents(collection: str) -> list[Document]:
    data = get_vectorstore(collection).get()
    documents = data.get("documents") or []
    metadatas = data.get("metadatas") or []
    return [
        Document(page_content=content, metadata=metadata or {})
        for content, metadata in zip(documents, metadatas)
    ]


def _build_retriever(collection: str) -> tuple[object | None, bool]:
    """Return (retriever, has_reranker). retriever is None for an empty tier."""
    documents = _load_documents(collection)
    if not documents:
        return None, False

    vectorstore = get_vectorstore(collection)
    dense = vectorstore.as_retriever(
        search_kwargs={"k": settings.retrieval_fetch_k}
    )
    bm25 = BM25Retriever.from_documents(documents)
    bm25.k = settings.retrieval_fetch_k

    ensemble = EnsembleRetriever(
        retrievers=[bm25, dense],
        weights=[settings.bm25_weight, settings.dense_weight],
    )

    reranker = get_reranker()
    if reranker is not None:
        compression = ContextualCompressionRetriever(
            base_compressor=reranker,
            base_retriever=ensemble,
        )
        return compression, True

    return ensemble, False


def _get_retriever(collection: str) -> tuple[object | None, bool]:
    cached = _retriever_cache.get(collection)
    if cached is not None and cached[0] == kb_version():
        return cached[1], cached[2]

    retriever, has_reranker = _build_retriever(collection)
    _retriever_cache[collection] = (kb_version(), retriever, has_reranker)
    return retriever, has_reranker


def _enrich_query(
    query: str,
    incident_type: str | None = None,
    service: str | None = None,
) -> str:
    extras: list[str] = []
    if incident_type and incident_type != "unknown":
        extras.append(incident_type.replace("_", " "))
    if service:
        extras.append(service)
    if extras:
        return f"{query}\n\n{' '.join(extras)}"
    return query


def _to_result(doc: Document, score: float | None) -> dict:
    metadata = doc.metadata or {}
    return {
        "title": metadata.get("title", ""),
        "section": metadata.get("section", ""),
        "chunk": doc.page_content,
        "source": metadata.get("source", ""),
        "source_type": metadata.get("source_type", "curated_runbook"),
        "status": metadata.get("status", ""),
        # Coerce numpy float (from the reranker) to a JSON-serializable float.
        "score": None if score is None else float(score),
    }


def _retrieve(
    query: str,
    *,
    collection: str,
    incident_type: str | None = None,
    service: str | None = None,
    k: int | None = None,
) -> list[dict]:
    if not query.strip():
        return []

    limit = k if k is not None else settings.retrieval_k
    retriever, has_reranker = _get_retriever(collection)
    if retriever is None:
        return []

    enriched = _enrich_query(query, incident_type, service)

    if has_reranker:
        docs = retriever.invoke(enriched)
        return [
            _to_result(doc, doc.metadata.get("relevance_score"))
            for doc in docs[:limit]
        ]

    # Fallback: no cross-encoder available. Use dense relevance scores directly
    # so the coverage gate still has a usable [0, 1] signal.
    scored = get_vectorstore(collection).similarity_search_with_relevance_scores(
        enriched, k=limit
    )
    return [_to_result(doc, score) for doc, score in scored]


def retrieve_trusted(
    query: str,
    incident_type: str | None = None,
    service: str | None = None,
    k: int | None = None,
) -> list[dict]:
    return _retrieve(
        query,
        collection=settings.collection_name,
        incident_type=incident_type,
        service=service,
        k=k,
    )


def retrieve_notes(query: str, k: int | None = None) -> list[dict]:
    return _retrieve(query, collection=settings.notes_collection_name, k=k)


# Backwards-compatible alias for the trusted tier.
def retrieve(query: str, k: int | None = None) -> list[dict]:
    return retrieve_trusted(query, k=k)
