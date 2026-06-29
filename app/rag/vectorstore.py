from langchain.embeddings import init_embeddings
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

from app.config import settings

# Monotonic counter bumped on any knowledge-base mutation (ingest, add, delete,
# promote). Retrievers cache expensive in-memory structures (e.g. the BM25
# index) keyed by this version so they transparently rebuild after a change.
_kb_version = 0


def kb_version() -> int:
    return _kb_version


def bump_kb_version() -> int:
    global _kb_version
    _kb_version += 1
    return _kb_version


def get_embeddings() -> Embeddings:
    return init_embeddings(
        settings.embedding_model,
        provider=settings.embedding_provider,
    )


def get_vectorstore(collection_name: str | None = None) -> Chroma:
    return Chroma(
        collection_name=collection_name or settings.collection_name,
        embedding_function=get_embeddings(),
        persist_directory=str(settings.vectorstore_dir),
    )
