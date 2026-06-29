"""Knowledge-base governance: trusted runbooks and unverified research notes.

Trust is enforced by physical separation. Curated seed runbooks (read-only),
human-authored uploads, and human-promoted notes live in the TRUSTED Chroma
collection on disk under ``runbooks_dir`` / ``promoted_dir``. AI-generated
research notes live in a SEPARATE collection under ``research_notes_dir`` and
are never retrievable as trusted sources until a human promotes them.
"""

import re
from datetime import datetime, timezone
from pathlib import Path

from app.config import settings
from app.rag.ingest import (
    add_document,
    build_frontmatter,
    parse_frontmatter,
    remove_document,
)

_H1_RE = re.compile(r"^#\s+(.+)$", re.MULTILINE)


class RunbookError(Exception):
    """Base error with an associated HTTP status code."""

    status_code = 400


class RunbookValidationError(RunbookError):
    status_code = 400


class RunbookTooLargeError(RunbookError):
    status_code = 413


class RunbookNotFoundError(RunbookError):
    status_code = 404


def slugify(value: str) -> str:
    slug = value.lower().strip()
    slug = re.sub(r"[\s_]+", "-", slug)
    slug = re.sub(r"[^a-z0-9-]", "", slug)
    slug = re.sub(r"-+", "-", slug).strip("-")
    return slug


def _safe_path(directory: Path, slug: str) -> Path:
    """Resolve directory/slug.md and guarantee it stays inside directory."""
    if not slug:
        raise RunbookValidationError("Invalid name (empty after sanitization).")
    candidate = (directory / f"{slug}.md").resolve()
    directory_resolved = directory.resolve()
    if directory_resolved not in candidate.parents:
        raise RunbookValidationError("Resolved path escapes the target directory.")
    return candidate


def _title_of(content: str, fallback: str) -> str:
    match = _H1_RE.search(content)
    return match.group(1).strip() if match else fallback


def _validate_payload(content: str, *, filename: str | None = None) -> None:
    if not content.strip():
        raise RunbookValidationError("Document content is empty.")
    if len(content.encode("utf-8")) > settings.max_runbook_bytes:
        raise RunbookTooLargeError(
            f"Document exceeds {settings.max_runbook_bytes} bytes."
        )
    if filename is not None:
        suffix = Path(filename).suffix.lower()
        if suffix and suffix not in settings.allowed_runbook_suffixes:
            raise RunbookValidationError(
                f"Unsupported file type '{suffix}'. Allowed: "
                f"{', '.join(settings.allowed_runbook_suffixes)}."
            )


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _meta_for(path: Path, *, origin: str, source_type: str) -> dict:
    raw = path.read_text(encoding="utf-8")
    body, frontmatter = parse_frontmatter(raw)
    title = frontmatter.get("title") or _title_of(body, path.stem)
    stat = path.stat()
    meta = {
        "slug": path.stem,
        "title": title,
        "origin": origin,
        "source_type": source_type,
        "bytes": stat.st_size,
        "modified_at": datetime.fromtimestamp(
            stat.st_mtime, tz=timezone.utc
        ).isoformat(timespec="seconds"),
    }
    for key in ("generated_by", "created_at", "origin_urls", "question", "status"):
        if frontmatter.get(key):
            meta[key] = frontmatter[key]
    return meta


# --- Trusted runbooks ---------------------------------------------------------


def save_runbook(title: str, content: str, *, filename: str | None = None) -> dict:
    """Write a human-authored runbook into the trusted tier and index it."""
    _validate_payload(content, filename=filename)
    slug = slugify(title) or slugify(Path(filename).stem if filename else "")
    settings.promoted_dir.mkdir(parents=True, exist_ok=True)
    path = _safe_path(settings.promoted_dir, slug)

    body = content if content.lstrip().startswith("#") else f"# {title}\n\n{content}"
    path.write_text(body, encoding="utf-8")
    add_document(
        path,
        collection=settings.collection_name,
        base_metadata={"source_type": "curated_runbook", "status": "uploaded"},
    )
    return _meta_for(path, origin="uploaded", source_type="curated_runbook")


