from types import SimpleNamespace

import pytest

from app.rag import ingest, runbooks


class FakeVectorStore:
    def __init__(self):
        self.store: dict[str, tuple[str, dict]] = {}

    def add_documents(self, documents, ids=None):
        ids = ids or [str(i) for i in range(len(documents))]
        for doc, doc_id in zip(documents, ids):
            self.store[doc_id] = (doc.page_content, doc.metadata)

    def get(self, where=None, limit=None):
        items = list(self.store.items())
        if where and "source" in where:
            items = [
                (i, v) for i, v in items if v[1].get("source") == where["source"]
            ]
        if limit is not None:
            items = items[:limit]
        return {
            "ids": [i for i, _ in items],
            "documents": [v[0] for _, v in items],
            "metadatas": [v[1] for _, v in items],
        }

    def delete(self, ids=None):
        for doc_id in ids or []:
            self.store.pop(doc_id, None)


@pytest.fixture
def kb_env(tmp_path, monkeypatch):
    stores: dict[str, FakeVectorStore] = {}

    def factory(collection):
        return stores.setdefault(collection, FakeVectorStore())

    fake_settings = SimpleNamespace(
        runbooks_dir=tmp_path / "runbooks",
        promoted_dir=tmp_path / "promoted",
        research_notes_dir=tmp_path / "research_notes",
        collection_name="runbooks",
        notes_collection_name="research_notes",
        max_runbook_bytes=1_000_000,
        allowed_runbook_suffixes=(".md", ".markdown", ".txt"),
        responder_model="gpt-test",
    )
    fake_settings.runbooks_dir.mkdir()

    monkeypatch.setattr(runbooks, "settings", fake_settings)
    monkeypatch.setattr(ingest, "get_vectorstore", factory)
    return SimpleNamespace(settings=fake_settings, stores=stores)


def test_save_note_writes_provenance_and_stays_in_notes_tier(kb_env):
    meta = runbooks.save_research_note(
        "Redis Failover Storm",
        "# Redis Failover Storm\n\nReplicas flap and clients reconnect.",
        origin_urls=["https://redis.io/docs"],
        generated_by="gpt-4o",
        question="redis failover",
    )

    assert meta["slug"] == "redis-failover-storm"
    note_file = kb_env.settings.research_notes_dir / "redis-failover-storm.md"
    raw = note_file.read_text()
    assert "source_type: research_note" in raw
    assert "generated_by: gpt-4o" in raw
    assert "https://redis.io/docs" in raw

    # Lives only in the notes collection, never the trusted one.
    assert "research_notes" in kb_env.stores
    assert kb_env.stores["runbooks"].store == {} if "runbooks" in kb_env.stores else True
    assert [n["slug"] for n in runbooks.list_research_notes()] == ["redis-failover-storm"]
    assert runbooks.list_runbooks() == []


def test_promote_moves_note_into_trusted_tier(kb_env):
    runbooks.save_research_note("Redis Failover Storm", "Body about redis.")
    assert len(runbooks.list_research_notes()) == 1

    meta = runbooks.promote_note(
        "redis-failover-storm",
        "Redis Failover Storm Runbook",
        "# Redis Failover Storm Runbook\n\nReviewed steps.",
    )

    assert meta["origin"] == "uploaded"
    trusted_slugs = [r["slug"] for r in runbooks.list_runbooks()]
    assert "redis-failover-storm-runbook" in trusted_slugs
    # Draft retired after promotion.
    assert runbooks.list_research_notes() == []
    assert kb_env.stores["runbooks"].store  # chunks indexed in trusted tier


def test_idempotent_reupload_does_not_duplicate_chunks(kb_env):
    runbooks.save_runbook("Pool Exhaustion", "# Pool Exhaustion\n\nA\n\n## B\n\nC")
    first = len(kb_env.stores["runbooks"].store)
    runbooks.save_runbook("Pool Exhaustion", "# Pool Exhaustion\n\nA\n\n## B\n\nC")
    second = len(kb_env.stores["runbooks"].store)
    assert first == second and first > 0


def test_seed_runbook_cannot_be_deleted(kb_env):
    (kb_env.settings.runbooks_dir / "seed.md").write_text("# Seed\n\nx")
    with pytest.raises(runbooks.RunbookValidationError):
        runbooks.delete_runbook("seed")


def test_oversized_payload_rejected(kb_env):
    kb_env.settings.max_runbook_bytes = 50
    with pytest.raises(runbooks.RunbookTooLargeError):
        runbooks.save_runbook("Big", "x" * 100)


def test_unsupported_extension_rejected(kb_env):
    with pytest.raises(runbooks.RunbookValidationError):
        runbooks.save_runbook("Bad", "content", filename="evil.exe")


def test_slugify_neutralizes_path_traversal():
    assert runbooks.slugify("../../etc/passwd") == "etcpasswd"
    assert "/" not in runbooks.slugify("a/b/c")
    assert ".." not in runbooks.slugify("..")


def test_delete_missing_note_raises_not_found(kb_env):
    with pytest.raises(runbooks.RunbookNotFoundError):
        runbooks.delete_research_note("does-not-exist")
