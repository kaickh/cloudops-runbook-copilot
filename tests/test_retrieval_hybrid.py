from app.nodes import retrieve as retrieve_node
from app.rag import retriever
from app.rag.ingest import chunk_markdown

_SAMPLE = """# Payments API Timeouts

Intro text.

## Symptoms

- 504 Gateway Timeout
- context deadline exceeded

## Connection pool timeouts after deploy

Pools exhaust minutes after deploy.
"""


def test_chunk_markdown_carries_section_and_provenance():
    chunks = chunk_markdown(
        _SAMPLE,
        source="kb/runbooks/payments-api-timeouts.md",
        base_metadata={"source_type": "curated_runbook", "status": "trusted"},
    )
    assert chunks, "expected at least one chunk"

    sections = {c.metadata.get("section") for c in chunks}
    assert "Payments API Timeouts > Symptoms" in sections
    assert "Payments API Timeouts > Connection pool timeouts after deploy" in sections

    for chunk in chunks:
        assert chunk.metadata["title"] == "Payments API Timeouts"
        assert chunk.metadata["source_type"] == "curated_runbook"
        assert chunk.metadata["status"] == "trusted"
        assert chunk.metadata["source"].endswith("payments-api-timeouts.md")


def test_enrich_query_appends_incident_terms():
    enriched = retriever._enrich_query(
        "checkout failing", incident_type="deployment_regression", service="checkout-api"
    )
    assert "checkout failing" in enriched
    assert "deployment regression" in enriched
    assert "checkout-api" in enriched


def test_enrich_query_ignores_unknown_type():
    enriched = retriever._enrich_query("x", incident_type="unknown", service=None)
    assert enriched == "x"


def test_coverage_gate_weak_pulls_notes(monkeypatch):
    monkeypatch.setattr(
        retrieve_node,
        "retrieve_trusted",
        lambda *a, **k: [{"title": "t", "source": "s", "score": 0.05}],
    )
    notes_called = {}

    def fake_notes(query, k=None):
        notes_called["q"] = query
        return [{"title": "note", "source": "n", "source_type": "research_note"}]

    monkeypatch.setattr(retrieve_node, "retrieve_notes", fake_notes)

    out = retrieve_node.retrieve_runbooks(
        {"incident_text": "weird novel incident", "redacted_text": "weird novel incident"}
    )

    assert out["kb_coverage_weak"] is True
    assert out["kb_coverage"] == 0.05
    assert out["retrieved_notes"][0]["source_type"] == "research_note"
    assert notes_called  # notes tier consulted on weak coverage


def test_coverage_gate_strong_skips_notes(monkeypatch):
    monkeypatch.setattr(
        retrieve_node,
        "retrieve_trusted",
        lambda *a, **k: [{"title": "t", "source": "s", "score": 0.92}],
    )

    def fail_notes(*a, **k):  # pragma: no cover - must not be called
        raise AssertionError("notes tier should not be consulted on strong coverage")

    monkeypatch.setattr(retrieve_node, "retrieve_notes", fail_notes)

    out = retrieve_node.retrieve_runbooks({"redacted_text": "known incident"})

    assert out["kb_coverage_weak"] is False
    assert out["kb_coverage"] == 0.92
    assert "retrieved_notes" not in out
