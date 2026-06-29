import re
import shutil

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings
from app.rag.vectorstore import get_vectorstore

_H1_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)


def _title_from_content(content: str, path: str) -> str:
    match = _H1_RE.search(content)
    if match:
        return match.group(1).strip()
    return path.rsplit("/", 1)[-1].removesuffix(".md")


def ingest() -> int:
    if settings.vectorstore_dir.exists():
        shutil.rmtree(settings.vectorstore_dir)

    loader = DirectoryLoader(
        str(settings.runbooks_dir),
        glob="*.md",
        loader_cls=TextLoader,
    )
    documents = loader.load()

    for doc in documents:
        source = doc.metadata.get("source", "")
        doc.metadata["title"] = _title_from_content(doc.page_content, source)
        doc.metadata["source"] = source

    splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
    chunks = splitter.split_documents(documents)

    get_vectorstore().add_documents(chunks)
    return len(chunks)


if __name__ == "__main__":
    count = ingest()
    print(f"Ingested {count} chunks into {settings.vectorstore_dir}")
