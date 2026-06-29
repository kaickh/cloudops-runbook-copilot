from langchain.embeddings import init_embeddings
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings

from app.config import settings


def get_embeddings() -> Embeddings:
    return init_embeddings(
        settings.embedding_model,
        provider=settings.embedding_provider,
    )


def get_vectorstore() -> Chroma:
    return Chroma(
        collection_name=settings.collection_name,
        embedding_function=get_embeddings(),
        persist_directory=str(settings.vectorstore_dir),
    )
