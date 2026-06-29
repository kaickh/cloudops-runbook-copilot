"""Knowledge-base ingestion.

Chunking is section-aware: we split markdown on headers first so each chunk
carries a human-readable section path (e.g. "Payments API Timeouts > Connection
pool timeouts after deploy"), then size-guard long sections. Every chunk gets
provenance metadata so downstream retrieval can distinguish trusted curated
runbooks from unverified AI-generated research notes.

Ingest is non-destructive at the document level: `add_document` re-indexes a
single file idempotently (delete-by-source then re-add with deterministic ids),
so uploading or promoting a runbook never wipes the rest of the store.
"""

import re
import shutil
from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import (
    MarkdownHeaderTextSplitter,
    RecursiveCharacterTextSplitter,
)

from app.config import settings
from app.rag.vectorstore import bump_kb_version, get_vectorstore

_H1_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)
_HEADERS_TO_SPLIT_ON = [("#", "h1"), ("##", "h2"), ("###", "h3")]
_CHUNK_SIZE = 800
_CHUNK_OVERLAP = 100

# Metadata keys that, for research notes, are persisted to disk as front matter
# so a full re-ingest from disk recovers provenance.
_PROVENANCE_KEYS = (
    "title",
    "source_type",
    "status",
    "generated_by",
    "created_at",
    "origin_urls",
    "question",
)


def _title_from_content(content: str, fallback: str) -> str:
    match = _H1_RE.search(content)
    if match:
        return match.group(1).strip()
    return fallback


def parse_frontmatter(text: str) -> tuple[str, dict[str, str]]:
    """Split optional ``--- ... ---`` YAML-ish front matter from a markdown body.

    Intentionally tiny (no YAML dependency): supports flat ``key: value`` pairs,
    which is all our provenance block needs.
    """
    if not text.startswith("---"):
        return text, {}

    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return text, {}

    metadata: dict[str, str] = {}
    body_start = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            body_start = index + 1
            break
        key, sep, value = lines[index].partition(":")
        if sep:
            metadata[key.strip()] = value.strip()

    if body_start is None:
        return text, {}

    body = "\n".join(lines[body_start:]).lstrip("\n")
    return body, metadata


def build_frontmatter(metadata: dict[str, object], body: str) -> str:
    """Serialize provenance metadata + body back into a markdown file string."""
    lines = ["---"]
    for key in _PROVENANCE_KEYS:
        if key in metadata and metadata[key] not in (None, ""):
            value = metadata[key]
            if isinstance(value, (list, tuple)):
                value = ", ".join(str(item) for item in value)
            lines.append(f"{key}: {value}")
    lines.append("---")
    lines.append("")
    lines.append(body.strip())
    lines.append("")
    return "\n".join(lines)


def _sanitize_metadata(metadata: dict[str, object]) -> dict[str, object]:
    """Chroma only accepts scalar metadata values; drop None, join lists."""
    clean: dict[str, object] = {}
    for key, value in metadata.items():
        if value is None or value == "":
            continue
        if isinstance(value, (list, tuple)):
            clean[key] = ", ".join(str(item) for item in value)
        elif isinstance(value, (str, int, float, bool)):
            clean[key] = value
        else:
            clean[key] = str(value)
    return clean


def chunk_markdown(
    content: str,
    *,
    source: str,
    base_metadata: dict[str, object] | None = None,
) -> list[Document]:
    base_metadata = dict(base_metadata or {})
    title = base_metadata.get("title") or _title_from_content(content, Path(source).stem)

    header_splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=_HEADERS_TO_SPLIT_ON,
        strip_headers=False,
    )
    char_splitter = RecursiveCharacterTextSplitter(
        chunk_size=_CHUNK_SIZE,
        chunk_overlap=_CHUNK_OVERLAP,
    )

    sections = header_splitter.split_text(content)
    if not sections:
        sections = [Document(page_content=content, metadata={})]

    chunks: list[Document] = []
    for section in sections:
        section_path = " > ".join(
            str(section.metadata[key])
            for key in ("h1", "h2", "h3")
            if section.metadata.get(key)
        )
        for piece in char_splitter.split_documents([section]):
            piece.metadata = _sanitize_metadata(
                {
                    **base_metadata,
                    "title": title,
                    "section": section_path,
                    "source": source,
                }
            )
            chunks.append(piece)
    return chunks


def _delete_by_source(vectorstore, source: str) -> None:
    existing = vectorstore.get(where={"source": source})
    ids = existing.get("ids") or []
    if ids:
        vectorstore.delete(ids=ids)


def add_document(
    path: str | Path,
    *,
    collection: str | None = None,
    base_metadata: dict[str, object] | None = None,
) -> int:
    """Idempotently (re)index a single markdown file into a collection."""
    path = Path(path)
    raw = path.read_text(encoding="utf-8")
    body, frontmatter = parse_frontmatter(raw)
    source = str(path)
    collection = collection or settings.collection_name

    metadata = {**frontmatter, **(base_metadata or {})}
    chunks = chunk_markdown(body, source=source, base_metadata=metadata)

    vectorstore = get_vectorstore(collection)
    _delete_by_source(vectorstore, source)
    if chunks:
        ids = [f"{source}::{index}" for index in range(len(chunks))]
        vectorstore.add_documents(chunks, ids=ids)

    bump_kb_version()
    return len(chunks)


def remove_document(source: str | Path, *, collection: str | None = None) -> None:
    """Remove all chunks for a source path from a collection."""
    vectorstore = get_vectorstore(collection or settings.collection_name)
    _delete_by_source(vectorstore, str(source))
    bump_kb_version()


def _ingest_dir(
    directory: Path,
    *,
    collection: str,
    base_metadata: dict[str, object],
) -> int:
    if not directory.exists():
        return 0

    total = 0
    vectorstore = get_vectorstore(collection)
    for path in sorted(directory.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        body, frontmatter = parse_frontmatter(raw)
        metadata = {**base_metadata, **frontmatter}
        chunks = chunk_markdown(body, source=str(path), base_metadata=metadata)
        if chunks:
            ids = [f"{path}::{index}" for index in range(len(chunks))]
            vectorstore.add_documents(chunks, ids=ids)
            total += len(chunks)
    return total


def ingest() -> int:
    """Full rebuild of all collections from disk.

    Wipes the persisted store, then re-ingests the trusted tier (curated seed
    runbooks + human-promoted runbooks) and the separate research-notes tier.
    """
    if settings.vectorstore_dir.exists():
        shutil.rmtree(settings.vectorstore_dir)

    total = 0
    total += _ingest_dir(
        settings.runbooks_dir,
        collection=settings.collection_name,
        base_metadata={"source_type": "curated_runbook", "status": "trusted"},
    )
    total += _ingest_dir(
        settings.promoted_dir,
        collection=settings.collection_name,
        base_metadata={"source_type": "curated_runbook", "status": "promoted"},
    )
    total += _ingest_dir(
        settings.research_notes_dir,
        collection=settings.notes_collection_name,
        base_metadata={"source_type": "research_note", "status": "draft"},
    )

    bump_kb_version()
    return total


def seed_if_empty() -> int:
    """Ingest from disk only if the trusted collection has no documents yet."""
    vectorstore = get_vectorstore(settings.collection_name)
    existing = vectorstore.get(limit=1)
    if existing.get("ids"):
        return 0
    return ingest()


if __name__ == "__main__":
    count = ingest()
    print(f"Ingested {count} chunks into {settings.vectorstore_dir}")