def list_runbooks() -> list[dict]:
    runbooks: list[dict] = []
    for path in sorted(settings.runbooks_dir.glob("*.md")):
        runbooks.append(_meta_for(path, origin="seed", source_type="curated_runbook"))
    if settings.promoted_dir.exists():
        for path in sorted(settings.promoted_dir.glob("*.md")):
            runbooks.append(
                _meta_for(path, origin="promoted", source_type="curated_runbook")
            )
    return runbooks


def delete_runbook(slug: str) -> None:
    """Delete a runbook. Only writable (non-seed) runbooks may be deleted."""
    slug = slugify(slug)
    path = _safe_path(settings.promoted_dir, slug)
    if not path.exists():
        if (settings.runbooks_dir / f"{slug}.md").exists():
            raise RunbookValidationError(
                "Seed runbooks are read-only and cannot be deleted."
            )
        raise RunbookNotFoundError(f"Runbook '{slug}' not found.")
    path.unlink()
    remove_document(path, collection=settings.collection_name)


# --- Research notes (unverified, AI-generated) --------------------------------


def save_research_note(
    title: str,
    content: str,
    *,
    origin_urls: list[str] | None = None,
    generated_by: str | None = None,
    question: str | None = None,
) -> dict:
    """Persist a DRAFT research note into the SEPARATE notes tier."""
    _validate_payload(content)
    slug = slugify(title)
    settings.research_notes_dir.mkdir(parents=True, exist_ok=True)
    path = _safe_path(settings.research_notes_dir, slug)

    metadata = {
        "title": title,
        "source_type": "research_note",
        "status": "draft",
        "generated_by": generated_by or settings.responder_model,
        "created_at": _now(),
        "origin_urls": origin_urls or [],
        "question": question or "",
    }
    path.write_text(build_frontmatter(metadata, content), encoding="utf-8")
    add_document(
        path,
        collection=settings.notes_collection_name,
        base_metadata={"source_type": "research_note", "status": "draft"},
    )
    return _meta_for(path, origin="research_note", source_type="research_note")


def list_research_notes() -> list[dict]:
    if not settings.research_notes_dir.exists():
        return []
    return [
        _meta_for(path, origin="research_note", source_type="research_note")
        for path in sorted(settings.research_notes_dir.glob("*.md"))
    ]


def get_research_note(slug: str) -> dict:
    slug = slugify(slug)
    path = _safe_path(settings.research_notes_dir, slug)
    if not path.exists():
        raise RunbookNotFoundError(f"Research note '{slug}' not found.")
    body, frontmatter = parse_frontmatter(path.read_text(encoding="utf-8"))
    meta = _meta_for(path, origin="research_note", source_type="research_note")
    return {**meta, "content": body, "frontmatter": frontmatter}


def delete_research_note(slug: str) -> None:
    slug = slugify(slug)
    path = _safe_path(settings.research_notes_dir, slug)
    if not path.exists():
        raise RunbookNotFoundError(f"Research note '{slug}' not found.")
    path.unlink()
    remove_document(path, collection=settings.notes_collection_name)


# --- Human-gated promotion ----------------------------------------------------


def promote_note(slug: str, title: str, content: str) -> dict:
    """Promote a (human-reviewed/edited) research note into the trusted tier.

    This is the ONLY path by which AI-generated content becomes a trusted
    runbook, and it is always driven by an explicit human action.
    """
    slug = slugify(slug)
    note_path = _safe_path(settings.research_notes_dir, slug)
    if not note_path.exists():
        raise RunbookNotFoundError(f"Research note '{slug}' not found.")

    meta = save_runbook(title, content)
    delete_research_note(slug)
    return meta
