from app.config import settings
from app.rag.vectorstore import get_vectorstore


def retrieve(query: str, k: int | None = None) -> list[dict]:
    if not query.strip():
        return []

    limit = k if k is not None else settings.retrieval_k
    results = get_vectorstore().similarity_search_with_relevance_scores(query, k=limit)

    return [
        {
            "title": doc.metadata.get("title", ""),
            "chunk": doc.page_content,
            "source": doc.metadata.get("source", ""),
            "score": score,
        }
        for doc, score in results
    ]
